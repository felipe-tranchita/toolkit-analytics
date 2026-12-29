---
name: marketing
description: Analítica de marketing y Growth - embudo, canales, campañas, cohortes, CAC, LTV y payback. Úsalo en casos de adquisición, conversión, activación o reparto de presupuesto de medios. Para soporte y salud de clientes usa cs-ops; para presupuesto contra real, finance.
---

# marketing

Conocimiento de dominio: no escribe archivos. Aporta definiciones a `metrics` y métodos a `statistics`.

## Fichas por categoría

Abre solo la ficha que necesites.

| Categoría | Ficha |
|---|---|
| Crecimiento de ingresos: MRR, ARR, MRR neto nuevo, MoM, YoY | `references/revenue.md` |
| Adquisición: CAC, conversión, CTR, CPL, carrito | `references/acquisition.md` |
| Activación: tasa de activación, tiempo al primer valor | `references/activation.md` |
| Retención: cohortes, churn, NRR, GRR, recompra | `references/retention.md` |
| Eficiencia: LTV, LTV:CAC, payback, contribución, burn multiple | `references/efficiency.md` |

## Definiciones de partida

| Métrica | Se define con | Trampa |
|---|---|---|
| Conversión por etapa | Ventana de días desde la etapa anterior | Comparar cohortes que aún no completan la ventana |
| CAC | Qué gasto incluye y qué clientes cuenta | Mezclar orgánico y pago sin decirlo |
| LTV | Margen, churn y tope de meses | Churn de pocos meses proyectado a años |
| Payback | CAC sobre margen mensual | Usar ingreso en vez de margen |
| Atribución | Un toque o varios, y ventana | Sumar conversiones que dos plataformas se atribuyen |

## Orden de análisis

1. Embudo por canal: dónde se pierde más.
2. Cambio en el tiempo: qué canal o campaña se movió y desde cuándo. `mix_effect` separa si cambió la tasa o el peso de cada canal.
3. Economía por cliente: CAC, LTV y payback.
4. Retención por cohorte, solo con ventanas completas.
5. Recomendación con la prueba que la confirmaría (`ab_test`).

Suma numeradores y denominadores; no promedies tasas. El retorno promedio no se mantiene al escalar un canal.

Ejemplo: `growth-funnel`.
