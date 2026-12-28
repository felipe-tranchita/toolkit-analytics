---
name: intake
description: Entrevista previa de un caso - decisión, audiencia, periodo, fuentes, permisos y criterio de éxito - y brief completo. Úsalo cuando start abra un caso, el pedido sea vago o pidan preparar un brief.
---

# intake

Archivo: `caso.json` (se aprueba en G1)

1. Lee lo que la persona ya dijo y llena `caso.json`. No preguntes lo que ya respondió.
2. Pregunta solo lo que falte, en **máximo dos rondas de cinco preguntas**, con opciones cuando ayuden. Prioriza decisión y
   quién decide, pregunta, periodo y población, fuentes y permisos, formatos y audiencia.
3. Ejecuta `tk intake --case <caso>`: lista lo que falta y, si está completo, escribe `brief.md`. Si cambias `caso.json`
   después, usa `--rewrite-brief`.

## Campos

`rutas`: una o más de `data-analyst`, `data-engineer`, `business-analyst`, `bi`.
`entrevista`: `decision, decide, pregunta, audiencia, formatos, periodo, poblacion, fuentes, permisos, sensibilidad,
criterio_exito, fecha`.

`formatos` es una lista con `tablero` (rutas `data-analyst` y `bi`), `one_pager`, `presentacion`, `mensaje`, `documento` o
`excel`. Con «No lo sé» se usa el de la ruta.

## Reglas

- «No lo sé» es válido: `No lo sé: <supuesto que se usará>`. Queda visible en el brief y en la entrega.
- No rellenes un campo por tu cuenta. Si propones un valor, la persona lo confirma.
- Si la fuente tiene datos personales, pide una versión agregada o sin identificadores.
