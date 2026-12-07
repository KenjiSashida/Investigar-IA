"""Aplica la rúbrica unificada: combina niveles automáticos con la captura del profesor."""
from __future__ import annotations

import math

import pandas as pd

from .config import Rubrica

COLUMNAS_PROFESOR = ["C3", "C4_ajuste", "C5", "C6_ajuste", "C7", "comentario_profesor"]


def puntaje_final(niveles: dict[str, float | None], rubrica: Rubrica) -> float:
    """Niveles 1–4 → puntaje 0–100. Criterios sin nivel se excluyen y el resto se reescala."""
    suma = peso_usado = 0.0
    for c, peso in rubrica.pesos.items():
        n = niveles.get(c)
        if n is None or (isinstance(n, float) and math.isnan(n)):
            continue
        suma += peso * float(n) / 4
        peso_usado += peso
    return round(suma * 100 / peso_usado, 1) if peso_usado else 0.0


def _ajustar(auto, ajuste, rubrica: Rubrica):
    if auto is None or pd.isna(auto):
        return None
    a = 0 if ajuste is None or pd.isna(ajuste) else int(ajuste)
    a = max(-rubrica.ajuste_maximo_profesor, min(rubrica.ajuste_maximo_profesor, a))
    return max(1, min(4, int(auto) + a))


def calificar(revision: pd.DataFrame, captura: pd.DataFrame | None, rubrica: Rubrica) -> pd.DataFrame:
    """Une la revisión automática con la captura del profesor y calcula el puntaje clínico.

    Si un criterio de profesor aún no se captura, `completa` queda en False y el puntaje es provisional.
    Un ajuste distinto de 0 sin comentario genera alerta.
    """
    df = revision.copy()
    if captura is not None and not captura.empty:
        cap = captura.copy()
        # carga.normalizar_columna deja 'c3', 'c4_ajuste'…; se regresan a la notación de la rúbrica
        cap = cap.rename(columns={c.lower(): c for c in COLUMNAS_PROFESOR})
        for c in ["C3", "C4_ajuste", "C5", "C6_ajuste", "C7"]:
            cap[c] = pd.to_numeric(cap.get(c), errors="coerce")
        df = df.merge(cap[["id_alumno", "id_profesor", "periodo"] + [c for c in COLUMNAS_PROFESOR if c in cap]],
                      on=["id_alumno", "id_profesor", "periodo"], how="left")
    for c in COLUMNAS_PROFESOR:
        if c not in df:
            df[c] = None

    resultados = []
    for _, f in df.iterrows():
        niveles = {
            "C1": f["C1"], "C2": f["C2"],
            "C3": None if pd.isna(f["C3"]) else f["C3"],
            "C4": _ajustar(f["C4_auto"], f["C4_ajuste"], rubrica),
            "C5": None if pd.isna(f["C5"]) else f["C5"],
            "C6": _ajustar(f["C6_auto"], f["C6_ajuste"], rubrica),
            "C7": None if pd.isna(f["C7"]) else f["C7"],
        }
        pendientes = [c for c in ("C3", "C5", "C7") if niveles[c] is None]
        avisos = []
        hay_ajuste = any(pd.notna(a) and a != 0 for a in (f["C4_ajuste"], f["C6_ajuste"]))
        comentario = f["comentario_profesor"]
        sin_comentario = comentario is None or pd.isna(comentario) or not str(comentario).strip()
        if hay_ajuste and sin_comentario:
            avisos.append("ajuste del profesor sin comentario")
        resultados.append({
            **{k: v for k, v in niveles.items()},
            "puntaje_clinico": puntaje_final(niveles, rubrica),
            "completa": not pendientes,
            "pendiente_profesor": ", ".join(pendientes),
            "avisos": "; ".join(avisos),
        })
    res = pd.DataFrame(resultados, index=df.index)
    base_cols = ["id_alumno", "id_profesor", "periodo"]
    return pd.concat([df[base_cols + ["comentario_profesor"]], res], axis=1)
