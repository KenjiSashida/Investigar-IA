# Investigar-IA

## Sistema de evaluación y mejora — Especialidad de Ortodoncia (UNAM)

Reporte obligatorio de pacientes por alumno y profesor, base única alumno–paciente–profesor, rúbrica clínica unificada y revisión automática en Python para calificar de forma sistemática y justificada.

- Avance 1 (diagnóstico): [`avances/avance-1-diagnostico.md`](avances/avance-1-diagnostico.md)
- Diseño: [`docs/diseno-sistema.md`](docs/diseno-sistema.md)
- Rúbrica: [`rubrica/rubrica-clinica.md`](rubrica/rubrica-clinica.md)
- Formulario del alumno: [`plantillas/reporte-pacientes.md`](plantillas/reporte-pacientes.md)
- Esquema de datos: [`datos/esquema.md`](datos/esquema.md)
- Contexto para agentes (Antigravity): [`AGENTS.md`](AGENTS.md) y `.agent/`

### Probar con datos ficticios
```bash
pip install -r requirements.txt
python -m pytest -q
PYTHONPATH=src python -m evaluacion_ortodoncia --datos datos/ejemplo --periodo 2026-11 --salida salidas --graficas
```
Genera `salidas/revision_2026-11.xlsx`, un resumen por profesor y gráficas.

### Trabajar con Antigravity
1. En Antigravity: *Clone Repository* → `https://github.com/KenjiSashida/Investigar-IA` (rama de este PR o `main` cuando se fusione).
2. El agente lee `AGENTS.md` y las reglas de `.agent/rules/`. Si tu versión de Antigravity usa la carpeta `.agents/` (con "s"), renombra `.agent` a `.agents`.
3. Pídele, por ejemplo: *"Sigue el workflow correr-revision con mis datos de diciembre"* o una de las tareas sugeridas de `AGENTS.md`.

Los datos reales de alumnos y pacientes **nunca** se suben a este repositorio.

Otros trabajos de maestría están en ramas aparte.
