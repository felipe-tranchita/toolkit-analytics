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
| `skills/sql-python` | Extracción en transacción de solo lectura con tiempo límite | PostgreSQL, [configuración de cliente](https://www.postgresql.org/docs/17/runtime-config-client.html) y [archivo de servicio](https://www.postgresql.org/docs/current/libpq-pgservice.html) | Estándar |
| `skills/sql-python` | Simulacro de costo y tope de bytes; `LIMIT` no reduce lo leído | Google Cloud, [control de costos en BigQuery](https://docs.cloud.google.com/bigquery/docs/best-practices-costs) | Estándar |
| `skills/requirements` | Automatizar procesos definidos, estables, con reglas y pocas desviaciones | Wewerka y Reichert, [revisión de la literatura de RPA](https://arxiv.org/pdf/2012.11951), resumen; el orden de alternativas es propio | Estudio |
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
| `skills/statistics` | Muestra previa y revisión del reparto en experimentos | Fabijan et al., [KDD 2019](https://www.microsoft.com/en-us/research/articles/diagnosing-sample-ratio-mismatch-in-a-b-testing/); el umbral de 0,001 es elección del toolkit | Estudio |
| `skills/statistics` | Un solo cambio por unidad en antes y después: ignorar la correlación entre periodos exagera la certeza | Bertrand, Duflo y Mullainathan, [NBER 8841](https://nber.org/papers/w8841), resumen | Estudio |
| `skills/statistics` | Diez casos por variable, solo como aviso: la regla tiene poco respaldo | van Smeden et al., [2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC5122171) | Estudio |
| `skills/statistics` | Estabilidad de segmentos por remuestreo | Hennig, [clusterboot](https://search.r-project.org/CRAN/refmans/fpc/html/clusterboot.html); se usa Rand ajustado y umbral de 0,8 propios | Práctica profesional |
| `skills/statistics` | Comparar con la referencia ingenua y validar por tramos en el tiempo | *Forecasting: Principles and Practice*, [5.8](https://otexts.com/fpp3/accuracy.html) y [5.10](https://otexts.com/fpp3/tscv.html) | Estándar |
| `skills/statistics` | Márgenes exigidos para `apto` | Medidos con datos simulados sin patrón | Convención propia |
| `skills/cs-ops` | Erlang C supone que nadie abandona y tiende a pedir agentes de más | Robbins, [comparación de Erlang A y C](https://myweb.ecu.edu/ROBBINST/PDFs/Comparing%20Erlang%20A%20and%20Erlang%20C%20-%20WP.pdf) | Estudio |
| `skills/cs-ops` | Definiciones de servicio y reductores | Uso extendido del sector, sin fuente formal localizada | Práctica profesional |
| `skills/finance` | Precio, volumen y mezcla; variación con la misma regla contable | Uso extendido en finanzas, sin fuente formal consultada | Práctica profesional |
| `skills/marketing` | Trampas de CAC, LTV y cohortes | Uso extendido en Growth, sin fuente formal consultada | Práctica profesional |
| Fichas de métricas | Cinco categorías de Growth | [Kissmetrics, *Growth metrics*](https://kissmetrics.io/blog/growth-metrics-key-metrics-you-need-to-know), guía de un proveedor | Práctica profesional |
| Fichas de métricas | Fórmulas | Definiciones de uso extendido; cada una trae un ejemplo que las pruebas recalculan | Práctica profesional |
| Fichas de métricas | Referencias de valor (LTV:CAC, payback, NRR, crecimiento) | Citadas por Kissmetrics sin fuente primaria: orientativas | Convención propia |
| Fichas de métricas | Burn multiple | David Sacks, *The Burn Multiple*, 2020; no consultado en esta revisión | Práctica profesional |
| Fichas de métricas | NPS y regla del 40 | Reichheld, *The One Number You Need to Grow*, 2003; Brad Feld, 2015; no consultados en esta revisión | Práctica profesional |

Enlaces y alcance de lectura de cada fuente: sección 10 de la [SPEC](SPEC.md).
