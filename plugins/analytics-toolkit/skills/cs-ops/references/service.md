# Nivel de servicio

Qué tan rápido y completo se atiende. Empareja siempre velocidad con calidad.

## Nivel de servicio (SLA)
- **Cálculo:** `atendidas_a_tiempo / ofrecidas`. Contactos atendidos dentro del umbral sobre los que entraron. Define si los abandonos cortos cuentan.
- **Ejemplo:** ofrecidas = 1 000, atendidas_a_tiempo = 820 → **82,0 %**
- **Lectura:** «80/20» (80 % en 20 segundos) es una convención del sector, no una ley: fija la tuya por canal.
- **Ojo:** El promedio del mes esconde las horas malas: míralo por intervalo.

## Velocidad media de respuesta (segundos)
- **Cálculo:** `espera_total / atendidas`. Espera de los contactos atendidos.
- **Ejemplo:** espera_total = 18 000, atendidas = 900 → **20,0**
- **Lectura:** Menos es mejor; léela con el abandono.
- **Ojo:** No incluye a quien colgó antes.

## Primera respuesta (mediana, horas)
- **Cálculo:** `median(horas)`. Desde que entra el caso hasta la primera respuesta humana; di si es horario hábil o corrido.
- **Ejemplo:** horas = [0,2; 0,5; 1; 3; 30] → **1,0**
- **Lectura:** Mira también el percentil 90: ahí está el cliente molesto.
- **Ojo:** Contar el acuse automático la vuelve inútil.

## Tasa de abandono
- **Cálculo:** `abandonadas / ofrecidas`. Contactos que se van antes de ser atendidos.
- **Ejemplo:** ofrecidas = 1 000, abandonadas = 60 → **6,0 %**
- **Lectura:** Sube cuando falta capacidad en ese intervalo.
- **Ojo:** Excluir abandonos muy cortos cambia la cifra: decláralo.

## Resolución en el primer contacto (FCR)
- **Cálculo:** `resueltos_primer_contacto / resueltos`. Casos que no necesitan otro contacto dentro de una ventana de días.
- **Ejemplo:** resueltos = 800, resueltos_primer_contacto = 560 → **70,0 %**
- **Lectura:** Subirla baja volumen, costo y molestia a la vez.
- **Ojo:** Si la marca el agente al cerrar, suele salir inflada.

## Tasa de reapertura
- **Cálculo:** `reabiertos / resueltos`. Casos cerrados que vuelven a abrirse en la ventana.
- **Ejemplo:** resueltos = 800, reabiertos = 48 → **6,0 %**
- **Lectura:** Contrapeso de la velocidad: cerrar rápido y mal la sube.
- **Ojo:** Depende de la regla de cierre.

## Backlog
- **Cálculo:** `abiertos_inicio + entradas - resueltos`. Abiertos al corte. Desglósalos por antigüedad.
- **Ejemplo:** abiertos_inicio = 120, entradas = 900, resueltos = 860 → **160**
- **Lectura:** Si crece varias semanas, entra más de lo que se resuelve.
- **Ojo:** Un total estable puede esconder casos viejos.
