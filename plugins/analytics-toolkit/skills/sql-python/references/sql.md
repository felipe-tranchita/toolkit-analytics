# Guía de SQL

`tk check` bloquea lo marcado con ■ y avisa lo marcado con ▲. Lo demás lo revisa el reviewer.

- ■ Encabezado con `-- Pregunta:` y `-- Grano:`, separado del código por una línea vacía.
- ■ Una sola sentencia `SELECT` o `WITH`. ■ Lista de columnas, sin `SELECT *`. ■ `JOIN` con condición.
- Una idea por CTE, con nombre de negocio (`clientes_activos`, no `t1`). `snake_case` en alias.
- **Joins:** cuenta filas antes y después. Si el grano cambia, agrega antes de unir.
- **Filtros:** mismo tipo a ambos lados; sin funciones sobre la columna filtrada, porque impiden usar índices.
- ▲ `LIKE` que empieza por comodín recorre toda la tabla.
- ▲ Fechas con rango semiabierto: `>= inicio AND < fin`. Declara la zona horaria.
- ▲ Denominador protegido con `NULLIF`. Di qué significa un nulo antes de reemplazarlo.
- **Tasas:** suma numeradores y denominadores; no promedies tasas.
- **Costo:** filtro de partición y muestra antes de la consulta completa. `LIMIT` no reduce lo que se factura en BigQuery.
- Los índices solo se recomiendan: crearlos es una escritura.

## Dialectos

En un caso se ejecuta SQLite sobre las copias locales. La extracción usa el dialecto de la fuente.

| Tema | SQLite | PostgreSQL | BigQuery | Databricks SQL |
|---|---|---|---|---|
| Mes | `substr(f, 1, 7)` | `date_trunc('month', f)` | `DATE_TRUNC(f, MONTH)` | `date_trunc('MONTH', f)` |
| Días entre fechas | `julianday(b) - julianday(a)` | `b::date - a::date` | `DATE_DIFF(b, a, DAY)` | `datediff(b, a)` |
| Contar con condición | `SUM(CASE WHEN ...)` | `COUNT(*) FILTER (WHERE ...)` | `COUNTIF(...)` | `count_if(...)` |
| División segura | `x / NULLIF(y, 0)` | igual | `SAFE_DIVIDE(x, y)` | `try_divide(x, y)` |
