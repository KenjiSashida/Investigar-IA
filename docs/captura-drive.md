# Captura de rúbricas docentes en Drive compartido

Objetivo: que cada docente llene su rúbrica en línea, que todo se guarde solo en una
carpeta común y que **una sola computadora** (la del coordinador) junte y califique.

## Cómo funciona

```
Carpeta de Drive «Captura de rúbricas docentes»
├── Rúbrica · P01 · <docente>      ← solo la edita P01 (y la coordinación)
├── Rúbrica · P02 · <docente>
├── …
└── Coordinación · Examen final e investigación   ← solo la coordinación
            │
            ▼  (una computadora)
python -m evaluacion_ortodoncia.concentrado  →  concentrado_AAAA-MM-DD.xlsx + resumen_rubrica_PXX.md
```

* **Una hoja por docente** (no una pestaña compartida): así cada quien solo ve y edita la suya,
  con los permisos normales de Drive, sin rangos protegidos.
* Cada hoja calcula en vivo la nota del docente (Nivel 1, Cᵢ) con el Núcleo Común.
  Python **vuelve a calcular** todo con `nucleo_comun.py`; no depende de las fórmulas.
* El concentrado (Nivel 2) = 0.60·promedio de catedráticos + 0.25·examen final + 0.15·investigación,
  con 1 decimal truncado y banderas de revisión colegiada.

## Generar las hojas

```bash
PYTHONPATH=src python -m evaluacion_ortodoncia.plantillas_captura --salida plantillas_drive \
    --docentes ruta/fuera_del_repo/profesores.csv        # columnas: id_profesor,nombre
```
Se suben a Drive (Nuevo → Subir archivo; se convierten a Google Sheets) y se comparte cada
una con su docente como editor.

## Calificar (en la computadora del coordinador)

Opción A · sin instalar nada más: descargar la carpeta de Drive (clic derecho → Descargar;
llega como .xlsx) y correr:
```bash
PYTHONPATH=src python -m evaluacion_ortodoncia.concentrado --captura ruta/carpeta_descargada \
    --coordinacion ruta/Coordinacion.xlsx --salida salidas
```

Opción B · directo de Drive: `pip install gspread`, crear un «ID de cliente OAuth de escritorio»
en Google Cloud con la cuenta institucional, guardar `credentials.json` **fuera del repo**
(gspread lo busca en `%APPDATA%\gspread\` en Windows) y correr:
```bash
PYTHONPATH=src python -m evaluacion_ortodoncia.concentrado --drive ID_DE_LA_CARPETA --salida salidas
```

## Privacidad
* Residentes solo por clave (R2-07), pacientes solo por código de expediente.
* Las hojas con datos reales viven en la cuenta institucional; nunca en el repo
  (`*.xlsx`, `salidas/` y `credentials*.json` están en `.gitignore`).
