---
description: Correr la revisión automática y la calificación de un periodo
---
1. Verifica el entorno: `pip install -r requirements.txt`.
2. Corre las pruebas: `python -m pytest -q`. Si algo falla, detente y repórtalo.
3. Pregunta al profesor la carpeta de datos del periodo (fuera del repo, p. ej. `C:\Users\<usuario>\Desktop\UNAM\reportes\2026-12`) y el periodo `AAAA-MM`.
4. Ejecuta: `python -m evaluacion_ortodoncia --datos <carpeta> --periodo <AAAA-MM> --salida <carpeta>\salidas --graficas` (con `PYTHONPATH=src` o tras `pip install -e .`).
5. Resume al profesor: pares alumno–profesor revisados, alertas principales y criterios pendientes de capturar. No copies datos reales al repositorio.
