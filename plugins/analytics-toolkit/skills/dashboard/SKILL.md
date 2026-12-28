---
name: dashboard
description: Diseña un tablero HTML desde resultados aprobados, con indicadores, gráficas, definiciones y trazabilidad. Úsalo cuando pidan un tablero o reporte visual de un caso. Para definir los KPI usa metrics; para llevarlo a Power BI, Tableau o Looker, bi-delivery.
---

# dashboard

Archivo: `tablero.json` (G2 en la ruta `bi`, G3 en las demás)

Sirve para cualquier forma de datos: cada bloque señala un resultado. Las reglas visuales y la elección de gráfica están en
el skill `visual-design`. El título, el resumen y los hallazgos salen de `hallazgos.json`; no los repitas aquí.

```
usuario, decision, etiquetas{valor: texto}
bloques[{tipo, titulo, subtitulo, query, where, format, destacar, referencia{param, texto}, ...}]
```

| `tipo` | Campos propios |
|---|---|
| `kpi` | `column`, `comparar{where o column, texto}`, `sentido` (sube o baja) |
| `barras` | `categoria, valor`; `orden: "consulta"` respeta el orden de la consulta |
| `lineas` | `x, y, serie`; `banda: [bajo, alto]` dibuja el intervalo de un pronóstico |
| `apilada` | `categoria, serie, valor` |
| `histograma` | `valor, clases` |
| `dispersion` | `x, y, nombre_x, nombre_y, etiqueta, format_x` |
| `cascada`, `embudo` | `columnas[{column, texto}]` sobre una sola fila; en la cascada, `total: true` en los extremos |
| `calor` | `fila, columnas[{column, texto}]` |
| `tabla` | `columnas[{column, texto, format}]` |

- Hasta 12 bloques: primero los indicadores (cinco como máximo), después el detalle.
- Cada bloque ayuda a la `decision`. Si no cambiaría nada, sobra.
- Un título con cifra usa marcadores y `evidencia`, igual que los hallazgos.
- Los umbrales viven en `parametros` de `metricas.json` y se citan con `referencia`.
