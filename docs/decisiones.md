# Registro de decisiones

## 2026-12-28. Verificación contra la documentación de plugins

Fuentes: code.claude.com/docs (plugins/manifest-reference, plugins/components, plugin-marketplaces, hooks, skills, sub-agents) y la CLI 2.1.358.

| # | Hallazgo | Decisión |
|---|---|---|
| D1 | Un plugin no carga `CLAUDE.md` ni `rules/` (confirma la SPEC). | El hook `SessionStart` inyecta las reglas y el skill `start` las lee. |
| D2 | El contexto que inyecta un hook tiene tope de 10.000 caracteres. | Las reglas son cortas y una prueba vigila el tope. |
| D3 | Los subagentes sí pueden lanzar otros (hasta 3 niveles). La SPEC decía que no. | `start` sigue orquestando en la conversación principal, ahora porque las compuertas necesitan hablar con la persona. Los agents no tienen la herramienta `Agent`. |
| D4 | Existe el evento `SubagentStart`. | Se usa para que los agents del plugin reciban las reglas. |
| D5 | Los agents de plugin ignoran `hooks`, `mcpServers` y `permissionMode`. | La protección va en `hooks/hooks.json`; cada agent limita `tools`. |
| D6 | `${CLAUDE_PLUGIN_ROOT}` se sustituye en skills y agents, pero no existe como variable en Bash. | Las rutas se escriben con `${CLAUDE_PLUGIN_ROOT}` en el Markdown. |
| D7 | Al instalar solo se copia la carpeta del plugin. | El caso de ejemplo vive en `plugins/analytics-toolkit/examples/`; `examples/` de la raíz es la salida resuelta para leer en GitHub. |

## 2026-12-28. Diseño

| # | Decisión | Por qué |
|---|---|---|
| D8 | Python 3.8+ solo con biblioteca estándar; SQL en SQLite en memoria. | Cero instalación en una máquina limpia. |
| D9 | Las compuertas son código: cada aprobación guarda la huella de los archivos aprobados y se invalida si cambian. Los pasos siguientes se niegan a correr sin ella. | Que "human in the loop" no dependa solo de instrucciones. |
| D10 | El hook pide confirmación (`ask`) para `tk.py approve` y niega editar `gates.json` a mano. | La IA no puede aprobarse sin que la persona lo vea. |
| D11 | G2 se pide también con datos de ejemplo. | Más estricto que la SPEC y hace visible la compuerta. |
| D12 | Las reglas completas y el bloqueo de operaciones peligrosas solo se activan en carpetas con la marca `.analytics-toolkit`. | Instalar el plugin no debe cambiar el comportamiento de otros proyectos. |
| D13 | Los hallazgos no llevan cifras escritas: usan marcadores que se resuelven contra los resultados. | Evita cifras inventadas o desactualizadas. |
| D14 | Gráficas en SVG generado por Python, sin librerías ni red. | Tablero autocontenido. |

## 2026-12-28. SPEC 1.2, fase A

| # | Decisión | Por qué |
|---|---|---|
| D15 | Cuatro roles como rutas de un mismo plugin, no un plugin por rol. | Los roles comparten tareas y un caso puede cruzarlos. |
| D16 | `caso.json` guarda rutas y entrevista; cada compuerta aprueba la unión de archivos de sus rutas. | Encadenar roles sin duplicar compuertas. |
| D17 | G1 se bloquea si falta un campo; «no lo sé» es válido y aparece como supuesto en brief, tablero y ficha. | Datos completos sin frenar a quien no tiene todas las respuestas. |
| D18 | Una plantilla con `[COMPLETAR]` no se puede aprobar. | Evita aprobar documentos vacíos. |
| D19 | La revisión guarda la huella de lo revisado y G3 la exige. | Antes se podía cambiar un hallazgo después de la revisión y aprobar G3 sin repetirla. |
| D20 | La conciliación automática se limita al embudo y avisa en los demás casos. | Con otros datos la revisión fallaba al buscar `leads.csv`. |
| D21 | `data-engineer` usa `sonnet`, `storyteller` usa `haiku`; `analyst` y `reviewer` heredan el modelo de la sesión. | Ahorro en tareas mecánicas, sin bajar el razonamiento donde se decide. |
| D22 | Repositorio privado en GitHub; el correo de los commits es el privado de GitHub. | Privado hasta revisar, y sin exponer datos personales. |

## 2026-12-28. SPEC 1.2, fases B a F

| # | Decisión | Por qué |
|---|---|---|
| D23 | `routes.py` es la única fuente de rutas, compuertas, formatos y responsables; `tk next` da un solo paso. | Que la orquestación no dependa de la memoria del modelo ni se repita en varios skills. |
| D24 | Un responsable por archivo, comprobado contra agents y skills. | Evita solapamientos. |
| D25 | Un solo `tk run`; `tk review` repite el plan en memoria y compara. | Detecta resultados que ya no corresponden al plan. |
| D26 | Tablero y pruebas de datos declarativos (`tablero.json`, `calidad.json`). Reemplaza a D20. | El tablero anterior solo servía para el embudo. |
| D27 | Análisis declarados antes de ver resultados, corrección de Holm y validación contra una referencia simple (`apto`). | Reduce hallazgos por azar. |
| D28 | Los márgenes de `apto` se ajustaron midiendo ruido puro. | La primera versión aceptaba 30 % de los pronósticos y 15 % de los segmentos sin patrón real; ahora, 5 % y 0 %. |
| D29 | Una sola `historia.json` para one pager, presentación y mensaje. | Los tres formatos no pueden contradecirse. |
| D30 | Skills de dominio sin archivos propios. | Aportan definiciones y trampas sin duplicar `metrics` ni `statistics`. |
| D31 | `tk extract` copia a `datos/raw` tras G1 y confirmación; las credenciales quedan en la herramienta de la fuente. | Resultado repetible y nada sensible en el repositorio. |
| D32 | Los diagramas se dibujan con `tk render`; no existe `tk diagram`. Los datos semánticos van en `modelo_semantico.json`. | Un comando menos y sin choque con el `modelo.json` de Data Engineer. |
| D33 | `storyteller` y `bi-developer` usan `sonnet`; corrige D21. | Redactan y diseñan, no es una tarea mecánica. |
| D34 | Sin PowerPoint por ahora. | Exige una dependencia; el HTML se imprime a PDF. |

## 2026-12-28. Auditoría del repositorio

| # | Decisión | Por qué |
|---|---|---|
| D35 | Cada carpeta privada lleva su propio `.gitignore` con `*`. Se elimina `tk protect`. | Un caso creado fuera de `casos/` quedaba visible para git, y la protección dependía de pedir permiso para editar un archivo ajeno. |
| D36 | `tk init` exige una carpeta nueva o vacía. | El `.gitignore` propio no debe ocultar trabajo que no es del toolkit. |
| D37 | Los resultados se guardan con 12 cifras y se comparan con tolerancia de 1e-9. | Al correr en Python 3.8 y 3.14 cambiaba el último decimal, y con él la huella: un caso aprobado en un equipo parecía alterado en otro. |
| D38 | GitHub Actions en Linux, macOS y Windows, con acciones fijadas por huella y permiso de solo lectura. | Detectó D37 en su primera ejecución. |

## 2026-12-29. Catálogo de métricas

| # | Decisión | Por qué |
|---|---|---|
| D39 | `docs/metrics_catalog.py` es la única fuente de las fichas de métricas de `marketing`, `finance` y `cs-ops`. | Una fórmula se escribe una vez y una prueba la recalcula. |
| D40 | Las referencias de valor se marcan como orientativas cuando no hay fuente primaria. | No presentar una convención como medición. |

## 2026-12-29. Preparación para publicar

| # | Decisión | Por qué |
|---|---|---|
| D41 | Licencia MIT. | Permite usar y modificar el toolkit conservando la autoría; aprobada por Felipe. |
| D42 | La portada del README es un SVG animado. | GitHub no ejecuta HTML ni JavaScript en el README. |

## Abiertas

Idioma de la documentación pública (SPEC 1.2, sección 15). El repositorio es público desde el 2026-12-29.
