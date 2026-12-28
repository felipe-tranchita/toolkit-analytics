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

## Abiertas

Paso a público, idioma de la documentación pública y licencia (SPEC 1.2, sección 15).
