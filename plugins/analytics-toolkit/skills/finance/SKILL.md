---
name: finance
description: Analítica financiera - presupuesto contra real, variación por precio, volumen y mezcla, margen, flujo y unidades económicas de un producto. Úsalo para explicar desvíos o resultados financieros. Para comparar opciones de inversión usa problem-solving. No da asesoría contable, fiscal ni de inversión.
---

# finance

Conocimiento de dominio: no escribe archivos. Aporta definiciones a `metrics` y métodos a `statistics`.

## Antes de calcular

Acuerda moneda y tipo de cambio, criterio de caja o devengo, con o sin impuestos, y si el periodo está cerrado. Presupuesto y real
deben usar la misma regla; si no, la diferencia es contable y no de negocio.

## Fichas

Abre solo la ficha que necesites.

| Tema | Ficha |
|---|---|
| Márgenes, EBITDA, punto de equilibrio, regla del 40 | `references/profitability.md` |
| Variación, cumplimiento, precio, volumen y mezcla | `references/budget.md` |
| Flujo de caja, burn, runway, DSO, DPO, capital de trabajo | `references/cash.md` |

## Definiciones de partida

| Métrica | Se define con | Trampa |
|---|---|---|
| Variación | Real menos presupuesto; di si más es mejor | En costos el signo favorable se invierte |
| Margen bruto | Qué costos son directos | Comparar líneas con distinto reparto de costos |
| Margen de contribución | Costos que cambian con cada unidad | Incluir costos fijos |
| Flujo de caja | Fecha de cobro y pago, no de factura | Confundir utilidad con caja |

## Explicar una variación

1. Cuadra el total con la fuente antes de abrirlo (`calidad.json`).
2. `price_volume_mix` por producto o línea. Los tres efectos suman la variación completa: si sobra algo, hay un error.
3. Muestra la `cascada` del presupuesto al real.
4. Revisa si es de un mes o constante. Una diferencia constante suele ser un supuesto del presupuesto, no un suceso.
5. Fija antes qué variación merece explicación, como `parametro`. No expliques todas.

La descomposición dice dónde está la diferencia. El porqué se pregunta o se prueba.

Ejemplo: `budget-variance`.
