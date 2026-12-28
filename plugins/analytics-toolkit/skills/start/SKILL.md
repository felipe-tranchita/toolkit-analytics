---
name: start
description: Orquesta un pedido de análisis de punta a punta (brief, métricas, datos, análisis, revisión, tablero) con compuertas humanas. Úsalo cuando la persona pida analizar un embudo, canales, campañas, cohortes, una pregunta de negocio o "quiero un tablero", o no sepa qué skill usar.
---

# start: del brief al tablero

Corre en la conversación principal: solo aquí se pueden pedir aprobaciones.

Antes de nada lee las reglas en `${CLAUDE_PLUGIN_ROOT}/rules/`. La herramienta determinista es
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/tk.py"` (en Windows, `python`). Abajo se abrevia `tk`.

## 0. Entender el pedido
Identifica enfoque, pregunta de negocio y decisión que se tomará. Si es marketing o Growth, usa el skill `marketing`.
Customer Success y finanzas aún no están cubiertos: dilo y ofrece el flujo general.

Crea el caso en `casos/<nombre-corto>/`:
- Embudo de SaaS para pymes, o la persona pide una demo: `tk init --case casos/<nombre> --example growth-funnel`
  (datos sintéticos, definiciones, limpieza y consultas ya redactadas como borrador).
- Datos propios: `tk init --case casos/<nombre>`, copia los CSV a `datos/raw/` y redacta los archivos.

## 1. G1: pregunta, alcance y definiciones
Redacta o ajusta `brief.md` con lo que la persona dijo y `metricas.json` (skill `metrics`). Ejecuta `tk metrics --case ...`.
Muestra pregunta, alcance, fuera de alcance y una tabla corta de métricas con fórmula y dueño. Pregunta:
"¿Apruebas G1? ¿Con qué nombre lo registro?" Detente y espera.

Tras el sí: `tk approve --case ... --gate G1 --by "<nombre>"`. El hook pedirá además confirmar el comando.

## 2. G2: fuentes, limpieza y consultas
Delega en el agent `analytics-toolkit:data-engineer`: perfilar (`tk profile`), ajustar `limpieza.json` y
`consultas/*.sql`. Muestra: problemas de calidad encontrados, qué regla corrige cada uno y qué responde cada
consulta. Pide G2 y detente. No ejecutes limpieza ni consultas antes.

## 3. Análisis
Delega en `analytics-toolkit:analyst`: `tk clean`, `tk query`, `tk stats` y redactar `hallazgos.json`.
En el ejemplo, parte del borrador con `tk add-findings --case ... --example growth-funnel` y verifica que
cada afirmación se sostenga con los resultados.

## 4. Revisión y G3
Delega en `analytics-toolkit:reviewer` (ejecuta `tk review`). Si rechaza, corrige y repite.
Muestra hallazgos con sus cifras, confianza, supuestos, limitaciones y las observaciones del reviewer.
Pide G3 y detente.

## 5. Entrega
Delega en `analytics-toolkit:storyteller`: `tk render`. Entrega la ruta del tablero y un resumen de tres líneas.

## G4
El toolkit no envía ni publica. Si la persona pide compartir fuera, explica qué saldría, a quién y pide G4;
tras el sí registra `tk approve --gate G4` y deja que ella haga el envío.

## Si algo cambia
Si la persona corrige una definición, consulta o dato ya aprobado, ejecuta `tk status --case ...`, di qué
compuertas vencieron y pídelas de nuevo.
