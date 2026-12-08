"""Pruebas del Núcleo Común y de la captura en Drive (datos ficticios)."""
from pathlib import Path

import pandas as pd
import pytest

from evaluacion_ortodoncia import captura_docentes, concentrado as conc, plantillas_captura
from evaluacion_ortodoncia.nucleo_comun import calificar_captura, calificar_fila, concentrado, truncar

EJ = Path(__file__).resolve().parents[1] / "datos" / "ejemplo"


def _captura() -> pd.DataFrame:
    tablas = []
    for p in sorted((EJ / "captura_docentes").glob("*.csv")):
        df = pd.read_csv(p, dtype=str)
        df.insert(0, "id_profesor", p.stem)
        tablas.append(df)
    return pd.concat(tablas, ignore_index=True)


def test_truncado_sin_redondeo():
    assert truncar(5.96) == 5.9
    assert truncar(6.0) == 6.0
    assert truncar(9.025) == 9.0


@pytest.mark.parametrize("prof,res,total,acta,estado", [
    ("P90", "R1-01", 96.25, 9.6, "Aprobado"),
    ("P90", "R1-02", 81.0, 8.1, "Aprobado"),                       # D4 no evaluada
    ("P90", "R2-01", 71.5, 7.1, "Aprobado"),                       # candado de reporte
    ("P90", "R3-01", 73.0, 7.3, "No acreditado · candado clínico"),  # abandono > 90 días
    ("P91", "R1-01", 90.25, 9.0, "Aprobado"),
    ("P91", "R2-01", 90.0, 9.0, "No acreditado · candado clínico"),  # D5 Insuficiente
    ("P91", "R3-01", 100.0, 10.0, "Aprobado"),
])
def test_nivel1(prof, res, total, acta, estado):
    cal = calificar_captura(_captura())
    f = cal[(cal.id_profesor == prof) & (cal.codigo_residente == res)].iloc[0]
    assert f.total_pts == pytest.approx(total)
    assert f.nota_acta == acta
    assert f.estado == estado


def test_d1_por_pacientes():
    base = dict(anio="R2", d2_reporte="Excelente", d3_teoria="Excelente", d4_examen="Excelente", d5_expediente="Excelente")
    niveles = [calificar_fila({**base, "pacientes_con_academico": n})["d1_nivel"] for n in (0, 1, 2, 3, 5)]
    assert niveles == ["Insuficiente", "Suficiente", "Satisfactorio", "Excelente", "Excelente"]


def test_concentrado_nivel2():
    con = concentrado(calificar_captura(_captura()), pd.read_csv(EJ / "coordinacion.csv"))
    f = con.set_index("codigo_residente")
    assert f.loc["R1-01", "final_real"] == pytest.approx(9.07)
    assert f.loc["R1-01", "final_acta"] == 9.0
    assert f.loc["R3-01", "final_acta"] == 7.9
    assert "candado clínico" in f.loc["R3-01", "banderas"]
    assert f.loc["R1-02", "final_acta"] == 6.6
    assert "Investigación sin avance" in f.loc["R1-02", "banderas"]


def test_plantilla_ida_y_vuelta(tmp_path):
    """La hoja generada se vuelve a leer igual que si viniera de Drive."""
    ej = pd.read_csv(EJ / "captura_docentes" / "P90.csv", dtype=str)
    plantillas_captura.hoja_docente("P90", "Docente ficticio", "2026-2027", ej).save(tmp_path / "Rubrica_P90.xlsx")
    plantillas_captura.hoja_docente("P92", "Vacío", "2026-2027").save(tmp_path / "Rubrica_P92.xlsx")
    leida = captura_docentes.leer_carpeta(tmp_path)
    assert set(leida.id_profesor) == {"P90"}  # la hoja vacía no aporta filas
    assert list(leida.codigo_residente) == ["R1-01", "R1-02", "R2-01", "R3-01"]
    xlsx, md = conc.ejecutar(leida, None, tmp_path / "salidas")
    assert xlsx.exists() and md[0].name == "resumen_rubrica_P90.md"
