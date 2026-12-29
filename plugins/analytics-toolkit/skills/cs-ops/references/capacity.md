# Capacidad y turnos (WFM)

Cuánta gente hace falta y cómo se usa su tiempo.

## TMO o AHT (tiempo medio de operación, segundos)
- **Cálculo:** `(conversacion + espera + trabajo_posterior) / contactos`. Conversación, retención y trabajo posterior.
- **Ejemplo:** conversacion = 280 000, espera = 30 000, trabajo_posterior = 50 000, contactos = 1 000 → **360**
- **Lectura:** Se usa para dimensionar; bajarlo a la fuerza sube la reapertura.
- **Ojo:** Promediar promedios de agentes distorsiona.

## Carga de trabajo (Erlangs)
- **Cálculo:** `contactos * tmo / intervalo_seg`. Horas de trabajo que llegan por hora de reloj.
- **Ejemplo:** contactos = 100, tmo = 360, intervalo_seg = 3 600 → **10,0**
- **Lectura:** Mínimo teórico de agentes ocupados; hacen falta más para no hacer fila.
- **Ojo:** Usa el volumen del intervalo, no el promedio del día.

## Agentes en línea (Erlang C)
- **Cálculo:** `erlang_agentes(contactos, tmo, intervalo_min, espera_seg, nivel)`. Menor número de agentes que cumple el nivel de servicio objetivo. Lo calcula `staffing`.
- **Ejemplo:** contactos = 100, tmo = 360, intervalo_min = 60, espera_seg = 20, nivel = 0,8 → **14**
- **Lectura:** Para voz y chat de uno a uno.
- **Ojo:** Supone que nadie abandona: tiende a pedir de más. No sirve para correo ni tickets.

## Ocupación
- **Cálculo:** `carga / agentes_en_linea`. Parte del tiempo disponible que se pasa atendiendo.
- **Ejemplo:** carga = 10, agentes_en_linea = 14 → **71,4 %**
- **Lectura:** Muy alta de forma sostenida cansa y sube la rotación; pon un máximo.
- **Ojo:** Los equipos pequeños no pueden tener ocupación alta y buen servicio a la vez.

## Reductores (shrinkage)
- **Cálculo:** `horas_no_disponibles / horas_pagadas`. Descansos, formación, reuniones, ausencias y vacaciones.
- **Ejemplo:** horas_no_disponibles = 576, horas_pagadas = 1 920 → **30,0 %**
- **Lectura:** Mídelo; no hay un valor universal.
- **Ojo:** Olvidarlo deja turnos cortos.

## Agentes a programar
- **Cálculo:** `ceil(agentes_en_linea / (1 - reductores))`. Agentes en línea corregidos por reductores.
- **Ejemplo:** agentes_en_linea = 14, reductores = 0,3 → **20**
- **Lectura:** Es lo que se agenda por intervalo.
- **Ojo:** Multiplicar por uno más reductores se queda corto.

## Error de pronóstico (WAPE)
- **Cálculo:** `sum(abs(r - p) for r, p in zip(real, pronostico)) / sum(real)`. Suma de errores absolutos sobre el volumen real.
- **Ejemplo:** real = [100; 120; 80], pronostico = [110; 105; 85] → **10,0 %**
- **Lectura:** Menos es mejor; compáralo con repetir la semana anterior.
- **Ojo:** El error del día esconde el error por intervalo.

## Adherencia al turno
- **Cálculo:** `minutos_en_estado_planeado / minutos_planeados`. Tiempo en que el agente hizo lo que el horario decía, cuando lo decía.
- **Ejemplo:** minutos_en_estado_planeado = 432, minutos_planeados = 480 → **90,0 %**
- **Lectura:** Protege el plan; no mide productividad.
- **Ojo:** Exigir 100 % castiga atender bien un caso largo.
