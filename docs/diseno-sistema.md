# Sistema de evaluación y mejora — Especialidad de Ortodoncia

Documento de diseño, versión 0.1 (diciembre 2026).

## 1. Problema

- Cada profesor califica la clínica con su propio criterio: **no hay rúbrica unificada** y por eso falta encuadre para justificar la calificación.
- La información existe (base de alumnos, pacientes atendidos por alumno, evolución de cada tratamiento, tareas teóricas), pero llega **dispersa por correo institucional**.
- No hay una base **alumno – paciente – profesor** actualizada, y calificar exige reconstruirla a mano cada periodo.

## 2. Idea central

Cada alumno entrega un **reporte obligatorio y sintetizado** de los pacientes que lleva con cada profesor (avances y notas), en un formato fijo. El sistema:

1. Guarda los reportes en una base única alumno – paciente – profesor.
2. **Revisa en automático** lo objetivo (¿entregó?, ¿reportó a todos sus pacientes?, ¿campos completos?, ¿hay evidencia?, ¿atendió las notas del profesor?).
3. Presenta al profesor un **resumen por alumno** con la rúbrica unificada ya precargada, para que solo califique lo que requiere juicio clínico.
4. Calcula la calificación final con pesos fijos y deja el **registro que la justifica**.

## 3. Arquitectura (Python, mismo orden que el framework de la maestría)

El sistema se construye como una **librería modular en Python**, con el mismo flujo que el proyecto de la maestría (carga → limpieza → exploración → preprocesamiento/validación → modelado → evaluación → reportes). El Google Form se conserva solo como **captura**, porque alumnos y profesores ya tienen cuenta institucional.

```
Alumno ──► Google Form "Reporte de pacientes"  (1 respuesta = 1 paciente / periodo)
                │  (exportar respuestas a .csv/.xlsx; después, lectura directa con gspread)
                ▼
  datos/<periodo>/  alumnos · profesores · pacientes · reportes · captura_profesor
                │
                ▼
  src/evaluacion_ortodoncia/
  ├─ carga.py         lee CSV/Excel y homologa nombres de columnas
  ├─ limpieza.py      normaliza ids, fechas, duplicados; liga correo → alumno
  ├─ validacion.py    revisión automática: cobertura, puntualidad, completitud, evidencia, notas
  ├─ exploracion.py   gráficas estándar (cobertura, fases, mapa de criterios)
  ├─ calificacion.py  rúbrica unificada: niveles auto + captura del profesor → puntaje 0–100
  ├─ modelado.py      perfiles de desempeño (k-means); luego modelo predictivo de riesgo
  ├─ reportes.py      Excel técnico + resumen ejecutivo por profesor
  └─ __main__.py      python -m evaluacion_ortodoncia --datos … --periodo AAAA-MM
                │
                ▼
  salidas/  revision_AAAA-MM.xlsx · resumen_P01.md · cobertura.png · criterios.png
```

Por qué Python: sigue la metodología modular de la maestría (trazabilidad, reproducibilidad, interpretación); pandas, Matplotlib/Seaborn y scikit-learn cubren todo el flujo; se prueba con `pytest`; y Antigravity lo desarrolla y ejecuta localmente.

Alternativas evaluadas:

| Opción | Ventajas | Desventajas |
|---|---|---|
| **Python modular + Google Form como captura** (elegida) | Mismo método de la maestría; reproducible; sin servidores | Requiere exportar respuestas (o configurar gspread) |
| Google Sheets + Apps Script | Todo dentro de Google | Fuera del método de la maestría; menos análisis de datos |
| App web propia | Interfaz a la medida | Hospedaje, autenticación, mantenimiento |

## 4. Modelo de datos

Ver [`datos/esquema.md`](../datos/esquema.md). Claves:

- `id_alumno` (p. ej. `R2-07`), `id_profesor` (p. ej. `P03`), `id_paciente` = **código de expediente clínico**, nunca el nombre del paciente.
- `periodo` = `AAAA-MM` (reporte mensual) o el corte que defina la coordinación.

## 5. Reporte obligatorio del alumno

Ver [`plantillas/reporte-pacientes.md`](../plantillas/reporte-pacientes.md). Una respuesta por paciente y por periodo, con: fase del tratamiento, aparatología, avances del periodo, objetivos para el siguiente, notas recibidas del profesor y cómo se atendieron, incidencias, y liga a evidencia (fotos/registros en Drive institucional).

## 6. Rúbrica unificada

Ver [`rubrica/rubrica-clinica.md`](../rubrica/rubrica-clinica.md) y su versión legible por máquina [`rubrica/rubrica-clinica.json`](../rubrica/rubrica-clinica.json).

- 7 criterios, niveles 1–4, pesos que suman 100.
- Los criterios marcados **auto** los calcula el script; los marcados **profesor** los captura el profesor con descriptores iguales para todos.
- La rúbrica teórica (tareas y artículos) ya propuesta en el proyecto se integra como componente aparte de la calificación.

## 7. Revisión automática

Reglas (implementadas en `src/evaluacion_ortodoncia/validacion.py`):

1. **Entrega**: ¿reportó en el periodo y antes de la fecha límite?
2. **Cobertura**: pacientes reportados / pacientes asignados al alumno con ese profesor.
3. **Completitud**: campos obligatorios llenos y con longitud mínima.
4. **Evidencia**: liga a carpeta de evidencia presente.
5. **Continuidad**: el paciente no lleva más de N periodos sin avance de fase (alerta, no castigo automático).
6. **Seguimiento**: si el profesor dejó una nota el periodo anterior, el alumno debe responderla.

Cada regla produce una alerta legible ("Faltan 2 de 6 pacientes con P03") para que la calificación quede justificada.

## 8. Privacidad (obligatorio)

- Datos de pacientes son datos personales sensibles (LFPDPPP y normativa UNAM). En el formulario y la base se usa **solo el código de expediente**; nunca nombre, CURP, teléfono ni fotografías con rostro fuera de la carpeta institucional.
- Si se usa IA para resumir, se envía solo texto clínico sin identificadores.
- Nada de datos reales de alumnos o pacientes en este repositorio: solo datos ficticios en `datos/ejemplo/`.

## 9. Plan de implementación

| Fase | Entregable | Quién |
|---|---|---|
| 0 | Validar rúbrica con los profesores | Coordinación |
| 1 | Avance 1: diagnóstico del problema (`avances/avance-1-diagnostico.md`) | Profesor |
| 2 | Crear Google Form con la plantilla y catálogos (alumnos, profesores, pacientes) | Profesor + Antigravity |
| 3 | Librería Python: carga, limpieza, validación, calificación, reportes (versión 0.1 lista) | Antigravity |
| 4 | Piloto con un grupo (p. ej. R2) durante un mes con datos reales fuera del repo | Profesor |
| 5 | Lectura directa del Sheet (gspread) y modelo predictivo de riesgo | Antigravity |
| 6 | Extender a R1, R3 y demás profesores | Coordinación |

## 10. Decisiones pendientes

- Tecnología: **Python** (decidido el 7 dic 2026), Google Form solo para captura.
- Periodicidad del reporte (mensual sugerido) y fecha límite.
- Pesos definitivos de la rúbrica y peso de clínica vs teoría en la calificación final.
- Quién administra el Sheet maestro (cuenta institucional de la coordinación, no personal).
