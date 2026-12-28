---
name: data-quality
description: Perfila datos, detecta problemas de calidad y limpia con reglas declaradas y bitácora. Úsalo al recibir un CSV o una fuente nueva, o cuando pidan revisar duplicados, nulos, formatos o consistencia.
---

# data-quality

Los crudos en `datos/raw/` nunca se editan.

1. `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/tk.py" profile --case <caso>` (solo lectura).
2. Lee `perfil.md`. Busca: duplicados (exactos y por llave), variantes de una misma categoría, nulos, fechas en
   orden imposible, cuentas de prueba, rangos raros.
3. Propón `limpieza.json`. Claves por tabla: `normalize` {columna: {variante: valor}}, `fill` {columna: valor},
   `dedupe_on` [columnas], `drop_if` [{column, equals, reason}], `drop_if_before` [{column, before, reason}].
4. Explica cada regla y cuántas filas afecta. Se aprueba en G2.
5. Con G2: `tk.py clean --case <caso>` y muestra `bitacora_limpieza.md`.

Si un problema no se puede corregir con estas reglas, decláralo como limitación; no inventes el dato.
