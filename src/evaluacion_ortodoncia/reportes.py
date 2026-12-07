"""Reportes: salida técnica (Excel) y salida ejecutiva por profesor (Markdown)."""
from __future__ import annotations

from pathlib import Path

import pandas as pd


def exportar_excel(revision: pd.DataFrame, calificacion: pd.DataFrame, ruta: Path) -> Path:
    with pd.ExcelWriter(ruta, engine="openpyxl") as xw:
        revision.to_excel(xw, sheet_name="Revisión", index=False)
        calificacion.to_excel(xw, sheet_name="Calificación", index=False)
    return ruta


def resumen_profesor(id_profesor: str, revision: pd.DataFrame, calificacion: pd.DataFrame) -> str:
    """Texto breve para el profesor: qué alumnos van bien, qué falta y qué debe capturar."""
    rev = revision[revision["id_profesor"] == id_profesor]
    cal = calificacion[calificacion["id_profesor"] == id_profesor].set_index("id_alumno")
    periodo = rev["periodo"].iloc[0] if len(rev) else ""
    lineas = [f"# Resumen {periodo} — {id_profesor}", ""]
    lineas.append(f"Alumnos: {len(rev)} · Cobertura media: {rev['cobertura_pct'].mean():.0f} %")
    lineas.append("")
    lineas.append("| Alumno | Cobertura | Puntaje | Pendiente de capturar | Alertas |")
    lineas.append("|---|---|---|---|---|")
    for _, f in rev.iterrows():
        c = cal.loc[f["id_alumno"]] if f["id_alumno"] in cal.index else None
        puntaje = "" if c is None else f"{c['puntaje_clinico']}{'' if c['completa'] else ' (provisional)'}"
        pend = "" if c is None else c["pendiente_profesor"]
        lineas.append(f"| {f['id_alumno']} | {f['cobertura_pct']} % | {puntaje} | {pend} | {f['alertas'] or '—'} |")
    return "\n".join(lineas) + "\n"


def escribir_resumenes(revision: pd.DataFrame, calificacion: pd.DataFrame, carpeta: Path) -> list[Path]:
    rutas = []
    for prof in sorted(revision["id_profesor"].unique()):
        p = Path(carpeta) / f"resumen_{prof}.md"
        p.write_text(resumen_profesor(prof, revision, calificacion), encoding="utf-8")
        rutas.append(p)
    return rutas
