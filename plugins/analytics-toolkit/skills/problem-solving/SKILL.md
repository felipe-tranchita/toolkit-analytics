---
name: problem-solving
description: Estructura un problema de negocio antes de buscar datos - árbol de hipótesis, MECE, 5 porqués, Pareto, priorización, árbol de decisión, caso de negocio y plan. Úsalo cuando el problema esté sin definir, haya que buscar la causa, comparar opciones o priorizar. Para escribir requisitos o procesos usa requirements; para dar forma al mensaje final, storytelling.
---

# problem-solving

Archivos: `arbol.json`, `caso_negocio.json`, `recomendacion.md`

Secuencia: definir el problema, dividirlo, priorizar ramas, probar hipótesis, comparar opciones, recomendar. Usa solo la
técnica que habilita la decisión y lee solo su ficha:

| Necesidad | Técnica | Ficha |
|---|---|---|
| Dividir el problema | Árbol de hipótesis con MECE | `references/estructura.md` |
| Buscar la causa | 5 porqués, Pareto | `references/causa.md` |
| Elegir u ordenar | Impacto y esfuerzo, Eisenhower, árbol de decisión, caso de negocio, plan | `references/decision.md` |

## `arbol.json` (se aprueba en G2)

`problema`, `ramas[{nombre, hipotesis[{texto, evidencia, fuente, prioridad}]}]`, `fuera_de_alcance[]`. De dos a cinco ramas.
`evidencia` dice qué dato confirmaría o descartaría la hipótesis; `prioridad` es alta, media o baja.

## `caso_negocio.json` (opcional, se aprueba en G2)

`horizonte_meses`, `tasa_descuento_anual`, `escenarios{pesimista, base, optimista: {beneficio, costo}}` (multiplicadores) y dos
o más `opciones[{id, nombre, inversion, costo_mensual, beneficio_mensual, mes_inicio_beneficio}]`. Cada monto es
`{valor, fuente}` o `{valor, supuesto}`. Opcionales: `arbol_decision` y `sensibilidad` (por ejemplo
0.2: mueve cada monto 20 % y dice cuáles cambian la decisión). Se compara contra seguir igual, que vale cero.

`tk run` calcula `resultados/caso_negocio.json`: valor presente, retorno, meses de recuperación y beneficio mínimo.

## `recomendacion.md` (se aprueba en G3)

Respuesta primero. Exige `## Evidencia`, `## Supuestos` y `## Limitaciones`. Las cifras calculadas se escriben como
`{caso_negocio:<opcion>_<escenario>.<columna>|<formato>}` para que no se desvíen del cálculo.
