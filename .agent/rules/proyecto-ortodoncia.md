---
trigger: always_on
---
# Reglas del proyecto Ortodoncia UNAM

- Lee `AGENTS.md` y `docs/diseno-sistema.md` antes de proponer cambios.
- Responde y documenta en español.
- Sigue el orden modular de la maestría: carga → limpieza → validación → exploración → calificación → modelado → reportes. Cada módulo con una sola responsabilidad, funciones con docstring y parámetros explícitos.
- Privacidad ante todo: pacientes solo por código de expediente; ningún dato real de alumnos o pacientes en el repositorio, en prompts a modelos externos ni en logs. Los datos reales viven fuera del repo (carpeta UNAM del Escritorio).
- Después de cambiar lógica, corre `python -m pytest -q` y agrega una prueba con datos ficticios en `datos/ejemplo/`.
- La rúbrica se lee de `rubrica/rubrica-clinica.json`; mantén sincronizado `rubrica/rubrica-clinica.md`.
- Semillas aleatorias fijas (`random_state=42`) para que todo sea reproducible.
- No envíes correos, no compartas archivos ni modifiques hojas de Google sin confirmación explícita del profesor.
