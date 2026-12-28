---
name: sql-python
description: Escribe y revisa SQL y scripts de análisis en solo lectura, probados sobre una muestra. Úsalo cuando pidan una consulta, revisar SQL, o automatizar un cálculo.
---

# sql-python

- En un caso, cada consulta es un archivo `consultas/NN_nombre.sql` con una sola sentencia `SELECT` (o `WITH`)
  y un comentario que diga qué pregunta responde. Dialecto: SQLite. Los parámetros de negocio se leen de la tabla
  `params` (viene de `metricas.json`), no se escriben fijos.
- Escribe la lista de columnas necesarias; no uses `SELECT *`.
- Cada columna numérica de salida debe estar en `columns` de alguna métrica; las agrupaciones, en `dimensiones`.
- Revisa antes de entregar: grano, duplicación por joins, nulos, división por cero, ventanas de observación
  incompletas y filtros de fecha.
- Se ejecutan con `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/tk.py" query --case <caso>` (requiere G1 y G2).
  Los resultados quedan en `resultados/`; en pantalla salen 12 filas por consulta (`--rows` para ver más).
- Fuera de un caso: entrega la consulta con sus supuestos y pruébala sobre una muestra antes de afirmar que funciona.
  Para fuentes reales, la persona la aprueba antes (G2) y nunca se escriben datos.
- Los scripts usan la biblioteca estándar salvo que la persona apruebe una dependencia.
