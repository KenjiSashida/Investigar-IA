"""Revisión automática: cruza pacientes asignados contra reportes y genera alertas legibles."""
from __future__ import annotations

import pandas as pd

from .config import REGEX_EXPEDIENTE, Rubrica


def fecha_limite(periodo: str, rubrica: Rubrica) -> pd.Timestamp:
    """Periodo 'AAAA-MM' → día `dia_limite` del mes siguiente a las 23:59:59."""
    inicio = pd.Period(periodo, freq="M").to_timestamp()
    return inicio + pd.DateOffset(months=1, days=rubrica.dia_limite - 1, hours=23, minutes=59, seconds=59)


def problemas_reporte(r: pd.Series, rubrica: Rubrica) -> list[str]:
    import re
    prob = []
    if not re.match(REGEX_EXPEDIENTE, r["id_paciente"]):
        prob.append("código de expediente inválido")
    if len(r["avances"]) < rubrica.min_avances:
        prob.append("avances demasiado breves")
    if len(r["objetivos_siguiente"]) < rubrica.min_objetivos:
        prob.append("objetivos demasiado breves")
    if not r["liga_evidencia"].startswith("https://drive.google.com/"):
        prob.append("sin liga de evidencia")
    if r["nota_profesor_previa"] and not r["atencion_nota"]:
        prob.append("nota del profesor sin atender")
    return prob


def _nivel_cobertura(cob: float, rubrica: Rubrica) -> int:
    for nivel in (4, 3, 2):
        if cob >= rubrica.cobertura_nivel[nivel]:
            return nivel
    return 1


def revisar_periodo(base: dict[str, pd.DataFrame], periodo: str, rubrica: Rubrica) -> pd.DataFrame:
    """Una fila por (alumno, profesor) con métricas, niveles automáticos (C1, C2, C4, C6) y alertas."""
    pac = base["pacientes"]
    pac = pac[pac["estado"] == "activo"]
    rep = base["reportes"]
    rep = rep[(rep["periodo"] == periodo) & (rep["id_alumno"] != "")]
    limite = fecha_limite(periodo, rubrica)
    gracia = limite + pd.Timedelta(days=rubrica.dias_gracia)

    claves = sorted(set(zip(pac["id_alumno"], pac["id_profesor"])) | set(zip(rep["id_alumno"], rep["id_profesor"])))
    filas = []
    for id_alumno, id_profesor in claves:
        asignados = set(pac.loc[(pac["id_alumno"] == id_alumno) & (pac["id_profesor"] == id_profesor), "id_paciente"])
        r = rep[(rep["id_alumno"] == id_alumno) & (rep["id_profesor"] == id_profesor)]
        alertas, incompletos, sin_evid, notas_sin, tarde, muy_tarde = [], 0, 0, 0, 0, 0
        for _, fila in r.iterrows():
            if fila["id_paciente"] not in asignados:
                alertas.append(f"{fila['id_paciente']} no está asignado a {id_profesor}")
            t = fila["marca_temporal"]
            if pd.notna(t) and t > gracia:
                muy_tarde += 1
            elif pd.notna(t) and t > limite:
                tarde += 1
            prob = problemas_reporte(fila, rubrica)
            if prob:
                incompletos += 1
                alertas.append(f"{fila['id_paciente']}: {', '.join(prob)}")
            sin_evid += "sin liga de evidencia" in prob
            notas_sin += "nota del profesor sin atender" in prob

        faltantes = sorted(asignados - set(r["id_paciente"]))
        if faltantes:
            alertas.append(f"Faltan {len(faltantes)} de {len(asignados)} pacientes: {', '.join(faltantes)}")
        cobertura = (len(asignados) - len(faltantes)) / len(asignados) if asignados else 1.0
        n = len(r)
        con_nota = int((r["nota_profesor_previa"] != "").sum())

        c1 = 1 if n == 0 else 2 if muy_tarde else 3 if tarde else 4
        c2 = 1 if n == 0 else min(_nivel_cobertura(cobertura, rubrica), 3 if incompletos else 4)
        c4 = 1 if n == 0 else 4 if sin_evid == 0 else 3 if sin_evid < n else 2
        c6 = None if con_nota == 0 else 4 if notas_sin == 0 else 3 if notas_sin < con_nota else 1

        filas.append({
            "id_alumno": id_alumno, "id_profesor": id_profesor, "periodo": periodo,
            "pacientes_asignados": len(asignados), "pacientes_reportados": len(asignados) - len(faltantes),
            "cobertura_pct": round(cobertura * 100), "entregas_tarde": tarde + muy_tarde,
            "campos_incompletos": incompletos, "sin_evidencia": sin_evid, "notas_sin_atender": notas_sin,
            "C1": c1, "C2": c2, "C4_auto": c4, "C6_auto": c6,
            "alertas": " | ".join(alertas),
        })
    return pd.DataFrame(filas)


def reportes_sin_alumno(base: dict[str, pd.DataFrame], periodo: str) -> pd.DataFrame:
    """Reportes enviados desde correos que no están en el catálogo de alumnos."""
    rep = base["reportes"]
    return rep[(rep["periodo"] == periodo) & (rep["id_alumno"] == "")]
