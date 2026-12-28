---
name: start
description: Punto de entrada de analytics-toolkit para pedidos de análisis de datos, ingeniería de datos, business analysis y BI. Elige la ruta por rol y orquesta con compuertas humanas. Úsalo cuando pidan analizar un embudo o una métrica, modelar o validar datos, estructurar un problema o requisitos, diseñar KPI o un tablero, o no sepan qué skill usar.
---

# start: del pedido a la entrega

Corre en la conversación principal: solo aquí se pueden pedir aprobaciones.

Antes de nada lee las reglas en `${CLAUDE_PLUGIN_ROOT}/rules/`. La herramienta determinista es
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/tk.py"` (en Windows, `python`). Abajo se abrevia `tk`.

## 0. Elegir el camino

**Modo rápido.** Para una duda puntual (explicar una consulta, una fórmula, un dato) responde directo: sin caso ni
subagentes, con supuestos escritos y sin publicar. Si hay una decisión de negocio detrás, abre un caso.

**Caso.** Elige la ruta por lo que se va a entregar, no por el cargo de quien pide:

| Ruta | Cuándo | Entrega |
|---|---|---|
| `data-analyst` | Explicar qué pasó y por qué, comparar, medir un efecto, recomendar con datos | Hallazgos y tablero |
| `data-engineer` | Modelar tablas, unir fuentes, validar calidad, diseñar un pipeline | `modelo.md`, `pruebas.md` |
| `business-analyst` | Problema aún sin definir, requisitos, procesos, opciones, caso de negocio | `arbol.md`, `recomendacion.md` |
| `bi` | Medición recurrente: KPI, modelo semántico, tablero que se consulta cada semana o mes | Métricas, modelo semántico, tablero |

Si el pedido cruza roles, usa varias rutas en orden (`--route business-analyst --route data-analyst`): cada compuerta
aprueba los archivos de todas. Si dudas entre dos, pregunta cuál entrega necesita.

Marketing o Growth usa además el skill `marketing`. Customer Success y finanzas aún no tienen skill propio: dilo y sigue
con la ruta general. El tablero automático solo dibuja embudos (ver `dashboard`).

Crea el caso en `casos/<nombre-corto>/`:
- Demo o embudo de SaaS para pymes: `tk init --case casos/<nombre> --example growth-funnel` (datos sintéticos y
  borradores listos, incluida la entrevista).
- Datos propios: `tk init --case casos/<nombre> --route <ruta>` y copia los CSV a `datos/raw/`.

Luego usa el skill `intake`: pregunta lo que falte y ejecuta `tk intake`. En el ejemplo, muestra la entrevista ya
respondida y pide que la confirme o la corrija.

## 1. G1: pregunta, alcance y definiciones
Con la entrevista completa, ajusta `brief.md`. En `data-analyst` y `bi` redacta también `metricas.json` (skill `metrics`) y
ejecuta `tk metrics --case ...`. Muestra pregunta, alcance, fuera de alcance y una tabla corta de métricas con fórmula y dueño. Pregunta:
"¿Apruebas G1? ¿Con qué nombre lo registro?" Detente y espera.

Tras el sí: `tk approve --case ... --gate G1 --by "<nombre>"`. El hook pedirá además confirmar el comando.

## 2. G2: fuentes, plan y consultas
**Rutas de documentos.** Completa las plantillas del caso: `arbol.md` en `business-analyst`; `modelo.md`, `limpieza.json` y
las pruebas como `consultas/*.sql` en `data-engineer`; `modelo_semantico.md` y `boceto.md` en `bi`. Una plantilla con
`[COMPLETAR]` no se puede aprobar. Muestra el plan, pide G2 y detente.

**Rutas con datos** (`data-analyst`, `data-engineer`, `bi`).
Delega en el agent `analytics-toolkit:data-engineer`: perfilar (`tk profile`), ajustar `limpieza.json` y
`consultas/*.sql`. Muestra: problemas de calidad encontrados, qué regla corrige cada uno y qué responde cada
consulta. Pide G2 y detente. No ejecutes limpieza ni consultas antes.

## 3. Análisis
En `business-analyst` prueba cada hipótesis con su evidencia y redacta `recomendacion.md`. En `data-engineer` ejecuta
`tk clean` y `tk query`, y resume cada prueba en `pruebas.md`. Ambos exigen evidencia, supuestos y limitaciones.

En `data-analyst` y `bi`:
Delega en `analytics-toolkit:analyst`: `tk clean`, `tk query`, `tk stats` y redactar `hallazgos.json`.
En el ejemplo, parte del borrador con `tk add-findings --case ... --example growth-funnel` y verifica que
cada afirmación se sostenga con los resultados.

## 4. Revisión y G3
Delega en `analytics-toolkit:reviewer` (ejecuta `tk review`). Si rechaza, corrige y repite.
Muestra hallazgos con sus cifras, confianza, supuestos, limitaciones y las observaciones del reviewer.
Pide G3 y detente.

## 5. Entrega
Delega en `analytics-toolkit:storyteller`: `tk render`. Entrega la ruta del tablero y un resumen de tres líneas.
En rutas de documentos no hay tablero: la entrega son sus documentos.

Pregunta el nombre del proyecto y ejecuta `tk package --case ... --project "<proyecto>" --name "<entrega>"`. Copia los
archivos aprobados y una ficha a `entregas/<proyecto>/<fecha>_<nombre>/`.

## G4
El toolkit no envía ni publica. Si la persona pide compartir fuera, explica qué saldría, a quién y pide G4;
tras el sí registra `tk approve --gate G4` y deja que ella haga el envío.

## Si algo cambia
Si la persona corrige una definición, consulta o dato ya aprobado, ejecuta `tk status --case ...`, di qué
compuertas vencieron y pídelas de nuevo.
