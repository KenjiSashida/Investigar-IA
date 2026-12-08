"""Califica en una sola computadora las rúbricas que llenaron los docentes.

Uso (carpeta con los .xlsx descargados de Drive):
    PYTHONPATH=src python -m evaluacion_ortodoncia.concentrado --captura ruta/carpeta \
        --coordinacion ruta/Coordinacion.xlsx --salida salidas

Uso (directo de Drive, con gspread y la cuenta institucional):
    PYTHONPATH=src python -m evaluacion_ortodoncia.concentrado --drive ID_CARPETA --salida salidas

Salidas: concentrado_AAAA-MM-DD.xlsx (Concentrado, Por docente, Captura) y un
resumen_rubrica_PXX.md por docente.
"""
from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

import pandas as pd

from . import captura_docentes
from .carga import cargar_tabla
from .nucleo_comun import calificar_captura, concentrado


def leer_coordinacion(ruta: str | Path | None) -> pd.DataFrame | None:
    """Lee el examen final e investigación (.csv o .xlsx con encabezados en la fila 4)."""
    if not ruta:
        return None
    ruta = Path(ruta)
    if ruta.suffix.lower() == ".xlsx":
        df = pd.read_excel(ruta, header=3, dtype=str)
        df.columns = [str(c).strip() for c in df.columns]
    else:
        df = cargar_tabla(ruta)
    df = df[df["codigo_residente"].fillna("").astype(str).str.strip() != ""].copy()
    df["codigo_residente"] = df["codigo_residente"].astype(str).str.strip().str.upper()
    return df


def resumen_docente(id_profesor: str, cal: pd.DataFrame) -> str:
    """Resumen breve para cada docente: sus residentes, nota y alertas."""
    c = cal[cal["id_profesor"] == id_profesor].sort_values("codigo_residente")
    lineas = [f"# Rúbrica · {id_profesor}", "",
              f"Residentes capturados: {len(c)} · Promedio: {c['nota_real'].mean():.2f}", "",
              "| Residente | Año | D1 | Nota | Estado |", "|---|---|---|---|---|"]
    for _, f in c.iterrows():
        lineas.append(f"| {f['codigo_residente']} | {f['anio']} | {f['d1_nivel']} | {f['nota_acta']:.1f} | {f['estado']} |")
    alertas = c[c["candado_clinico"] | c["candado_reporte"]]
    if len(alertas):
        lineas += ["", "**Alertas**"]
        for _, f in alertas.iterrows():
            m = []
            if f["candado_clinico"]:
                m.append("candado clínico (D1 o D5 < 60 %)")
            if f["candado_reporte"]:
                m.append("2 o más reportes omitidos: D2 limitado a Insuficiente")
            lineas.append(f"- {f['codigo_residente']}: " + "; ".join(m))
    return "\n".join(lineas) + "\n"


def ejecutar(captura: pd.DataFrame, coordinacion: pd.DataFrame | None, salida: Path) -> tuple[Path, list[Path]]:
    salida.mkdir(parents=True, exist_ok=True)
    cal = calificar_captura(captura)
    con = concentrado(cal, coordinacion)
    xlsx = salida / f"concentrado_{date.today().isoformat()}.xlsx"
    por_docente = cal.pivot_table(index="codigo_residente", columns="id_profesor", values="nota_acta", aggfunc="first")
    with pd.ExcelWriter(xlsx, engine="openpyxl") as xw:
        con.to_excel(xw, sheet_name="Concentrado", index=False)
        por_docente.to_excel(xw, sheet_name="Por docente")
        cal.to_excel(xw, sheet_name="Captura calificada", index=False)
    resumenes = []
    for prof in sorted(cal["id_profesor"].unique()):
        p = salida / f"resumen_rubrica_{prof}.md"
        p.write_text(resumen_docente(prof, cal), encoding="utf-8")
        resumenes.append(p)
    return xlsx, resumenes


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description="Concentrado de rúbricas docentes")
    fuente = ap.add_mutually_exclusive_group(required=True)
    fuente.add_argument("--captura", help="Carpeta con las hojas .xlsx de los docentes")
    fuente.add_argument("--drive", help="ID de la carpeta de Drive con las hojas de los docentes")
    ap.add_argument("--credenciales", help="credentials.json de OAuth (fuera del repo)")
    ap.add_argument("--coordinacion", help="Hoja de examen final e investigación (.xlsx o .csv)")
    ap.add_argument("--salida", default="salidas")
    a = ap.parse_args(argv)

    if a.drive:
        captura = captura_docentes.leer_drive(a.drive, a.credenciales)
    else:
        captura = captura_docentes.leer_carpeta(a.captura)
    xlsx, md = ejecutar(captura, leer_coordinacion(a.coordinacion), Path(a.salida))
    print(f"Docentes: {captura['id_profesor'].nunique()} · Filas: {len(captura)}")
    print(f"Excel: {xlsx}")
    print("Resúmenes: " + ", ".join(p.name for p in md))


if __name__ == "__main__":
    main()
