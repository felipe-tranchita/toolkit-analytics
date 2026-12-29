---
name: cs-ops
description: Métricas y dimensionamiento de soporte y Customer Success - SLA, CSAT, reapertura, backlog, WFM, agentes por turno, retención de cuentas. Úsalo en casos de contact center, tickets, turnos o salud de clientes. Para embudo y adquisición usa marketing.
---

# cs-ops

Conocimiento de dominio: no escribe archivos. Aporta definiciones a `metrics` y métodos a `statistics`.

## Fichas

Abre solo la ficha que necesites.

| Tema | Ficha |
|---|---|
| SLA, respuesta, abandono, FCR, reapertura, backlog | `references/service.md` |
| CSAT, NPS, CES, calidad, tasa de contacto | `references/quality.md` |
| TMO, Erlang C, ocupación, reductores, pronóstico, adherencia | `references/capacity.md` |
| Renovación, riesgo, salud de cuentas, puesta en marcha | `references/accounts.md` |

## Definiciones de partida

| Métrica | Se define con | Trampa |
|---|---|---|
| Primera respuesta a tiempo | Límite, horario hábil o corrido, si cuenta la respuesta automática | Cerrar y reabrir para cumplir |
| Resolución | Mediana y percentil 90, no promedio | Excluir lo que sigue abierto mejora la cifra |
| Reapertura | Ventana de días | Depende de cómo se cierra |
| CSAT, NPS | Escala, notas que cuentan, tasa de respuesta | Pocas respuestas no representan a todos |
| Backlog | Abiertos al corte y su antigüedad | Un total estable puede esconder casos viejos |
| Retención de ingreso | Bruta (sin expansión) y neta (con expansión), por cohorte | Mezclarlas |

Empareja velocidad con calidad: tiempo de respuesta con reapertura o CSAT.

## Cuántos agentes

1. Volumen por intervalo: `forecast` con `estacionalidad: 7` si es diario. Si no es apto, usa el histórico y dilo.
2. `staffing` sobre `detalle_<pronóstico>`: `group_column, volumen, parte_intervalo, duracion_seg, intervalo_min, espera_seg,
   nivel_servicio, reductores, ocupacion_maxima`. Calcula una vez con `pronostico` y otra con `alto`.
3. `reductores` es la parte del tiempo pagado sin atender: descansos, formación, ausencias. Mídelo; no hay un valor universal.

Usa Erlang C: supone llegadas al azar, una sola fila y que nadie abandona, así que tiende a pedir agentes de más. Sirve para voz y
para chat de uno a uno. **No** para correo o tickets: ahí divide carga total entre horas disponibles.

El volumen no se decide solo contratando: revisa antes qué contactos se pueden evitar.

Ejemplos: `support-service` (servicio) y `support-staffing` (turnos).
