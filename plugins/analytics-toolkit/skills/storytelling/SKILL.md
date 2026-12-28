---
name: storytelling
description: Convierte hallazgos en una historia para decidir - one pager, presentación, resumen ejecutivo o mensaje. Úsalo cuando pidan presentar, resumir o convencer con resultados que ya existen. Para el tablero usa dashboard; para resolver el problema, problem-solving.
---

# storytelling

Archivo: `historia.json` (se aprueba en G3)

Una sola historia produce los tres formatos: `one_pager`, `presentacion` y `mensaje`. Así ninguno contradice a otro.

1. **Contexto:** quién lee, qué decide, cuánto tiempo tiene.
2. **Idea central:** una frase con hallazgo, consecuencia y acción.
3. **Apertura:** situación, complicación, pregunta y respuesta. La respuesta es la primera frase del mensaje.
4. **Argumentos:** de dos a cinco (tres para el one pager), del más fuerte al más débil, cada uno con un visual.
5. **Cierre:** qué se pide, a quién, para cuándo y qué pasa si no se actúa.

## `historia.json`

```
idea_central, situacion, complicacion, pregunta, respuesta, limite
evidencia{marcador: {query, where, column, format}}
argumentos[{titulo, texto, visual}]
decision{accion, responsable, fecha, riesgo}
```

`visual` es un bloque con el formato de `tablero.json` (skill `dashboard`) o `{"diagrama": "diagramas/x.json"}`.

`mensaje` sirve para Slack, Teams o correo: es un borrador que la persona copia y envía. Si pide enviarlo desde aquí, muestra
canal y texto exactos y pide G4.

## Comprobaciones

- Lee solo los títulos, en orden: deben contar la historia completa.
- Cada argumento existe como hallazgo o resultado aprobado. Si la historia necesita algo nuevo, vuelve al análisis.
- `limite` dice lo que más podría cambiar la decisión. No lo suavices.
- Corta lo que el lector no necesita para decidir, aunque haya costado trabajo.
- Elige el orden por la audiencia: la respuesta primero para quien decide; el recorrido primero solo para quien debe
  convencerse del método.

Los límites de palabras y de argumentos son convención del toolkit y `tk review` los comprueba.
