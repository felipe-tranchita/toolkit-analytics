# Recomendación: empezar por la regla de montos y no automatizar todavía

**Respuesta:** aprobar sin segunda firma los reembolsos de monto bajo y exigir el comprobante en el formulario. En el
escenario base la opción vale {caso_negocio:regla_base.van|usd} en dos años y se recupera en {caso_negocio:regla_base.recuperacion_meses|int} meses.

## Evidencia

- **La espera está en la aprobación y el pago, no en la revisión.** El mapa del proceso muestra dos esperas en Finanzas.
- **La regla resiste el escenario malo.** Con menos beneficio y más costo, su valor es {caso_negocio:regla_pesimista.van|usd}; el de automatizar es {caso_negocio:automatizar_pesimista.van|usd}.
- **El riesgo de retraso pesa.** El valor esperado de la regla es {arbol_decision:Regla de montos.valor_esperado|usd} y el de automatizar, {arbol_decision:Automatizar.valor_esperado|usd}.

## Opciones comparadas

| Opción | Inversión | Valor base | Valor pesimista | Beneficio mínimo para no perder |
|---|---|---|---|---|
| Regla de montos y formulario | {caso_negocio:regla_base.inversion|usd} | {caso_negocio:regla_base.van|usd} | {caso_negocio:regla_pesimista.van|usd} | {caso_negocio:regla_base.beneficio_minimo|pct} |
| Automatizar el flujo | {caso_negocio:automatizar_base.inversion|usd} | {caso_negocio:automatizar_base.van|usd} | {caso_negocio:automatizar_pesimista.van|usd} | {caso_negocio:automatizar_base.beneficio_minimo|pct} |

El valor es la suma de beneficios menos costos, traída a hoy con la tasa del caso. Se compara contra seguir igual, que vale cero.

## Supuestos

- Todos los montos son ficticios y están marcados como supuesto en el caso de negocio.
- Las probabilidades del árbol de decisión son un juicio, no una medición.

## Limitaciones

- La muestra no permite afirmar cuánto tiempo aporta cada espera; hay que medirlo antes del comité.
- No se evaluó el riesgo de más reembolsos indebidos al quitar la segunda firma.

## Qué haría cambiar la decisión

Automatizar gana si el volumen crece lo suficiente para superar su beneficio mínimo o si la regla no se adopta.

## Siguiente paso

Operaciones mide los tiempos por etapa y define el monto límite con Finanzas antes del comité. Riesgo principal: aprobar
sin control; se mitiga con una revisión mensual por muestra.
