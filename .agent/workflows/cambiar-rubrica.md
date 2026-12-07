---
description: Cambiar pesos, criterios o descriptores de la rúbrica unificada
---
1. Edita `rubrica/rubrica-clinica.md` (descriptores y tabla).
2. Refleja el cambio en `rubrica/rubrica-clinica.json` (fuente que lee `config.py`); los pesos deben sumar 100.
3. Si cambia la lógica de un criterio automático, ajusta `src/evaluacion_ortodoncia/validacion.py`.
4. Ajusta o agrega pruebas en `tests/` y corre `python -m pytest -q`.
5. Anota el cambio y su motivo en la sección "Decisiones" de `docs/diseno-sistema.md`.
