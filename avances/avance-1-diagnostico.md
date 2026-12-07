# Diagnóstico del reto analítico y respuesta a la pregunta detonante

**Avance:** 1
**Caso:** Calificar sin encuadre: evaluación clínica de residentes de Ortodoncia
**Programa:** Maestría en Inteligencia Artificial
**Alumno:** Kenji Octavio Sashida Goujon
**Fecha:** diciembre de 2026

---

## Introducción

Este avance aplica la metodología de aprendizaje basado en proyectos a un problema real de mi práctica docente en la especialidad de Ortodoncia. Antes de proponer una solución técnica, respondo la pregunta detonante, analizo el caso (contexto, datos, necesidades, problema, consecuencias, usuarios y oportunidades) y delimito la problemática que atenderá el proyecto.

## 1. Selección del caso

Elegí la evaluación clínica de los residentes de Ortodoncia porque es una necesidad real, con datos que ya existen pero están dispersos, y porque abarca todas las etapas del flujo de análisis de datos: carga, limpieza, validación, exploración, modelado, evaluación y reportes.

## 2. Respuesta argumentada a la pregunta detonante

> **¿Cómo puede un framework modular de análisis de datos en Python transformar reportes clínicos dispersos en una calificación sistemática, justificada y comparable entre profesores?**

El problema no es la falta de información: tenemos la base de alumnos, los pacientes que cada alumno atiende, la evolución de cada tratamiento y las tareas teóricas. El problema es que **cada profesor la reúne y la califica a su manera**, por correo y sin rúbrica común. Un framework modular convierte ese trabajo artesanal en un proceso estandarizado:

- **Trazabilidad.** Cada calificación automática nace de una regla identificable (cobertura de pacientes, puntualidad, completitud, evidencia, atención a las notas del profesor) y produce una alerta legible que la justifica.
- **Reproducibilidad.** Con los mismos reportes y la misma rúbrica, cualquier profesor obtiene el mismo resultado.
- **Interpretación.** El mismo análisis produce una salida técnica (Excel con todas las métricas) y una ejecutiva (resumen por profesor con pendientes y alertas).
- **Utilidad.** El profesor solo califica lo que requiere juicio clínico; lo objetivo lo calcula el sistema.

## 3. Análisis del caso

### 3.1 Contexto
Especialidad de Ortodoncia, tres generaciones de residentes (R1, R2, R3) y varios profesores de clínica. Las entregas (reportes de pacientes, tareas, artículos) llegan por correo institucional.

### 3.2 Datos disponibles o requeridos

| Tipo de dato | Descripción | Uso en el análisis |
|---|---|---|
| Alumnos | Id, grupo, correo institucional | Ligar cada reporte a su autor |
| Profesores | Id, clínica | Agrupar y comparar criterios |
| Pacientes | Código de expediente, alumno, profesor, fase, aparatología | Base de lo que se espera reportar |
| Reportes | Avances, objetivos, notas del profesor, evidencia, por periodo | Variable principal de la revisión automática |
| Captura del profesor | Niveles de criterios clínicos con comentario | Parte cualitativa de la rúbrica |
| Tareas teóricas | Entregas de artículos y resúmenes | Componente teórico de la calificación |

**Problemas de calidad:** formatos distintos por correo, adjuntos sin estructura, nombres de pacientes en lugar de códigos, envíos duplicados o tardíos.

### 3.3 Necesidades
1. Unificar la captura: un reporte obligatorio y sintetizado por paciente y periodo.
2. Mantener actualizada la base alumno – paciente – profesor.
3. Una rúbrica única con descriptores iguales para todos los profesores.
4. Revisión automática de lo objetivo y justificación escrita de cada calificación.

### 3.4 Problema principal
No existe un encuadre común para calificar la clínica: sin rúbrica unificada ni base actualizada de pacientes por alumno y profesor, cada calificación depende del criterio individual y no se puede justificar ni comparar.

### 3.5 Consecuencias

| Tipo | Consecuencias |
|---|---|
| Académicas | Calificaciones difíciles de justificar ante el alumno o la coordinación |
| Operativas | Tiempo del profesor dedicado a buscar correos y reconstruir avances |
| Clínicas | Pacientes estancados que nadie detecta a tiempo |
| Institucionales | Falta de evidencia para procesos de evaluación y acreditación |

### 3.6 Usuarios involucrados

| Usuario | Papel | Qué necesita |
|---|---|---|
| Residentes | Reportan sus pacientes | Un formato claro y retroalimentación oportuna |
| Profesores de clínica | Supervisan y califican | Resumen por alumno y rúbrica común |
| Coordinación | Integra calificaciones | Resultados comparables y justificados |
| Pacientes | Reciben el tratamiento | Continuidad y seguimiento del caso |

### 3.7 Oportunidades con Python

| Etapa (módulo) | Oportunidad | Herramientas |
|---|---|---|
| Carga | Leer las respuestas del formulario (CSV/Excel/Sheets) | pandas |
| Limpieza | Homologar ids, fechas, duplicados | pandas |
| Validación | Reglas de revisión automática con alertas | pandas |
| Exploración | Cobertura, fases, mapa de criterios | Matplotlib, Seaborn |
| Calificación | Rúbrica ponderada auto + profesor | pandas |
| Modelado | Perfiles de desempeño; después, riesgo de calificación baja | scikit-learn |
| Reportes | Excel técnico y resumen ejecutivo por profesor | pandas, openpyxl |

## 4. Delimitación de la problemática

En la especialidad de Ortodoncia los profesores califican la clínica sin una rúbrica unificada y con información que llega dispersa por correo, por lo que las calificaciones no se pueden justificar ni comparar. El proyecto atenderá este problema mediante un reporte obligatorio y estandarizado de pacientes por alumno y profesor, y una librería modular en Python que lo valide, lo califique con una rúbrica única y genere reportes justificados para cada profesor.

## 5. Evidencia
El código y las pruebas de la versión 0.1 están en `src/evaluacion_ortodoncia/` y `tests/` de este repositorio, con datos ficticios en `datos/ejemplo/`.
