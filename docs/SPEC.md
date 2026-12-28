# SPEC 1.2: toolkit-analytics

Versión 1.2, 2026-12-28. **Estado: aprobada; fases A a F desarrolladas, falta el ensayo con el plugin instalado.** Lo que
cambió respecto a este texto está en las decisiones D23 a D34. La v0.2 queda en el historial de git
(primer commit). El avance está en [`PLAN.md`](PLAN.md) y las decisiones en [`decisiones.md`](decisiones.md).

## 1. Qué cambia

El toolkit pasa de cubrir a un Data Analyst con un caso de embudo a cubrir cuatro roles con un mismo sistema:
**Data Analyst, Data Engineer, Business Analyst y Business Intelligence**.

| Tema | v0.2 | v1.2 |
|---|---|---|
| Roles | Data Analyst | Cuatro roles, cada uno con su ruta y un caso resuelto |
| Inicio | Conversación libre y aprobación del brief | Entrevista previa con campos obligatorios |
| Pensamiento estructurado | No existe | Minto, MECE, árboles, Pareto, 5 porqués, priorización |
| Métodos de análisis | Descriptiva, proporciones, medias | Biblioteca que va de la pregunta al método, con supuestos |
| SQL y Python | Reglas de seguridad y lógica | Además, guías de estilo, rendimiento y pruebas |
| Visual | Un tablero con estilo fijo | Sistema visual con marca, tipos de gráfica y diagramas SVG |
| Entregables | Tablero de embudo | Tablero genérico, one pager, presentación, diagramas, documentos por rol |
| Fuentes | Sin citar | Cada lineamiento cita su fuente o se declara convención propia |

Se conservan los principios de la v0.2: la persona aprueba, definición antes que cálculo, solo lectura, datos sintéticos,
trazabilidad, no inventar y portabilidad. Se agregan dos:

8. **Pregunta antes que método.** La técnica se elige por la decisión que habilita, no por costumbre.
9. **Lineamiento con origen.** Toda regla dice de dónde sale y qué tan sólida es su evidencia.

## 2. Roles

| Rol | Pregunta que resuelve | Entregables | Skills principales |
|---|---|---|---|
| Data Analyst | ¿Qué pasó, por qué y qué hacemos? | Análisis, tablero, one pager | `statistics`, `metrics`, `storytelling`, dominio |
| Data Engineer | ¿Los datos son confiables y están bien modelados? | Perfil, modelo de datos, pruebas, documento de pipeline | `data-quality`, `data-modeling`, `sql-python` |
| Business Analyst | ¿Cuál es el problema y qué necesita el negocio? | Requisitos, mapa de proceso, árbol de problema, caso de negocio | `problem-solving`, `requirements` |
| Business Intelligence | ¿Cómo se mide y consulta de forma recurrente? | Modelo semántico, diccionario de KPI, tablero, especificación | `metrics`, `bi-delivery`, `dashboard` |

El rol no es un modo que se active. `start` lo deduce del pedido y lo confirma en la entrevista. Un caso puede cruzar varios
roles, por ejemplo: requisitos → modelo → métricas → tablero.

## 3. Arquitectura

```
Pedido
  │
  ▼
start ── intake ──► caso.json (rol, ruta, compuertas)
  │
  ├─ Pensar      problem-solving · requirements
  ├─ Preparar    data-quality · data-modeling · sql-python
  ├─ Analizar    metrics · statistics · marketing · cs-ops · finance
  └─ Comunicar   storytelling · visual-design · dashboard · bi-delivery
         │
         ▼
Biblioteca de fichas (references/)  ·  Reglas y hooks  ·  tk.py (cálculo y render deterministas)
```

### 3.1 Skills

La v0.2 tenía 8; esta versión agrega 7 y 2 de dominio ya previstos: 17 en total.

| Skill nuevo | Contenido |
|---|---|
| `intake` | Entrevista previa y brief completo |
| `problem-solving` | Técnicas de estructura, causa y priorización (sección 5) |
| `requirements` | Requisitos, criterios de aceptación, procesos, interesados, caso de negocio |
| `data-modeling` | Grano, hechos y dimensiones, historia, pruebas de datos, diseño de pipeline |
| `bi-delivery` | Modelo semántico y especificación para Power BI, Tableau o Looker |
| `storytelling` | Narrativa, one pager y presentación (sección 8) |
| `visual-design` | Marca, gráficas, composición y diagramas SVG (sección 9) |
| `cs-ops`, `finance` | Dominios de las fases 2 y 3 de la v0.2 |

**Por qué no un skill por técnica.** Claude Code reserva para el listado de skills cerca del 1 % del contexto y recorta
descripciones si no caben ([documentación](https://code.claude.com/docs/en/skills)). Minto, MECE o Pareto serían skills que
compiten por activarse. Van como fichas que `problem-solving` abre solo cuando hacen falta.

### 3.2 Agents

| Agent | Cambio | Escribe |
|---|---|---|
| `business-analyst` | Nuevo: estructura el problema y los requisitos | Brief, árbol, requisitos |
| `data-engineer` | Agrega modelado y pruebas de datos | Limpieza, consultas, modelo |
| `analyst` | Agrega la elección de método | Hallazgos |
| `bi-developer` | Nuevo: modelo semántico y tableros | Modelo semántico, especificación |
| `storyteller` | Agrega narrativa, one pager y diagramas | Entregables |
| `reviewer` | Revisa además lógica, narrativa y diseño | Solo el reporte de revisión |

Cada agent declara `model`: uno económico para tareas mecánicas y el de la sesión para razonar y revisar. `start` sigue
orquestando en la conversación principal, porque las compuertas necesitan hablar con la persona.

### 3.3 Carpetas

```
plugins/analytics-toolkit/
├── skills/<skill>/SKILL.md            # corto: cuándo y cómo
├── skills/<skill>/references/*.md     # fichas que se leen bajo demanda
├── agents/  rules/  hooks/  scripts/
├── templates/                         # brief, one pager, presentación, requisitos, marca
└── examples/                          # un caso sintético por rol
docs/fuentes.md                        # qué regla sale de qué fuente

Carpeta de trabajo del usuario
├── casos/<caso>/                      # trabajo: datos, consultas, resultados, decisiones
├── entregas/<proyecto>/<fecha>_<nombre>/   # paquete final aprobado
├── referencias/                       # libros y PDF propios
└── marca.json
```

`setup` propone agregar `casos/`, `entregas/` y `referencias/` al `.gitignore` del usuario, con su permiso.

## 4. Orquestación

### 4.1 Entrevista previa

`intake` pregunta solo lo que falte, en máximo dos rondas de cinco preguntas.

| Campo obligatorio | Ejemplo |
|---|---|
| Decisión que se tomará y quién la toma | Mover presupuesto; dirección de Growth |
| Pregunta de negocio | ¿Por qué subió el gasto sin más clientes? |
| Audiencia y formato de entrega | Comité, one pager |
| Periodo, población y exclusiones | Enero a septiembre, sin cuentas de prueba |
| Fuentes, permisos y sensibilidad | CSV exportado, sin datos personales |
| Criterio de éxito y fecha | Recomendación priorizada, viernes |

`tk intake` valida el archivo y **G1 no se puede aprobar con un campo vacío**. «No lo sé» es válido y queda como supuesto
visible. Para una consulta puntual hay un **modo rápido**: sin caso ni subagentes, con supuestos escritos y sin publicar.

### 4.2 Rutas por rol

| Paso | Data Analyst | Data Engineer | Business Analyst | BI |
|---|---|---|---|---|
| Encuadre | Brief y métricas | Brief y reglas de calidad | Brief e interesados | Brief y usuarios del tablero |
| **G1** | Pregunta y definiciones | Alcance y grano esperado | Problema y alcance | KPI y decisiones que soporta |
| Plan | Limpieza y consultas | Perfil y modelo propuesto | Árbol y plan de evidencia | Modelo semántico y boceto |
| **G2** | Fuentes y consultas | Fuentes y modelo | Hipótesis y fuentes | Fuentes, modelo y boceto |
| Ejecución | Análisis | SQL, pruebas y conciliación | Análisis de causa y opciones | Tablero y especificación |
| **G3** | Hallazgos | Resultado de las pruebas | Recomendación | Cifras conciliadas y diseño |
| Entrega | Tablero u one pager | Documento de modelo | Requisitos o caso de negocio | Tablero |
| **G4** | Envío o publicación externa, en todas las rutas | | | |

Los archivos de cada compuerta dependen de la ruta escrita en `caso.json` (`scripts/tkit/routes.py`), y G4 cubre cualquier formato de `entregables/`. Un caso con varios roles encadena rutas y reutiliza lo ya aprobado.

## 5. Pensamiento estructurado y consultoría

Cada técnica es una ficha de una página: cuándo usarla, pasos, plantilla, error común y ejemplo.

| Técnica | Úsala para | Regla del toolkit |
|---|---|---|
| Pirámide de Minto | Comunicar una recomendación | Respuesta primero; cada nivel responde la pregunta que abre el anterior |
| Situación, complicación, pregunta, respuesta | Abrir un informe o presentación | Máximo cuatro frases |
| MECE | Dividir un problema o segmentar | Sin solapes ni huecos; si queda «otros», se dice cuánto pesa |
| Árbol de problema | Descomponer una pregunta | Cada hoja es una hipótesis comprobable con un dato |
| Árbol de decisión | Comparar opciones con incertidumbre | Probabilidades y valores con fuente o marcados como supuesto |
| 5 porqués | Buscar causa en un proceso | Cada «porqué» lleva evidencia; si hay varias causas, se abre un árbol |
| Pareto | Encontrar dónde se concentra el efecto | Se calcula la concentración real; no se da por hecho el 80/20 |
| Matriz de Eisenhower | Ordenar tareas por urgencia e importancia | Solo tareas; para iniciativas se usa impacto y esfuerzo |
| Impacto y esfuerzo | Priorizar iniciativas | Escala definida antes de puntuar |
| Caso de negocio | Justificar una inversión | Costo, beneficio, escenario pesimista y qué haría cambiar la decisión |
| Planeación estratégica | Pasar de diagnóstico a plan | Objetivo, indicador, iniciativa, responsable y fecha; cada iniciativa apunta a un objetivo |

**Secuencia base:** definir el problema → dividirlo (MECE) → priorizar ramas (Pareto o impacto) → probar hipótesis → sintetizar
(Minto) → recomendar con siguiente paso, responsable y riesgo.

## 6. Métodos de análisis

`statistics` elige por la pregunta. Toda salida incluye tamaño del efecto, incertidumbre, supuestos y límites.

| Pregunta | Tipo | Métodos | Fase |
|---|---|---|---|
| ¿Qué hay en los datos? | Exploratorio | Distribuciones, atípicos, faltantes, correlación | B |
| ¿Qué pasó? | Descriptivo | Tendencia, comparación, cohortes, embudo, concentración | B |
| ¿Por qué pasó? | Diagnóstico | Descomposición de variación, efecto mezcla, segmentos, prueba de hipótesis | B |
| ¿Funcionó el cambio? | Causal | A/B con tamaño de muestra; antes y después con grupo de control | E |
| ¿Qué factores se asocian? | Explicativo | Regresión lineal y logística con diagnóstico | E |
| ¿Qué grupos existen? | Segmentación | RFM y k-means, con prueba de estabilidad | E |
| ¿Qué pasará? | Predictivo | Línea base ingenua, suavizado exponencial, validación temporal | E |
| ¿Qué conviene hacer? | Prescriptivo | Escenarios, sensibilidad, árbol de decisión | E |

Reglas: un pronóstico debe superar a la línea base ingenua o no se entrega; los faltantes se miden y explican antes de
excluirlos; con muchas comparaciones se advierte el riesgo de falsos positivos; sin diseño causal no se afirma causa.

**Ficha de métrica.** A los campos actuales (nombre, definición, fórmula, grano, unidad, dueño) se suman: submétricas,
sentido deseado, si anticipa o confirma, umbral, frecuencia, fuente y métrica de contrapeso.

## 7. SQL, Python y modelado

### 7.1 SQL

| Tema | Lineamiento | Control |
|---|---|---|
| Legibilidad | CTE con nombre de negocio, una idea por CTE, `snake_case`, alias descriptivos | Guía |
| Columnas | Lista explícita, sin `SELECT *` en consultas finales | Automático |
| Grano | Comentario inicial con pregunta y grano; conteo antes y después de cada join | Automático y revisión |
| Filtros | Mismo tipo de dato en ambos lados; sin cálculos sobre la columna filtrada | Revisión |
| Texto | Evitar `LIKE` que empiece por comodín en tablas grandes | Automático, aviso |
| Fechas | Rango semiabierto (`>= inicio` y `< fin`) y zona horaria declarada | Revisión |
| Nulos y división | Tratamiento explícito y denominador protegido | Revisión |
| Costo | Muestra y filtro de partición antes de la consulta completa | Revisión en G2 |
| Dialecto | Declarado en el caso: SQLite, PostgreSQL, BigQuery, Databricks SQL | Automático |

Los índices solo se recomiendan: crearlos es una escritura y queda fuera del toolkit.

### 7.2 Python

Funciones pequeñas con entrada y salida claras, tipos en funciones públicas, `argparse`, rutas por parámetro, errores con
mensaje útil, semilla fija, sin credenciales en el código y una prueba por script. Biblioteca estándar por defecto; una
dependencia se aprueba y se declara.

### 7.3 Modelado y calidad (Data Engineer)

- Se declara primero el grano; después hechos, dimensiones y llaves.
- Se decide cómo guardar la historia de cada dimensión.
- Pruebas mínimas: llave única, no nulos, integridad referencial, valores permitidos, frescura y conciliación con la fuente.
- Un pipeline se diseña repetible sin duplicar datos y con reproceso por fecha.
- El toolkit entrega diseño y código revisado. No despliega ni ejecuta en producción.

### 7.4 Modelo semántico (BI)

`modelo.json` describe entidades, relaciones, métricas, jerarquías, permisos y actualización, sin depender de una herramienta.
De ahí sale una especificación para Power BI, Tableau o Looker. No genera archivos propietarios en esta versión.

## 8. Storytelling

1. **Contexto:** quién lee, qué decide y cuánto tiempo tiene.
2. **Idea central:** una frase con hallazgo, consecuencia y acción.
3. **Estructura:** Minto para ejecutivos; planteamiento, tensión y resolución para una exposición.
4. **Evidencia:** tres a cinco argumentos, cada uno con un visual y su cifra trazable.
5. **Cierre:** decisión pedida, responsable, fecha y riesgo de no actuar.

| Formato | Regla de contenido | Fase |
|---|---|---|
| One pager | Una idea, tres evidencias, una decisión; cabe en una página impresa | C |
| Tablero | Lo importante arriba; de resumen a detalle; fuente y fecha visibles | C |
| Presentación | Un mensaje por lámina; los títulos leídos en orden cuentan la historia | C |
| Resumen ejecutivo o mensaje | Respuesta en la primera frase | C |

Los límites de número (tres evidencias, cinco argumentos) son convención del toolkit.

## 9. Sistema visual

### 9.1 Gobernanza

`marca.json` define colores, tipografía, logo, formato de cifras e idioma, y lo leen todos los formatos.

- El color tiene significado y es constante en todo el entregable; lo demás va en neutro.
- El título dice el hallazgo y el subtítulo dice métrica, unidad y periodo. Siempre hay fuente y fecha.
- Las barras empiezan en cero. No se usan 3D, doble eje ni colores decorativos.
- Contraste mínimo de 4,5:1 en texto y 3:1 en elementos gráficos ([WCAG 2.2](https://www.w3.org/TR/WCAG22/)). Nada depende solo del color.

### 9.2 Qué gráfica usar

| Quiero mostrar | Usa | Evita |
|---|---|---|
| Cambio en el tiempo | Línea; barras con pocos periodos | Área apilada para comparar series |
| Comparación o ranking | Barras horizontales ordenadas | Circular, radar |
| Parte de un todo | Barra apilada al 100 %; circular con dos o tres partes | Circular con muchas partes |
| Distribución | Histograma, caja | Solo el promedio |
| Relación | Dispersión | Doble eje |
| Variación entre dos totales | Cascada | Dos circulares |
| Embudo | Barras con tasa entre etapas | Embudo decorativo sin escala |
| Cohortes | Mapa de calor con valores | Muchas líneas superpuestas |
| Un dato clave | Número con comparación | Velocímetro |

### 9.3 Composición

- **Tablero:** definir contexto, información, estructura, representación, distribución, espacio e interacción, en ese orden.
- **Jerarquía:** el mensaje va arriba a la izquierda y los encabezados deben entenderse solos.
- **Patrón F:** está documentado con seguimiento ocular, pero describe lo que pasa cuando la página no guía la mirada. No es
  una plantilla: se usa como alerta para poner lo importante al inicio y usar buenos encabezados.
- **Patrón Z:** sirve para piezas con poco contenido, como una portada o un one pager. Es convención de diseño; no encontramos
  estudios que la midan.

### 9.4 Diagramas ejecutivos en SVG

Tipos: arquitectura, flujo, proceso por responsable, árbol de problema, árbol de decisión, matriz 2×2, hoja de ruta, embudo y
cascada. Se describen en un archivo de datos y `tk diagram` los dibuja; así son editables, repetibles y no gastan tokens en
coordenadas.

| Cualidad | Requisito | Control |
|---|---|---|
| Escala limpia | `viewBox`, sin tamaño fijo, sin imágenes incrustadas | Automático |
| Legibilidad inmediata | Un mensaje, hasta 12 nodos, texto de 12 px o más al tamaño final | Automático y revisión visual |
| Orden | Alineado a cuadrícula, una dirección de lectura, sin cruces evitables | Revisión visual |
| Accesibilidad | `role="img"`, `<title>` y `<desc>`; contraste de la sección 9.1 | Automático |
| Portabilidad | Tipografía del sistema, sin scripts ni recursos externos | Automático |
| Peso | Menos de 100 KB | Automático |
| Presentaciones | Exportable a PNG al doble de resolución si el destino no admite SVG | Prueba manual |

Los límites de 12 nodos, 12 px y 100 KB son convención del toolkit y se ajustan con el uso. Si un diagrama necesita más nodos,
se divide en vista general y detalle. **Todo visual se abre y se mira antes de entregarlo.**

## 10. Fuentes

Las reglas se escriben con palabras propias y con cita. Los libros y PDF no se suben al repositorio.

| Fuente | Qué se toma | Qué no se toma | Alcance leído |
|---|---|---|---|
| [HubSpot, Introduction to Data Analytics](https://www.hubspot.com/hubfs/HubSpots%20Guide%20to%20Data%20Analytics.pdf) | Tipos de análisis por pregunta, selección y auditoría de KPI, registro de decisiones, mínimo de datos | Descartar datos incompletos sin medirlos; que la analítica prescriptiva elimina el sesgo; su explicación de clustering, poco precisa | Completa, 50 páginas |
| [Dashboard Design Patterns](https://dashboarddesignpatterns.github.io/processguidelines.html) (Bach et al., IEEE VIS 2022) | Etapas de diseño, tipos de tablero, balance entre espacio, páginas, abstracción e interacción | Tableros de tipo infografía | Guía de proceso, balances y parte de los tipos |
| *Storytelling with Data* (Knaflic, Wiley, 2015) | Las seis lecciones: contexto, visual adecuado, quitar ruido, enfocar atención, pensar como diseñador, contar la historia | Texto, figuras y ejemplos del libro | Solo resúmenes públicos |
| [IBM i 7.1, Performance and Query Optimization](https://www.ibm.com/docs/en/ssw_ibm_i_71/rzajq/rzajq.pdf) | Columnas explícitas, tipos iguales, sin cálculos en el filtro, sin comodín inicial, índices según filtros y joins | Parámetros y tipos de índice propios de IBM i | Índice y secciones de consejos; 404 páginas |
| [The KPI Dictionary, Vol. 1](https://kpiinstitute.org/wp-content/uploads/2017/08/Dictionary_Vol1_Preview.pdf) (KPI Institute, 2015) | Estructura de ficha: nombre con unidad, definición, submétricas, fórmula, código; taxonomía por área | Definiciones literales: derechos reservados | Muestra de 12 páginas |

**Complementarias:** [Minto](https://barbaraminto.com/) para pirámide y MECE;
[Nielsen Norman Group](https://www.nngroup.com/articles/f-shaped-pattern-reading-web-content/) para lectura en pantalla;
[FT Visual Vocabulary](https://github.com/Financial-Times/chart-doctor/blob/main/visual-vocabulary/README.md) para tipos de gráfica;
[Guía de visualización de la UE](https://data.europa.eu/apps/data-visualisation-guide/accessible-svg-and-aria) para SVG accesible;
[Kimball](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/) para modelado;
[OpenIntro](https://www.openintro.org/book/os/) y [Forecasting: Principles and Practice](https://otexts.com/fpp3/) para estadística y pronóstico.
Se leen a fondo al escribir cada ficha.

`docs/fuentes.md` registra por regla: fuente, página o sección y nivel de evidencia (**estudio**, **estándar**, **práctica
profesional** o **convención propia**). Pareto, 5 porqués, Eisenhower e impacto y esfuerzo aún no tienen fuente primaria
elegida; la fase B la define antes de escribir su ficha.

## 11. Uso de tokens

- `SKILL.md` de hasta 150 líneas; fichas de hasta 60, leídas solo cuando se usan.
- El cálculo, las gráficas y los diagramas los hace Python.
- `tk query` muestra un resumen y deja el resultado completo en archivo. Muestra 12 filas por consulta.
- Agents con modelo económico en tareas mecánicas y modo rápido sin subagentes.
- Se mide el consumo de cada caso de ejemplo y se publica con su método.

**Medición de valor.** Por flujo se comparan los minutos manuales que estima la persona con los minutos usando el toolkit,
incluida la revisión. Solo se publican cifras medidas, con su método.

## 12. Fases

| Fase | Entregable | Criterio de salida |
|---|---|---|
| A. Base común | `intake`, rutas por rol, compuertas configurables, `entregas/`, `.gitignore`, `docs/fuentes.md`, modelo por agent | El caso de Growth sigue pasando; G1 se bloquea con un campo vacío; 40 pedidos de prueba (10 por rol) llegan a la ruta correcta en al menos 36 |
| B. Pensar y analizar | `problem-solving`, `requirements`, `business-analyst`, guías de SQL y Python, métodos de fase B | Caso de Business Analyst resuelto: del problema al caso de negocio |
| C. Comunicar | `visual-design`, `storytelling`, `tk diagram`, tablero genérico, one pager, presentación | Un mismo caso sale en tres formatos con la misma marca; los SVG pasan los controles y la revisión visual |
| D. Datos y BI | `data-modeling`, `bi-delivery`, `bi-developer`, Excel, plantillas de scripts y herramientas internas | Casos de Data Engineer y de BI resueltos |
| E. Profundidad | Métodos avanzados, `cs-ops` con WFM, `finance` | Un caso por dominio; pronóstico comparado con la línea base |
| F. Conexión | Bases de datos y nube en solo lectura, Slack, diagnóstico RPA, publicación del repositorio | Conexiones documentadas y sin credenciales en el repo |

Cada fase termina con sus pruebas pasando, un ensayo real con Claude y documentación al día. Las fases A a D completan los
cuatro roles; E y F retoman las fases 2, 3 y 5 de la v0.2. La fase 4 queda repartida entre B, C y D, y Slack pasa a F.

**Punto de partida:** la versión de la demo es el primer commit de `main`.

## 13. Riesgos

| Riesgo | Mitigación |
|---|---|
| Demasiada amplitud y poca profundidad | Un caso resuelto por rol como condición de salida |
| Se activa el skill equivocado | Pruebas de ruta por rol y pocas descripciones, bien distintas |
| La entrevista cansa | Dos rondas como máximo, «no lo sé» válido y modo rápido |
| Los marcos se aplican como receta | Cada ficha dice cuándo no usarla |
| Dependencias nuevas rompen la portabilidad | Opcionales y aisladas; el flujo base sigue con biblioteca estándar |
| Derechos de autor | Palabras propias, cita y PDF fuera del repo |

## 14. Fuera de alcance

Escritura en bases de datos, despliegue en producción, archivos `.pbix` o `.twb`, envío automático de mensajes, datos
personales reales y asesoría legal o financiera.

## 15. Decisiones

Las decisiones 1 y 2 se aprobaron con la SPEC. Las demás siguen la recomendación salvo que la persona indique otra cosa.

| # | Decisión | Recomendación |
|---|---|---|
| 1 | Ampliar a cuatro roles con rutas, no con un plugin por rol | Aprobar |
| 2 | Orden de fases A a F | Aprobar |
| 3 | Formato de presentación | HTML primero; PowerPoint como dependencia opcional |
| 4 | Primera base de datos | PostgreSQL, por ser la más fácil de probar en local |
| 5 | *Storytelling with Data* | Si tienes una copia, ponla en `referencias/` para redactar las fichas con páginas exactas |
| 6 | Licencia del repositorio | MIT para el código; lineamientos con palabras propias |
