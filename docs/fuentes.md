# Fuentes de los lineamientos

Qué regla sale de qué fuente y qué tan sólida es. Las reglas se escriben con palabras propias; los libros y PDF van en
`referencias/`, fuera de git.

**Niveles:** *estudio* (medición publicada), *estándar* (norma o documentación oficial), *práctica profesional* (consenso
de guías o libros), *convención propia* (decisión del toolkit, se ajusta con el uso).

| Pieza | Lineamiento | Fuente | Nivel |
|---|---|---|---|
| `rules/01-human-in-the-loop` | La persona aprueba en cuatro compuertas | Diseño del toolkit | Convención propia |
| `rules/02-definitions-first` | Métrica definida antes de calcular | HubSpot, *Introduction to Data Analytics*, p. 42 y 43 | Práctica profesional |
| `rules/03-read-only` | Solo lectura y crudos intactos | Diseño del toolkit | Convención propia |
| `rules/04-data-privacy` | Recoger solo lo necesario y limitar acceso | HubSpot, p. 45 | Práctica profesional |
| `rules/05-traceability` | Documentar decisión, datos y responsables | HubSpot, p. 42 | Práctica profesional |
| `rules/06-no-invention` | Correlación no es causa | HubSpot, p. 29 | Práctica profesional |
| `skills/start` | Ruta según la entrega | Diseño del toolkit | Convención propia |
| `skills/intake` | Aclarar audiencia, contexto, decisiones e información necesaria antes de diseñar | Dashboard Design Patterns, etapa 0; HubSpot, p. 42 | Práctica profesional |
| `skills/setup` | Instalación y carpeta de trabajo | Documentación de Claude Code | Estándar |
| `skills/data-quality` | Medir y declarar faltantes antes de excluir | Diseño del toolkit; se aparta de HubSpot, p. 5 y 12 | Convención propia |
| `skills/problem-solving` | Pirámide de Minto y MECE | [Barbara Minto](https://barbaraminto.com/) | Práctica profesional |
| `skills/problem-solving` | 5 porqués y Pareto como herramientas de calidad | ASQ, [análisis de Pareto](https://asq.org/quality-resources/pareto) y [solución de problemas](https://asq.org/quality-resources/problem-solving) | Práctica profesional |
| `skills/problem-solving` | Urgente e importante | Matriz de Covey, *The 7 Habits*, 1989; el nombre viene de una cita de Eisenhower de 1954 con versiones distintas | Práctica profesional |
| `skills/problem-solving` | Impacto y esfuerzo, con escala previa | Sin fuente primaria localizada | Convención propia |
| `skills/requirements` | Criterio «dado, cuando, entonces» y prioridad en cuatro niveles | Uso extendido en desarrollo ágil, sin fuente primaria consultada | Práctica profesional |
| `skills/sql-python` | Columnas necesarias, no `SELECT *` | IBM i 7.1, *Performance and Query Optimization*, p. 52 y 240 | Estándar |
| `skills/metrics` | Ficha con definición, submétricas y fórmula | KPI Institute, *The KPI Dictionary*, vol. 1, p. 8 y 9 | Práctica profesional |
| `skills/statistics` | Tamaño del efecto e intervalo, no solo el valor p | OpenIntro Statistics; corrección de Holm para varias pruebas | Estándar |
| `skills/dashboard` | Mostrar fuente y tratamiento de los datos | Dashboard Design Patterns, lineamientos | Práctica profesional |
| `skills/data-modeling` | Grano primero, hechos y dimensiones, historia por versión | [Kimball Group](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/) | Práctica profesional |
| `skills/data-modeling` | Carga repetible sin duplicar | Diseño del toolkit | Convención propia |
| `skills/bi-delivery` | Ficha de métrica recurrente: sentido, umbral, contrapeso | KPI Institute, *The KPI Dictionary*, muestra pública; HubSpot, auditoría de KPI | Práctica profesional |
| `skills/bi-delivery` | Aceptación con tres cifras; escala de herramientas internas | Diseño del toolkit | Convención propia |
| `skills/visual-design` | Contraste 4,5:1 y 3:1; nada depende solo del color | [WCAG 2.2](https://www.w3.org/TR/WCAG22/) | Estándar |
| `skills/visual-design` | Gráfica según lo que se quiere mostrar | [FT Visual Vocabulary](https://github.com/Financial-Times/chart-doctor/blob/main/visual-vocabulary/README.md) | Práctica profesional |
| `skills/visual-design` | Patrón F como alerta | [Nielsen Norman Group](https://www.nngroup.com/articles/f-shaped-pattern-reading-web-content/) | Estudio |
| `skills/visual-design` | Patrón Z; límites de 12 elementos, 12 px y 100 KB | Sin estudio localizado | Convención propia |
| `skills/visual-design` | SVG accesible con título y descripción | [Guía de visualización de la UE](https://data.europa.eu/apps/data-visualisation-guide/accessible-svg-and-aria) | Práctica profesional |
| `skills/storytelling` | Contexto, idea central, foco y cierre con acción | *Storytelling with Data* (Knaflic, 2015), solo resúmenes públicos; pirámide de Minto | Práctica profesional |
| `skills/storytelling` | Límites de palabras y argumentos | Diseño del toolkit | Convención propia |
| `skills/marketing` | Trampas de CAC, LTV y cohortes | Por asignar en la fase B | Práctica profesional |

Enlaces y alcance de lectura de cada fuente: sección 10 de la [SPEC](SPEC.md).
