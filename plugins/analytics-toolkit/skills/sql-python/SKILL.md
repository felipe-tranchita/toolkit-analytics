---
name: sql-python
description: Escribe, revisa y optimiza SQL y scripts de Python de solo lectura, con pruebas. Úsalo cuando pidan una consulta, revisar o acelerar SQL, o automatizar un cálculo. Para diseñar tablas usa data-modeling; para elegir el método estadístico, statistics.
---

# sql-python

Archivos: `consultas/*.sql`, `fuentes.json`, `extracciones/*.sql` (se aprueban en G2)

1. Antes de escribir, di la pregunta, el grano y las columnas de salida.
2. Un archivo `consultas/NN_nombre.sql` por pregunta. Lee `references/sql.md`; para scripts, `references/python.md`.
3. Los parámetros de negocio se leen de la tabla `params`, que viene de `metricas.json`. No los escribas fijos.
4. Cada columna numérica debe estar en `columns` de una métrica; las agrupaciones, en `dimensiones`.
5. `tk check` valida sin ejecutar. `tk run` ejecuta el plan aprobado y muestra 12 filas por resultado.

Si los datos están en una base, lee `references/conexiones.md` y usa `tk extract`; no llames al cliente de la base directamente.

Fuera de un caso: entrega la consulta con sus supuestos y pruébala sobre una muestra antes de afirmar que funciona. Nunca
escribas en una fuente.
