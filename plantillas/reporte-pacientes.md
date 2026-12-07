# Plantilla: Reporte obligatorio de pacientes (Google Form)

**Una respuesta por paciente y por periodo.** El Form debe pedir inicio de sesión con cuenta institucional y recopilar el correo automáticamente.

Instrucción para el alumno (texto del encabezado del Form):

> Llena un reporte por cada paciente que atiendes con cada profesor, antes del día 5 de cada mes. Escribe de forma sintética y clínica. No escribas el nombre del paciente: usa solo el código de expediente. Sube fotografías y registros a la carpeta institucional del paciente y pega la liga.

| # | Pregunta | Tipo en Forms | Validación |
|---|---|---|---|
| 1 | Periodo que reportas | Lista (AAAA-MM) | Obligatoria |
| 2 | Profesor que supervisa | Lista (catálogo Profesores) | Obligatoria |
| 3 | Código de expediente del paciente | Respuesta corta | Regex `^EXP-\d{4}-\d{4}$` (ajustar al formato real) |
| 4 | Fase actual del tratamiento | Lista (catálogo de fases) | Obligatoria |
| 5 | Número de citas en el periodo | Número | 0–20 |
| 6 | Avances del periodo (qué se hizo y resultado) | Párrafo | Mín. 80 caracteres |
| 7 | Objetivos para el siguiente periodo | Párrafo | Mín. 40 caracteres |
| 8 | Nota o indicación que te dio el profesor el periodo anterior | Párrafo | Opcional |
| 9 | ¿Cómo atendiste esa nota? | Párrafo | Obligatoria si respondiste 8 |
| 10 | Incidencias (urgencias, inasistencias, aparatología rota) | Párrafo | Opcional |
| 11 | Liga a la carpeta de evidencia (fotos/registros) | Respuesta corta | URL de `drive.google.com` |
| 12 | Autoevaluación del manejo de este paciente | Escala 1–4 | Obligatoria |

Ejemplo de respuesta sintética (ficticio):

- **Avances:** Se colocó arco 0.016 NiTi superior e inferior; se resolvió rotación de 12 y 22; higiene regular, se reforzó técnica.
- **Objetivos:** Pasar a 0.016×0.022 NiTi; valorar recolocación de bracket en 13.
- **Nota previa del profesor:** Revisar posición de bracket del 13.
- **Atención:** Se tomó radiografía panorámica, se confirmó angulación incorrecta y se recolocará en la próxima cita.
