"""Exploración: gráficas con formato común para ver el estado del grupo de un vistazo."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
import seaborn as sns  # noqa: E402

sns.set_theme(style="whitegrid")


def grafica_cobertura(revision: pd.DataFrame, salida: Path) -> Path:
    """Barras: % de pacientes reportados por alumno, separado por profesor."""
    fig, ax = plt.subplots(figsize=(8, 4))
    sns.barplot(data=revision, x="id_alumno", y="cobertura_pct", hue="id_profesor", ax=ax)
    ax.axhline(80, ls="--", c="gray", lw=1)
    ax.set(xlabel="Alumno", ylabel="Cobertura (%)", ylim=(0, 105), title="Pacientes reportados vs asignados")
    fig.tight_layout()
    ruta = Path(salida) / "cobertura.png"
    fig.savefig(ruta, dpi=150)
    plt.close(fig)
    return ruta


def grafica_fases(pacientes: pd.DataFrame, salida: Path) -> Path:
    """Distribución de pacientes activos por fase de tratamiento y profesor."""
    act = pacientes[pacientes["estado"] == "activo"]
    fig, ax = plt.subplots(figsize=(8, 4))
    sns.countplot(data=act, y="fase", hue="id_profesor", ax=ax)
    ax.set(xlabel="Pacientes", ylabel="", title="Pacientes activos por fase")
    fig.tight_layout()
    ruta = Path(salida) / "fases.png"
    fig.savefig(ruta, dpi=150)
    plt.close(fig)
    return ruta


def mapa_criterios(calificacion: pd.DataFrame, salida: Path) -> Path:
    """Mapa de calor alumno × criterio (nivel 1–4) para detectar debilidades comunes."""
    crit = ["C1", "C2", "C3", "C4", "C5", "C6", "C7"]
    tabla = (calificacion.assign(fila=calificacion["id_alumno"] + " / " + calificacion["id_profesor"])
             .set_index("fila")[crit].apply(pd.to_numeric, errors="coerce"))
    fig, ax = plt.subplots(figsize=(7, 0.5 * len(tabla) + 1.5))
    sns.heatmap(tabla, vmin=1, vmax=4, annot=True, cmap="RdYlGn", cbar_kws={"label": "Nivel"}, ax=ax)
    ax.set(xlabel="Criterio", ylabel="", title="Niveles por criterio")
    fig.tight_layout()
    ruta = Path(salida) / "criterios.png"
    fig.savefig(ruta, dpi=150)
    plt.close(fig)
    return ruta
