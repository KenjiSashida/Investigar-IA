# Rúbrica clínica unificada (propuesta v0.1)

Una sola rúbrica para todos los profesores. Se califica **por alumno, por profesor y por periodo**. Cada criterio tiene 4 niveles; el puntaje del criterio = peso × nivel / 4.

Fuente de verdad para el código: [`rubrica-clinica.json`](rubrica-clinica.json). Si cambias pesos o descriptores aquí, cámbialos también allá.

| # | Criterio | Peso | Quién califica |
|---|---|---|---|
| C1 | Entrega puntual del reporte | 10 | auto |
| C2 | Cobertura y completitud del registro de pacientes | 15 | auto |
| C3 | Diagnóstico y plan de tratamiento fundamentados | 20 | profesor |
| C4 | Evolución documentada con evidencia | 15 | auto + profesor |
| C5 | Toma de decisiones clínicas y biomecánica | 20 | profesor |
| C6 | Seguimiento de las indicaciones del profesor | 10 | auto + profesor |
| C7 | Profesionalismo, bioseguridad y trato al paciente | 10 | profesor |
| | **Total** | **100** | |

## Descriptores

### C1. Entrega puntual (auto)
- **4** Todos los reportes del periodo antes de la fecha límite.
- **3** Entregados con ≤ 2 días de retraso.
- **2** Entregados con > 2 días de retraso.
- **1** No entregó.

### C2. Cobertura y completitud (auto)
- **4** Reportó el 100 % de sus pacientes activos con ese profesor y todos los campos obligatorios completos.
- **3** ≥ 80 % de cobertura o algún campo incompleto.
- **2** 50–79 % de cobertura.
- **1** < 50 %.

### C3. Diagnóstico y plan de tratamiento (profesor)
- **4** Diagnóstico completo y coherente con registros; plan con objetivos, secuencia y alternativas justificadas.
- **3** Diagnóstico correcto; plan adecuado con justificación parcial.
- **2** Diagnóstico incompleto o plan sin justificar.
- **1** Diagnóstico erróneo o ausente.

### C4. Evolución documentada con evidencia (auto: hay liga y texto suficiente; profesor: calidad)
- **4** Avances claros por cita, registros/fotos actualizados y de calidad.
- **3** Avances descritos con evidencia incompleta.
- **2** Avances vagos o sin evidencia.
- **1** Sin registro de evolución.

### C5. Toma de decisiones clínicas y biomecánica (profesor)
- **4** Elige mecánica y secuencia de arcos adecuadas, anticipa problemas y los resuelve con fundamento.
- **3** Decisiones correctas con supervisión ocasional.
- **2** Requiere corrección frecuente del profesor.
- **1** Decisiones que comprometen el tratamiento.

### C6. Seguimiento de indicaciones (auto: respondió la nota previa; profesor: la atendió bien)
- **4** Atiende todas las indicaciones y documenta cómo.
- **3** Atiende la mayoría.
- **2** Atiende algunas, sin documentar.
- **1** Ignora las indicaciones.

### C7. Profesionalismo y bioseguridad (profesor)
- **4** Puntual, protocolos de bioseguridad impecables, comunicación respetuosa y consentimiento informado al día.
- **3** Fallas menores aisladas.
- **2** Fallas repetidas.
- **1** Falta grave.

## Regla de combinación auto + profesor
Para C4 y C6 el script propone un nivel; el profesor puede bajarlo o subirlo **un nivel** con un comentario obligatorio. Así toda calificación queda justificada.

## Relación con la parte teórica
Las tareas y artículos se califican con la rúbrica teórica ya propuesta (pertinencia, evidencia, lectura crítica, aplicación clínica, uso crítico de IA, comunicación, entrega). El peso clínica / teoría en la calificación final lo define la coordinación.
