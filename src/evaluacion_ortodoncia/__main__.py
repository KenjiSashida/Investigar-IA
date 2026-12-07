"""Uso: python -m evaluacion_ortodoncia --datos datos/ejemplo --periodo 2026-11 --salida salidas/"""
from __future__ import annotations

import argparse
from pathlib import Path

from . import calificacion, carga, exploracion, limpieza, modelado, reportes, validacion
from .config import cargar_rubrica


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description="Revisión y calificación de reportes de pacientes")
    ap.add_argument("--datos", required=True, help="Carpeta con alumnos, profesores, pacientes, reportes (.csv/.xlsx)")
    ap.add_argument("--periodo", required=True, help="Periodo AAAA-MM")
    ap.add_argument("--salida", default="salidas", help="Carpeta de resultados")
    ap.add_argument("--graficas", action="store_true", help="Generar gráficas PNG")
    a = ap.parse_args(argv)

    rubrica = cargar_rubrica()
    salida = Path(a.salida)
    salida.mkdir(parents=True, exist_ok=True)

    base = limpieza.limpiar_base(carga.cargar_base(a.datos))                       # 1-2 carga y limpieza
    rev = validacion.revisar_periodo(base, a.periodo, rubrica)                       # 3 revisión automática
    rev = modelado.segmentar_perfiles(rev)                                           # 6 modelado (perfiles)
    cal = calificacion.calificar(rev, base.get("captura_profesor"), rubrica)         # 5 rúbrica
    xlsx = reportes.exportar_excel(rev, cal, salida / f"revision_{a.periodo}.xlsx")  # 7 reportes
    md = reportes.escribir_resumenes(rev, cal, salida)
    if a.graficas:                                                                   # 4 exploración
        exploracion.grafica_cobertura(rev, salida)
        exploracion.grafica_fases(base["pacientes"], salida)
        exploracion.mapa_criterios(cal, salida)

    huerfanos = validacion.reportes_sin_alumno(base, a.periodo)
    print(f"Revisados {len(rev)} pares alumno–profesor del periodo {a.periodo}.")
    print(f"Excel: {xlsx}")
    print("Resúmenes: " + ", ".join(str(p) for p in md))
    if len(huerfanos):
        print(f"AVISO: {len(huerfanos)} reportes de correos que no están en Alumnos.")


if __name__ == "__main__":
    main()
