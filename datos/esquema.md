# Esquema de datos

Cada hoja es una tabla. La primera fila son los encabezados exactamente como aparecen aquí (el código de Python las homologa con `carga.normalizar_columna`). Cada tabla puede ser un `.csv` o `.xlsx` con el mismo nombre en `datos/<carpeta>/`.

## Alumnos
| Columna | Tipo | Ejemplo | Notas |
|---|---|---|---|
| id_alumno | texto | R2-07 | Grupo + número de lista |
| nombre | texto | (ficticio) | |
| correo | correo | alumno@ejemplo.unam.mx | Con este correo se identifica al responder el Form |
| grupo | R1/R2/R3 | R2 | |
| activo | sí/no | sí | |

## Profesores
| Columna | Tipo | Ejemplo |
|---|---|---|
| id_profesor | texto | P03 |
| nombre | texto | (ficticio) |
| correo | correo | profesor@ejemplo.unam.mx |
| clinica | texto | Clínica de Ortodoncia lunes |

## Pacientes
| Columna | Tipo | Ejemplo | Notas |
|---|---|---|---|
| id_paciente | texto | EXP-2026-0142 | **Código de expediente**, nunca el nombre |
| id_alumno | texto | R2-07 | Alumno responsable |
| id_profesor | texto | P03 | Profesor que supervisa |
| fecha_ingreso | fecha | 2026-03-10 | |
| diagnostico_breve | texto | Clase II div 1, apiñamiento moderado | Sin datos identificables |
| aparatologia | lista | Brackets MBT 0.022 | |
| fase | lista | Alineación y nivelación | Ver catálogo de fases |
| estado | lista | activo / alta / baja / transferido | |

## Reportes (respuestas del Form)
| Columna | Tipo | Obligatorio |
|---|---|---|
| marca_temporal | fecha-hora | auto |
| correo | correo | auto (Form con inicio de sesión institucional) |
| periodo | AAAA-MM | sí |
| id_profesor | lista | sí |
| id_paciente | texto | sí |
| fase_actual | lista | sí |
| citas_periodo | número | sí |
| avances | texto (≥ 80 caracteres) | sí |
| objetivos_siguiente | texto (≥ 40) | sí |
| nota_profesor_previa | texto | no |
| atencion_nota | texto | sí si hubo nota previa |
| incidencias | texto | no |
| liga_evidencia | URL Drive institucional | sí |
| autoevaluacion | 1–4 | sí |

## Revisión (salida de `validacion.revisar_periodo`; no editar a mano)
id_alumno, id_profesor, periodo, pacientes_asignados, pacientes_reportados, cobertura_pct, entregas_tarde, campos_incompletos, sin_evidencia, notas_sin_atender, C1, C2, C4_auto, C6_auto, alertas, perfil

## captura_profesor (la llena cada profesor)
id_alumno, id_profesor, periodo, C3, C4_ajuste (−1/0/+1), C5, C6_ajuste (−1/0/+1), C7, comentario_profesor

## Calificación (salida de `calificacion.calificar`)
id_alumno, id_profesor, periodo, C1…C7 (nivel 1–4), puntaje_clinico (0–100), completa, pendiente_profesor, avisos

## Catálogo de fases
1. Diagnóstico y registros
2. Plan de tratamiento
3. Ortopedia / fase interceptiva
4. Alineación y nivelación
5. Corrección de relación molar / cierre de espacios
6. Detallado y terminado
7. Retención
8. Alta
