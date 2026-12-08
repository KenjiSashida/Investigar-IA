"""Carga de las rúbricas que llena cada docente.

Cada docente tiene su propia hoja (Google Sheets) dentro de la carpeta compartida
«Captura de rúbricas docentes». La hoja tiene una pestaña «Captura» con:

* C1: clave del docente (P01…P12) · C2: ciclo.
* Fila 4: encabezados. De la fila 5 en adelante: un residente por fila.

Hay dos formas de leerlas en la computadora que califica:

1. **Carpeta local** (`leer_carpeta`): archivos .xlsx descargados de Drive
   (Archivo → Descargar → Excel) o sincronizados con Google Drive para escritorio.
2. **Directo de Drive** (`leer_drive`): con `gspread` y la cuenta institucional del
   profesor. Las credenciales viven fuera del repo (ver docs/captura-drive.md).
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from .carga import normalizar_columna
from .nucleo_comun import COLUMNAS_CAPTURA

PESTANA = "Captura"
FILA_ENCABEZADOS = 4  # 1-based
COLUMNAS_CALCULADAS = ("d1_nivel", "total_pts", "nota", "estado")


def _tabla_desde_filas(filas: list[list], origen: str) -> pd.DataFrame:
    """Convierte las filas crudas de la pestaña Captura en tabla con clave de docente."""
    if len(filas) < FILA_ENCABEZADOS:
        raise ValueError(f"{origen}: la pestaña «{PESTANA}» está vacía o incompleta")
    id_profesor = str(filas[0][2] if len(filas[0]) > 2 else "").strip()
    if not id_profesor:
        raise ValueError(f"{origen}: falta la clave del docente en la celda C1")
    encabezados = [normalizar_columna(c) for c in filas[FILA_ENCABEZADOS - 1]]
    faltan = [c for c in COLUMNAS_CAPTURA if c not in encabezados]
    if faltan:
        raise ValueError(f"{origen}: faltan columnas {faltan}")
    n = len(encabezados)
    datos = [list(f)[:n] + [None] * (n - len(f)) for f in filas[FILA_ENCABEZADOS:]]
    df = pd.DataFrame(datos, columns=encabezados)[COLUMNAS_CAPTURA]
    df = df[df["codigo_residente"].fillna("").astype(str).str.strip() != ""].copy()
    df["codigo_residente"] = df["codigo_residente"].astype(str).str.strip().str.upper()
    df.insert(0, "id_profesor", id_profesor)
    df["origen"] = origen
    return df


def leer_archivo(ruta: str | Path) -> pd.DataFrame:
    """Lee la pestaña Captura de un .xlsx de docente (valores, no fórmulas)."""
    from openpyxl import load_workbook

    ruta = Path(ruta)
    wb = load_workbook(ruta, data_only=True, read_only=True)
    if PESTANA not in wb.sheetnames:
        raise ValueError(f"{ruta.name}: no tiene la pestaña «{PESTANA}»")
    filas = [list(f) for f in wb[PESTANA].iter_rows(values_only=True)]
    return _tabla_desde_filas(filas, ruta.name)


def leer_carpeta(carpeta: str | Path) -> pd.DataFrame:
    """Lee todas las hojas de docentes (.xlsx) de una carpeta."""
    archivos = sorted(p for p in Path(carpeta).glob("*.xlsx") if not p.name.startswith(("~$", ".")))
    tablas = []
    for p in archivos:
        try:
            tablas.append(leer_archivo(p))
        except ValueError as e:
            print(f"AVISO: se omite {p.name}: {e}")
    if not tablas:
        raise FileNotFoundError(f"No hay hojas de captura válidas en {carpeta}")
    return _sin_duplicados(pd.concat(tablas, ignore_index=True))


def leer_drive(id_carpeta: str, credenciales: str | Path | None = None) -> pd.DataFrame:
    """Lee directamente de Google Drive todas las hojas de la carpeta indicada.

    Requiere ``pip install gspread`` y una autorización OAuth de escritorio
    (``credentials.json``) guardada fuera del repo; la primera vez abre el navegador.
    """
    try:
        import gspread
    except ImportError as e:  # pragma: no cover - depende del equipo
        raise ImportError("Para leer de Drive instale gspread: pip install gspread") from e

    kw = {"credentials_filename": str(credenciales)} if credenciales else {}
    gc = gspread.oauth(**kw)  # pragma: no cover
    tablas = []
    for meta in gc.list_spreadsheet_files(folder_id=id_carpeta):  # pragma: no cover
        try:
            hoja = gc.open_by_key(meta["id"]).worksheet(PESTANA)
            tablas.append(_tabla_desde_filas(hoja.get_all_values(), meta["name"]))
        except (ValueError, gspread.WorksheetNotFound) as e:
            print(f"AVISO: se omite {meta['name']}: {e}")
    if not tablas:  # pragma: no cover
        raise FileNotFoundError("No hay hojas de captura válidas en la carpeta de Drive")
    return _sin_duplicados(pd.concat(tablas, ignore_index=True))


def _sin_duplicados(df: pd.DataFrame) -> pd.DataFrame:
    """Si un docente repite a un residente, se queda la última fila y se avisa."""
    dup = df.duplicated(["id_profesor", "codigo_residente"], keep="last")
    for _, f in df[dup].iterrows():
        print(f"AVISO: {f['id_profesor']} capturó dos veces a {f['codigo_residente']}; se usa la última fila")
    return df[~dup].reset_index(drop=True)
