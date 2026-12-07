"""Modelado (avances posteriores de la maestría).

Por ahora: segmentación no supervisada de perfiles de desempeño con k-means.
Cuando haya varios periodos de datos reales, aquí irá el modelo supervisado
(p. ej. predecir riesgo de calificación baja o de tratamiento estancado).
"""
from __future__ import annotations

import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

VARIABLES = ["cobertura_pct", "entregas_tarde", "campos_incompletos", "sin_evidencia", "notas_sin_atender"]


def segmentar_perfiles(revision: pd.DataFrame, k: int = 3, semilla: int = 42) -> pd.DataFrame:
    """Agrupa pares alumno–profesor por su comportamiento de entrega. Devuelve la revisión con columna `perfil`."""
    df = revision.copy()
    if len(df) < k:
        df["perfil"] = 0
        return df
    X = StandardScaler().fit_transform(df[VARIABLES].astype(float))
    df["perfil"] = KMeans(n_clusters=k, n_init=10, random_state=semilla).fit_predict(X)
    return df
