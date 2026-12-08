"""Genera las hojas de captura (.xlsx) que se suben a Drive como Google Sheets.

* Una hoja por docente («Rúbrica · P01 · …»): pestañas Instrucciones, Captura y Catálogos.
  La calificación del docente (Cᵢ) se ve en vivo con fórmulas; el programa en Python
  la vuelve a calcular con `nucleo_comun` para no depender de las fórmulas.
* Una hoja de coordinación con el Examen final anual y la Investigación por residente.

Uso:
    PYTHONPATH=src python -m evaluacion_ortodoncia.plantillas_captura --salida plantillas_drive \
        --docentes datos/ejemplo/profesores.csv --ejemplo
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

from .nucleo_comun import NIVELES, NO_EVALUADA, PESOS_POR_ANIO

FILAS = 120  # residentes posibles por docente (43 activos hoy)
AZUL = PatternFill("solid", fgColor="1F3864")
GRIS = PatternFill("solid", fgColor="E7E6E6")
VERDE = PatternFill("solid", fgColor="E2EFDA")
BLANCO = Font(color="FFFFFF", bold=True)

ENCABEZADOS = [  # (columna, encabezado, ancho, nota)
    ("A", "codigo_residente", 16, "Clave del residente (p. ej. R2-07). Nunca el nombre."),
    ("B", "anio", 7, "R1, R2 o R3"),
    ("C", "corte", 12, "Fecha de corte AAAA-MM-DD"),
    ("D", "pacientes_con_academico", 12, "Pacientes que el residente atiende con usted"),
    ("E", "abandono_mas_90_dias", 12, "¿Algún paciente con más de 90 días sin atención ni justificación?"),
    ("F", "d2_reporte", 14, "D2 · Reporte de pacientes"),
    ("G", "reportes_omitidos_sin_justificar", 12, "Reportes omitidos sin justificación en el corte"),
    ("H", "d3_teoria", 14, "D3 · Teoría, seminarios, tareas y autoría con IA"),
    ("I", "d4_examen", 14, "D4 · Examen"),
    ("J", "d5_expediente", 14, "D5 · Expediente, SMILE, bioseguridad y profesionalismo"),
    ("K", "observaciones", 40, "Comentario breve (opcional)"),
    ("L", "d1_nivel", 14, "Automático"),
    ("M", "total_pts", 10, "Automático"),
    ("N", "nota", 8, "Automático (0–10, 1 decimal truncado)"),
    ("O", "estado", 28, "Automático"),
]
AYUDANTES = ["v1", "v2", "v3", "v4", "v5", "w2", "w3", "w4", "w5", "suma_w"]  # P..Y


def _formulas(r: int) -> dict[str, str]:
    cat = "Catalogos!$A$2:$B$6"
    vacio = f'IF($A{r}="","",'

    def val(col: str) -> str:
        return f'{vacio}IF({col}{r}="{NO_EVALUADA}",-1,IFERROR(VLOOKUP({col}{r},{cat},2,FALSE),0)))'

    def peso(col_cat: str) -> str:
        return f"{vacio}INDEX(Catalogos!${col_cat}$2:${col_cat}$4,MATCH(B{r},Catalogos!$D$2:$D$4,0)))"

    return {
        "L": f'={vacio}IF(OR(E{r}="Sí",N(D{r})<=0),"Insuficiente",IF(D{r}>=3,"Excelente",'
             f'IF(D{r}=2,"Satisfactorio","Suficiente"))))',
        "P": f"={vacio}VLOOKUP(L{r},{cat},2,FALSE))",
        "Q": f"={vacio}IF(N(G{r})>=2,MIN(55,IFERROR(VLOOKUP(F{r},{cat},2,FALSE),0)),"
             f"IFERROR(VLOOKUP(F{r},{cat},2,FALSE),0)))",
        "R": "=" + val("H"), "S": "=" + val("I"), "T": "=" + val("J"),
        "U": "=" + peso("E"), "V": "=" + peso("F"), "W": "=" + peso("G"), "X": "=" + peso("H"),
        "Y": f"={vacio}U{r}+(R{r}>=0)*V{r}+(S{r}>=0)*W{r}+(T{r}>=0)*X{r})",
        "M": f"={vacio}0.6*P{r}+40*(U{r}*Q{r}+(R{r}>=0)*V{r}*R{r}+(S{r}>=0)*W{r}*S{r}"
             f"+(T{r}>=0)*X{r}*T{r})/(100*Y{r}))",
        "N": f"={vacio}TRUNC(M{r}/10+0.000000001,1))",
        "O": f'={vacio}IF(OR(P{r}<60,AND(T{r}>=0,T{r}<60)),"No acreditado · candado clínico",'
             f'IF(M{r}/10>=6,"Aprobado","No aprobado")))',
    }


def _catalogos(wb: Workbook) -> None:
    ws = wb.create_sheet("Catalogos")
    ws.append(["nivel", "valor_pct", "", "anio", "peso_D2", "peso_D3", "peso_D4", "peso_D5"])
    anios = list(PESOS_POR_ANIO.items())
    niveles = list(NIVELES.items())
    for i in range(max(len(niveles), len(anios))):
        n = niveles[i] if i < len(niveles) else ("", "")
        a = [anios[i][0], *anios[i][1].values()] if i < len(anios) else []
        ws.append([n[0], n[1], "", *a])
    ws["A9"] = "No evaluada (solo D3–D5): su peso se reparte dentro del 40 % de D2–D5. D1 siempre pesa 60 %."
    ws.sheet_state = "visible"


def _instrucciones(wb: Workbook, nombre: str) -> None:
    ws = wb.active
    ws.title = "Instrucciones"
    texto = [
        f"Rúbrica docente · Núcleo Común · {nombre}",
        "",
        "1. Vaya a la pestaña «Captura». Escriba una fila por residente que atiende con usted.",
        "2. Use solo la clave del residente (p. ej. R2-07), nunca su nombre. Los pacientes van por código de expediente.",
        "3. Llene las columnas blancas. Las verdes se calculan solas y muestran su calificación (0–10).",
        "4. D1 (60 %) se calcula con el número de pacientes que el residente atiende con usted: 3 o más Excelente, "
        "2 Satisfactorio, 1 Suficiente, 0 Insuficiente. Si algún paciente lleva más de 90 días sin atención ni "
        "justificación, D1 queda en Insuficiente.",
        "5. Niveles de D2–D5: Excelente 100 · Satisfactorio 85 · Suficiente 60 · Insuficiente 55 · No aplica 0. "
        "«No evaluada» (solo D3, D4 y D5) reparte su peso entre las demás.",
        "6. Si el residente omitió 2 o más reportes sin justificación, D2 queda como máximo en Insuficiente.",
        "7. Si D1 o D5 quedan debajo de 60 %, aparece «No acreditado · candado clínico» y la academia lo revisa.",
        "8. La nota se muestra con 1 decimal truncado, sin redondear (5.96 → 5.9). Aprueba con 6.0.",
        "9. Todo se guarda solo. La coordinación junta las hojas de todos los docentes y calcula el concentrado.",
        "",
        "Solo usted y la coordinación tienen acceso a esta hoja.",
    ]
    for i, t in enumerate(texto, 1):
        ws.cell(i, 1, t).alignment = Alignment(wrap_text=True, vertical="top")
    ws["A1"].font = Font(bold=True, size=14)
    ws.column_dimensions["A"].width = 120


def hoja_docente(id_profesor: str, nombre: str, ciclo: str, ejemplo: pd.DataFrame | None = None) -> Workbook:
    """Construye la hoja de captura de un docente."""
    wb = Workbook()
    _instrucciones(wb, f"{id_profesor} · {nombre}")
    ws = wb.create_sheet("Captura")
    ws["A1"], ws["B1"], ws["C1"], ws["D1"] = "Docente", nombre, id_profesor, "← clave, no cambiar"
    ws["A2"], ws["C2"] = "Ciclo", ciclo
    ws["A1"].font = ws["A2"].font = Font(bold=True)
    for col, enc, ancho, nota in ENCABEZADOS:
        c = ws[f"{col}4"]
        c.value = enc
        c.fill, c.font = AZUL, BLANCO
        c.alignment = Alignment(wrap_text=True, vertical="center")
        ws[f"{col}3"] = nota
        ws[f"{col}3"].alignment = Alignment(wrap_text=True, vertical="top")
        ws[f"{col}3"].font = Font(italic=True, size=8, color="595959")
        ws.column_dimensions[col].width = ancho
    for i, enc in enumerate(AYUDANTES):
        col = chr(ord("P") + i)
        ws[f"{col}4"] = enc
        ws[f"{col}4"].fill = GRIS
        ws[f"{col}3"] = "cálculo, no editar" if i == 0 else None
        ws.column_dimensions[col].width = 6
    ws.row_dimensions[3].height = 48
    ws.row_dimensions[4].height = 42
    ws.freeze_panes = "B5"

    for r in range(5, 5 + FILAS):
        for col, f in _formulas(r).items():
            ws[f"{col}{r}"] = f
        for col in "LMNO":
            ws[f"{col}{r}"].fill = VERDE

    rango = f"5:{4 + FILAS}"
    a, b = rango.split(":")
    niveles = ",".join(NIVELES)
    validaciones = [
        (f'"{",".join(PESOS_POR_ANIO)}"', "B"),
        ('"Sí,No"', "E"),
        (f'"{niveles}"', "F"),
        (f'"{niveles},{NO_EVALUADA}"', "H"), (f'"{niveles},{NO_EVALUADA}"', "I"), (f'"{niveles},{NO_EVALUADA}"', "J"),
    ]
    for formula, col in validaciones:
        dv = DataValidation(type="list", formula1=formula, allow_blank=True, showErrorMessage=True)
        dv.add(f"{col}{a}:{col}{b}")
        ws.add_data_validation(dv)
    for col in "DG":
        dv = DataValidation(type="whole", operator="between", formula1="0", formula2="60", allow_blank=True)
        dv.add(f"{col}{a}:{col}{b}")
        ws.add_data_validation(dv)

    if ejemplo is not None:
        for i, (_, f) in enumerate(ejemplo.iterrows()):
            for col, enc, *_ in ENCABEZADOS[:11]:
                v = f.get(enc)
                if pd.notna(v) and str(v) != "":
                    ws[f"{col}{5 + i}"] = int(v) if enc in ("pacientes_con_academico", "reportes_omitidos_sin_justificar") else v
    _catalogos(wb)
    return wb


def hoja_coordinacion(ciclo: str, ejemplo: pd.DataFrame | None = None) -> Workbook:
    """Hoja de la coordinación: Examen final anual (25 %) e Investigación (15 %) por residente."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Examen e investigacion"
    ws["A1"] = f"Coordinación · Examen final anual (25 %) e Investigación (15 %) · ciclo {ciclo}"
    ws["A1"].font = Font(bold=True, size=13)
    ws["A2"] = ("Escala 0–10. Investigación: R1 protocolo · R2 recopilación y desarrollo · "
                "R3 resultados, conclusiones y redacción. Sin avance = 0.")
    enc = ["codigo_residente", "anio", "examen_final", "investigacion", "observaciones"]
    for i, e in enumerate(enc, 1):
        c = ws.cell(4, i, e)
        c.fill, c.font = AZUL, BLANCO
        ws.column_dimensions[chr(64 + i)].width = 18 if i < 5 else 40
    if ejemplo is not None:
        for r, (_, f) in enumerate(ejemplo.iterrows(), 5):
            for i, e in enumerate(enc, 1):
                if e in f and pd.notna(f[e]):
                    ws.cell(r, i, f[e])
    ws.freeze_panes = "A5"
    return wb


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description="Genera las hojas de captura para Drive")
    ap.add_argument("--salida", default="plantillas_drive")
    ap.add_argument("--docentes", help="CSV con id_profesor,nombre (una hoja por docente)")
    ap.add_argument("--ciclo", default="2026-2027")
    ap.add_argument("--ejemplo", action="store_true", help="Incluye la plantilla con datos ficticios")
    a = ap.parse_args(argv)
    salida = Path(a.salida)
    salida.mkdir(parents=True, exist_ok=True)
    if a.ejemplo:
        raiz = Path(__file__).resolve().parents[2] / "datos" / "ejemplo"
        ej = pd.read_csv(raiz / "captura_docentes" / "P90.csv", dtype=str)
        hoja_docente("P90", "Docente de ejemplo (ficticio)", a.ciclo, ej).save(salida / "Rubrica_PLANTILLA_ejemplo.xlsx")
        co = pd.read_csv(raiz / "coordinacion.csv")
        hoja_coordinacion(a.ciclo, co).save(salida / "Coordinacion_PLANTILLA_ejemplo.xlsx")
    if a.docentes:
        for _, d in pd.read_csv(a.docentes, dtype=str).iterrows():
            hoja_docente(d["id_profesor"], d["nombre"], a.ciclo).save(salida / f"Rubrica_{d['id_profesor']}.xlsx")
        hoja_coordinacion(a.ciclo).save(salida / "Coordinacion.xlsx")
    print(f"Plantillas en {salida}")


if __name__ == "__main__":
    main()
