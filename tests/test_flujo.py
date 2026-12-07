from pathlib import Path

import pandas as pd
import pytest

from evaluacion_ortodoncia import calificacion, carga, limpieza, validacion
from evaluacion_ortodoncia.__main__ import main
from evaluacion_ortodoncia.config import cargar_rubrica

EJEMPLO = Path(__file__).resolve().parents[1] / "datos" / "ejemplo"
R = cargar_rubrica()


@pytest.fixture
def base():
    return limpieza.limpiar_base(carga.cargar_base(EJEMPLO))


def test_normalizar_columna():
    assert carga.normalizar_columna(" Código de expediente ") == "codigo_de_expediente"


def test_fecha_limite():
    assert validacion.fecha_limite("2026-11", R) == pd.Timestamp("2026-12-05 23:59:59")


def test_revision(base):
    rev = validacion.revisar_periodo(base, "2026-11", R).set_index(["id_alumno", "id_profesor"])
    a = rev.loc[("R2-01", "P01")]
    assert (a.pacientes_asignados, a.pacientes_reportados, a.cobertura_pct) == (2, 1, 50)
    assert (a.C1, a.C2, a.C4_auto, a.C6_auto) == (4, 2, 4, 4)
    assert "Faltan 1 de 2" in a.alertas

    b = rev.loc[("R2-01", "P02")]
    assert b.C1 == 3  # entregó el 7 de dic: tarde pero dentro de los días de gracia
    assert b.C4_auto == 2 and "avances demasiado breves" in b.alertas

    c = rev.loc[("R2-02", "P01")]
    assert (c.C1, c.C2) == (1, 1)


def test_puntaje_final():
    todos = dict.fromkeys(R.pesos, 4)
    assert calificacion.puntaje_final(todos, R) == 100
    assert calificacion.puntaje_final({**todos, "C6": None}, R) == 100
    assert calificacion.puntaje_final(dict.fromkeys(R.pesos, 2), R) == 50


def test_calificar(base):
    rev = validacion.revisar_periodo(base, "2026-11", R)
    cal = calificacion.calificar(rev, base["captura_profesor"], R).set_index(["id_alumno", "id_profesor"])
    assert cal.loc[("R2-01", "P01")].completa
    p02 = cal.loc[("R2-01", "P02")]
    assert p02.C4 == 1  # 2 automático, -1 del profesor
    assert "sin comentario" in p02.avisos
    assert not cal.loc[("R2-02", "P01")].completa


def test_cli(tmp_path):
    main(["--datos", str(EJEMPLO), "--periodo", "2026-11", "--salida", str(tmp_path), "--graficas"])
    assert (tmp_path / "revision_2026-11.xlsx").exists()
    assert (tmp_path / "resumen_P01.md").exists()
    assert (tmp_path / "criterios.png").exists()
