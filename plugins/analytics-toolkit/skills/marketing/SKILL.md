---
name: marketing
description: Analítica de marketing y Growth - embudo, canales, campañas, cohortes y unit economics (CAC, LTV, payback). Úsalo para preguntas de adquisición, conversión, activación, retención o reparto de presupuesto.
---

# marketing

## Preguntas que conviene resolver con la persona
Decisión a tomar, periodo y cohortes, atribución, ventanas de activación y pago, qué entra en el CAC.

## Orden de análisis
1. Embudo por canal: dónde se pierde más (registro, activación, pago).
2. Cambio en el tiempo: qué canal o campaña se movió y desde cuándo.
3. Unit economics: CAC, ARPA, churn, LTV, payback, LTV/CAC.
4. Cohortes: retención, solo con ventanas completas.
5. Recomendación con la prueba que la confirmaría.

## Trampas
Comparar cohortes inmaduras; promediar tasas en vez de sumar numeradores; CAC sin decir qué gasto incluye;
LTV con churn de pocos meses; asumir que el retorno promedio se mantiene al escalar.

## Caso de ejemplo
`${CLAUDE_PLUGIN_ROOT}/examples/growth-funnel/` (SaaS para pymes, datos sintéticos con semilla 42).
El flujo completo con compuertas está en el skill `start`.
