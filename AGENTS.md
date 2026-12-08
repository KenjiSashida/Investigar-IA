# AGENTS.md — Contexto para agentes (Antigravity, Claude Code, etc.)

## Qué es este proyecto
Sistema de evaluación y mejora para la **especialidad de Ortodoncia (UNAM)**. Resuelve la falta de una rúbrica unificada entre profesores: cada alumno entrega un **reporte obligatorio y sintetizado** de los pacientes que lleva con cada profesor, y una **librería modular en Python** lo revisa en automático y propone la calificación con una **rúbrica única**.

El proyecto sigue la metodología de la maestría del profesor (aprendizaje basado en proyectos, framework modular de análisis de datos en Python). Lee primero: `avances/avance-1-diagnostico.md` y `docs/diseno-sistema.md`.

## Idioma y estilo
- Todo en **español**: documentos, docstrings, mensajes, nombres de columnas.
- Python ≥ 3.10, `snake_case`, funciones pequeñas con docstring, sin estado global.
- Semillas fijas (`random_state=42`).

## Flujo modular (orden de la maestría)
| Etapa | Módulo | Qué hace |
|---|---|---|
| 1. Carga | `carga.py` | Lee CSV/Excel exportados del Google Form y homologa columnas |
| 2. Limpieza | `limpieza.py` | Normaliza ids, fechas y duplicados; liga correo → alumno |
| 3. Validación | `validacion.py` | Revisión automática: cobertura, puntualidad, completitud, evidencia, notas del profesor |
| 4. Exploración | `exploracion.py` | Gráficas estándar |
| 5. Calificación | `calificacion.py` | Rúbrica unificada: niveles automáticos + captura del profesor |
| 6. Modelado | `modelado.py` | Perfiles de desempeño (k-means); después, modelo predictivo |
| 7. Reportes | `reportes.py` | Excel técnico + resumen ejecutivo por profesor |

Comandos:
```bash
pip install -r requirements.txt
python -m pytest -q
PYTHONPATH=src python -m evaluacion_ortodoncia --datos datos/ejemplo --periodo 2026-11 --salida salidas --graficas
```
(En PowerShell: `$env:PYTHONPATH="src"` antes del comando.)

## Mapa del repositorio
| Ruta | Contenido |
|---|---|
| `avances/` | Entregables con el formato de la maestría |
| `docs/diseno-sistema.md` | Diseño, arquitectura, plan por fases, decisiones |
| `datos/esquema.md` | Tablas y columnas |
| `datos/ejemplo/` | Datos **ficticios** para pruebas |
| `plantillas/reporte-pacientes.md` | Preguntas del Google Form |
| `rubrica/rubrica-clinica.md` / `.json` | Rúbrica unificada (el JSON es lo que lee el código) |
| `src/evaluacion_ortodoncia/` | Librería |
| `src/evaluacion_ortodoncia/nucleo_comun.py` | Núcleo Común (D1–D5, Nivel 1 y concentrado Nivel 2) |
| `src/evaluacion_ortodoncia/captura_docentes.py`, `concentrado.py`, `plantillas_captura.py` | Rúbricas de docentes en Drive compartido (ver `docs/captura-drive.md`) |
| `tests/` | Pruebas `pytest` |
| `.agent/rules/`, `.agent/workflows/` | Reglas y flujos para Antigravity |

## Reglas no negociables
1. **Privacidad**: nunca escribir nombres, CURP, teléfonos, fotos ni datos reales de pacientes o alumnos en el repo. Pacientes = código de expediente. Los datos reales viven fuera del repo.
2. No enviar correos, compartir archivos ni modificar hojas de Google sin que el profesor lo confirme.
3. Si cambias pesos o criterios, actualiza `rubrica-clinica.md` y `rubrica-clinica.json` y corre las pruebas.
4. Toda calificación automática debe producir una **alerta legible** que la justifique.
5. El profesor puede ajustar ±1 nivel en C4 y C6, con comentario obligatorio.

## Siguientes tareas sugeridas
- [x] Captura de rúbricas docentes en Drive y concentrado en una computadora (`docs/captura-drive.md`).
- [ ] Alerta de pacientes estancados (misma fase ≥ 3 periodos) usando el histórico de reportes.
- [ ] Integrar la rúbrica teórica (tareas y artículos) y el peso clínica/teoría.
- [ ] Notebook `notebooks/01_exploracion.ipynb` para el avance de exploración de la maestría.
- [ ] Modelo supervisado de riesgo de calificación baja cuando haya ≥ 3 periodos de datos.
