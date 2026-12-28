---
name: intake
description: Entrevista previa de un caso de analytics-toolkit. Recoge decisión, audiencia, periodo, fuentes, permisos y criterio de éxito antes de desarrollar. Úsalo al empezar un caso, cuando el pedido sea vago o cuando pidan preparar un brief.
---

# intake

Objetivo: no escribir una consulta ni un documento con datos incompletos.

1. Lee lo que la persona ya dijo y llena `caso.json`. No preguntes lo que ya respondió.
2. Pregunta solo lo que falte, en **máximo dos rondas de cinco preguntas**. Ofrece opciones cuando ayuden.
   Prioriza: decisión y quién decide, pregunta, periodo y población, fuentes y permisos, formato y audiencia.
3. Propón la ruta y confírmala en una frase (tabla de rutas en el skill `start`).
4. Ejecuta `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/tk.py" intake --case <caso>`. Lista lo que falta; si está completo,
   escribe `brief.md`. Si cambias `caso.json` después, usa `--rewrite-brief`.

## `caso.json`

`rutas`: una o más de `data-analyst`, `data-engineer`, `business-analyst`, `bi`.
`entrevista`: `decision, decide, pregunta, audiencia, formato_entrega, periodo, poblacion, fuentes, permisos,
sensibilidad, criterio_exito, fecha`.

## Reglas

- «No lo sé» es una respuesta válida. Escríbela como `No lo sé: <supuesto que se usará>`; queda visible en el brief.
- No rellenes un campo por tu cuenta. Si propones un valor, la persona lo confirma antes de G1.
- Si la fuente tiene datos personales, pide una versión agregada o sin identificadores.
- G1 no se puede aprobar mientras falte un campo.
