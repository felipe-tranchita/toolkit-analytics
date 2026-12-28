---
name: statistics
description: Elige y ejecuta el método de análisis según la pregunta - diferencias, relaciones, concentración, efecto mezcla y demás - con tamaño del efecto, incertidumbre y supuestos. Úsalo cuando pregunten si una diferencia es real, por qué cambió una cifra o qué método aplicar. Para definir la cifra usa metrics; para consultarla, sql-python.
---

# statistics

Archivos: `analisis.json` (G2), `hallazgos.json` (G3)

1. Parte de la pregunta y de la decisión, no de la técnica. Elige en `references/metodos.md`.
2. Declara el análisis en `analisis.json` **antes** de ver resultados: `{id, pregunta, type, query, ...}`. Agregar pruebas
   después de mirar los datos es buscar hasta encontrar; si hace falta, vuelve a G2 y dilo.
3. `tk run` deja el resumen en `resultados/estadistica.json` (una fila por `id`) y el detalle en `resultados/detalle_<id>.json`.
4. Redacta `hallazgos.json` con el formato de `references/hallazgos.md`.

## Al interpretar

- Primero el tamaño del efecto y su intervalo; después el valor p. Con varias pruebas usa `p_ajustado`.
- `supuestos_ok` falso: dilo y baja la confianza.
- `apto` en 0: el modelo no superó su validación. La revisión rechaza un hallazgo que lo use.
- Sin asignación aleatoria ni grupo de control, no hay causa.
- Una diferencia real puede ser irrelevante. Di qué cambio importaría para la decisión.
