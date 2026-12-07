"""Módulo de limpieza: reglas estándar y documentadas para que todos los datos se traten igual."""
from __future__ import annotations

import pandas as pd


def _texto(s: pd.Series) -> pd.Series:
    return s.fillna("").astype(str).str.strip()


def limpiar_alumnos(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["correo"] = _texto(df["correo"]).str.lower()
    df["id_alumno"] = _texto(df["id_alumno"]).str.upper()
    return df.drop_duplicates("id_alumno")


def limpiar_pacientes(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for c in ("id_paciente", "id_alumno", "id_profesor"):
        df[c] = _texto(df[c]).str.upper()
    df["estado"] = _texto(df["estado"]).str.lower()
    return df.drop_duplicates(["id_paciente", "id_alumno", "id_profesor"])


def limpiar_reportes(df: pd.DataFrame, alumnos: pd.DataFrame) -> pd.DataFrame:
    """Normaliza textos, fechas e ids; liga cada reporte a su id_alumno por correo.

    Si un alumno envió dos veces el mismo paciente en el mismo periodo se conserva el último envío.
    Reportes de correos desconocidos quedan con id_alumno vacío (se señalan en validación).
    """
    df = df.copy()
    texto = ["correo", "periodo", "id_profesor", "id_paciente", "fase_actual", "avances",
             "objetivos_siguiente", "nota_profesor_previa", "atencion_nota", "incidencias", "liga_evidencia"]
    for c in texto:
        if c not in df:
            df[c] = ""
        df[c] = _texto(df[c])
    df["correo"] = df["correo"].str.lower()
    df["id_paciente"] = df["id_paciente"].str.upper()
    df["id_profesor"] = df["id_profesor"].str.upper()
    df["marca_temporal"] = pd.to_datetime(df["marca_temporal"], errors="coerce")
    df["citas_periodo"] = pd.to_numeric(df.get("citas_periodo"), errors="coerce")
    df["autoevaluacion"] = pd.to_numeric(df.get("autoevaluacion"), errors="coerce")
    df = df.merge(alumnos[["correo", "id_alumno"]], on="correo", how="left")
    df["id_alumno"] = df["id_alumno"].fillna("")
    df = (df.sort_values("marca_temporal")
            .drop_duplicates(["correo", "periodo", "id_paciente"], keep="last")
            .reset_index(drop=True))
    return df


def limpiar_base(base: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    alumnos = limpiar_alumnos(base["alumnos"])
    limpia = dict(base)
    limpia["alumnos"] = alumnos
    limpia["pacientes"] = limpiar_pacientes(base["pacientes"])
    limpia["reportes"] = limpiar_reportes(base["reportes"], alumnos)
    return limpia
