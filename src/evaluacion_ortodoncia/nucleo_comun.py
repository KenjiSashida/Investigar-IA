"""Núcleo Común de la rúbrica docente (modelo de Antigravity, v0.7).

Dos niveles:

* **Nivel 1 · calificación de cada catedrático** (Cᵢ, escala 0–10).
  D1 (60 %, fija) + D2–D5 con pesos por año. Niveles: Excelente 100 ·
  Satisfactorio 85 · Suficiente 60 · Insuficiente 55 · No aplica 0.
  «No evaluada» (solo D3–D5) reparte su peso dentro del 40 % de D2–D5.
* **Nivel 2 · Concentrado final por residente**:
  0.60·promedio(Cᵢ) + 0.25·Examen final + 0.15·Investigación.

Reglas (decisiones D-11, D-14, D-16, D-17 de la bitácora):

* D1 se califica por el número de pacientes con ese académico:
  ≥3 Excelente, 2 Satisfactorio, 1 Suficiente, 0 Insuficiente.
  Un paciente con más de 90 días sin atención ni justificación → Insuficiente.
* Candado de reporte: 2 o más reportes omitidos sin justificación → D2 a lo más Insuficiente.
* Candado clínico: D1 o D5 (si se evaluó) debajo de 60 % → «No acreditado · candado
  clínico». No cambia la nota real; enciende la bandera de revisión colegiada.
* La nota se guarda real (float) y se muestra truncada a 1 decimal, sin redondear.
  Aprueba con 6.0 exacto o más.
* Investigación sin avance = 0 (pierde su 15 %), sin candado, con bandera.
"""
from __future__ import annotations

import math

import pandas as pd

NIVELES = {"Excelente": 100.0, "Satisfactorio": 85.0, "Suficiente": 60.0, "Insuficiente": 55.0, "No aplica": 0.0}
NO_EVALUADA = "No evaluada"
PESO_D1 = 60.0
PESOS_POR_ANIO = {  # D2, D3, D4, D5 (suman 40)
    "R1": {"D2": 10.0, "D3": 10.0, "D4": 15.0, "D5": 5.0},
    "R2": {"D2": 10.0, "D3": 10.0, "D4": 10.0, "D5": 10.0},
    "R3": {"D2": 10.0, "D3": 5.0, "D4": 10.0, "D5": 15.0},
}
DIMENSIONES_OPCIONALES = ("D3", "D4", "D5")
UMBRAL_CANDADO = 60.0
MIN_APROBATORIA = 6.0
DIAS_ABANDONO = 90
PONDERACION_FINAL = {"catedraticos": 0.60, "examen_final": 0.25, "investigacion": 0.15}

COLUMNAS_CAPTURA = [
    "codigo_residente", "anio", "corte", "pacientes_con_academico", "abandono_mas_90_dias",
    "d2_reporte", "reportes_omitidos_sin_justificar", "d3_teoria", "d4_examen", "d5_expediente",
    "observaciones",
]


def truncar(x: float, decimales: int = 1) -> float:
    """5.96 → 5.9. Sin redondeo (se suma un épsilon para evitar 6.0 → 5.9 por coma flotante)."""
    f = 10 ** decimales
    return math.floor(x * f + 1e-9) / f


def _si(valor) -> bool:
    return str(valor).strip().lower() in {"si", "sí", "s", "1", "true", "verdadero", "x"}


def _entero(valor) -> int:
    try:
        if valor is None or (isinstance(valor, float) and math.isnan(valor)) or str(valor).strip() == "":
            return 0
        return int(float(valor))
    except ValueError:
        return 0


def nivel_d1(pacientes: int, abandono: bool) -> str:
    """D1 por número de pacientes con este académico (D-16)."""
    if abandono or pacientes <= 0:
        return "Insuficiente"
    if pacientes >= 3:
        return "Excelente"
    return "Satisfactorio" if pacientes == 2 else "Suficiente"


def _valor(nivel, dimension: str) -> float | None:
    """Valor en % del nivel. None = «No evaluada». Vacío cuenta como «No aplica» (0)."""
    n = "" if nivel is None or (isinstance(nivel, float) and math.isnan(nivel)) else str(nivel).strip()
    if n == NO_EVALUADA:
        if dimension not in DIMENSIONES_OPCIONALES:
            raise ValueError(f"{dimension} no admite «No evaluada»")
        return None
    if n == "":
        return 0.0
    if n not in NIVELES:
        raise ValueError(f"Nivel desconocido en {dimension}: {n!r}")
    return NIVELES[n]


def calificar_fila(fila: dict) -> dict:
    """Calcula Cᵢ de un residente con un catedrático. Devuelve el detalle del cálculo."""
    anio = str(fila["anio"]).strip().upper()
    if anio not in PESOS_POR_ANIO:
        raise ValueError(f"Año inválido: {anio!r} (use R1, R2 o R3)")
    pesos = PESOS_POR_ANIO[anio]

    d1 = nivel_d1(_entero(fila.get("pacientes_con_academico")), _si(fila.get("abandono_mas_90_dias")))
    valores = {"D1": NIVELES[d1]}
    valores["D2"] = _valor(fila.get("d2_reporte"), "D2")
    candado_reporte = _entero(fila.get("reportes_omitidos_sin_justificar")) >= 2
    if candado_reporte:
        valores["D2"] = min(valores["D2"], NIVELES["Insuficiente"])
    valores["D3"] = _valor(fila.get("d3_teoria"), "D3")
    valores["D4"] = _valor(fila.get("d4_examen"), "D4")
    valores["D5"] = _valor(fila.get("d5_expediente"), "D5")

    evaluadas = {d: w for d, w in pesos.items() if valores[d] is not None}
    suma = sum(evaluadas.values())
    total = PESO_D1 * valores["D1"] / 100
    if suma:
        total += sum(w * 40.0 / suma * valores[d] / 100 for d, w in evaluadas.items())
    else:  # solo D1 evaluada
        total = valores["D1"]

    candado = valores["D1"] < UMBRAL_CANDADO or (valores["D5"] is not None and valores["D5"] < UMBRAL_CANDADO)
    nota = total / 10
    if candado:
        estado = "No acreditado · candado clínico"
    else:
        estado = "Aprobado" if nota >= MIN_APROBATORIA else "No aprobado"
    return {
        "d1_nivel": d1,
        **{f"{d.lower()}_valor": v for d, v in valores.items()},
        "candado_reporte": candado_reporte,
        "total_pts": round(total, 6),
        "nota_real": nota,
        "nota_acta": truncar(nota),
        "candado_clinico": candado,
        "estado": estado,
    }


def calificar_captura(captura: pd.DataFrame) -> pd.DataFrame:
    """Califica todas las filas de captura (una por residente y catedrático)."""
    filas = []
    for _, f in captura.iterrows():
        if not str(f.get("codigo_residente", "")).strip() or str(f.get("codigo_residente")) == "nan":
            continue
        filas.append({**f.to_dict(), **calificar_fila(f.to_dict())})
    return pd.DataFrame(filas)


def concentrado(calificaciones: pd.DataFrame, coordinacion: pd.DataFrame | None = None) -> pd.DataFrame:
    """Nivel 2: une las notas de todos los catedráticos por residente.

    ``coordinacion`` trae ``codigo_residente``, ``examen_final`` e ``investigacion`` (0–10).
    """
    g = calificaciones.groupby("codigo_residente")
    res = pd.DataFrame({
        "anio": g["anio"].first(),
        "catedraticos": g["id_profesor"].apply(lambda s: ", ".join(sorted(set(s)))),
        "n_catedraticos": g["nota_real"].count(),
        "promedio_catedraticos": g["nota_real"].mean(),
        "candados_clinicos": g["candado_clinico"].sum().astype(int),
    }).reset_index()
    if coordinacion is not None and len(coordinacion):
        coord = coordinacion[["codigo_residente", "examen_final", "investigacion"]].copy()
        for c in ("examen_final", "investigacion"):
            coord[c] = pd.to_numeric(coord[c], errors="coerce")
        res = res.merge(coord, on="codigo_residente", how="left")
    else:
        res["examen_final"] = float("nan")
        res["investigacion"] = float("nan")

    w = PONDERACION_FINAL
    completo = res["examen_final"].notna() & res["investigacion"].notna()
    res["final_real"] = (w["catedraticos"] * res["promedio_catedraticos"]
                         + w["examen_final"] * res["examen_final"].fillna(0)
                         + w["investigacion"] * res["investigacion"].fillna(0))
    res["final_acta"] = res["final_real"].apply(truncar)
    res["promedio_catedraticos"] = res["promedio_catedraticos"].apply(truncar)

    def _estado(f) -> str:
        if not completo.loc[f.name]:
            return "Pendiente: falta examen final o investigación"
        return "Aprobado" if f["final_real"] >= MIN_APROBATORIA else "No aprobado"

    def _banderas(f) -> str:
        b = []
        if f["candados_clinicos"]:
            b.append(f"⚑ Revisión colegiada: candado clínico con {f['candados_clinicos']} catedrático(s)")
        if f["investigacion"] == 0:
            b.append("⚑ Investigación sin avance (0)")
        return " · ".join(b)

    res["estado"] = res.apply(_estado, axis=1)
    res["banderas"] = res.apply(_banderas, axis=1)
    return res.sort_values(["anio", "codigo_residente"]).reset_index(drop=True)
