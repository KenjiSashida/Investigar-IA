"""Módulo de carga: lee las tablas (CSV o Excel exportados del Google Form/Sheet) y homologa columnas."""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path

import pandas as pd

TABLAS = ("alumnos", "profesores", "pacientes", "reportes")
TABLAS_OPCIONALES = ("captura_profesor",)


def normalizar_columna(nombre: str) -> str:
    """'Código de expediente ' → 'codigo_de_expediente'."""
    s = unicodedata.normalize("NFKD", str(nombre)).encode("ascii", "ignore").decode()
    s = re.sub(r"[^0-9a-zA-Z]+", "_", s.strip().lower())
    return s.strip("_")


def cargar_tabla(ruta: str | Path) -> pd.DataFrame:
    ruta = Path(ruta)
    if ruta.suffix.lower() in (".xlsx", ".xlsm", ".xls"):
        df = pd.read_excel(ruta, dtype=str)
    else:
        df = pd.read_csv(ruta, dtype=str, encoding="utf-8-sig")
    df.columns = [normalizar_columna(c) for c in df.columns]
    return df


def _buscar(carpeta: Path, nombre: str) -> Path | None:
    for ext in (".csv", ".xlsx", ".xlsm"):
        p = carpeta / f"{nombre}{ext}"
        if p.exists():
            return p
    return None


def cargar_base(carpeta: str | Path) -> dict[str, pd.DataFrame]:
    """Carga todas las tablas de una carpeta. Falla si falta una obligatoria."""
    carpeta = Path(carpeta)
    base: dict[str, pd.DataFrame] = {}
    for nombre in TABLAS + TABLAS_OPCIONALES:
        p = _buscar(carpeta, nombre)
        if p is None:
            if nombre in TABLAS:
                raise FileNotFoundError(f"Falta la tabla '{nombre}' (.csv o .xlsx) en {carpeta}")
            continue
        base[nombre] = cargar_tabla(p)
    return base
