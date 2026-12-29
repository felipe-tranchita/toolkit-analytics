# Customer Success

Salud de las cuentas. La retención de ingreso (NRR y GRR) se define en marketing.

## Tasa de renovación
- **Cálculo:** `renovadas / por_renovar`. Contratos que vencían en el periodo y se renovaron.
- **Ejemplo:** por_renovar = 80, renovadas = 68 → **85,0 %**
- **Lectura:** Para contratos con fecha; en mensual usa churn.
- **Ojo:** Las renovaciones tempranas van en su periodo de vencimiento.

## Cuentas en riesgo
- **Cálculo:** `cuentas_en_riesgo / cuentas_activas`. Cuentas que cumplen la señal acordada: caída de uso, tickets sin resolver, pago atrasado.
- **Ejemplo:** cuentas_en_riesgo = 45, cuentas_activas = 600 → **7,5 %**
- **Lectura:** Revisa si la señal anticipa bajas reales.
- **Ojo:** Una señal que nadie atiende no sirve.

## Puntaje de salud
- **Cálculo:** `sum(p * v for p, v in zip(pesos, valores))`. Promedio ponderado de señales en escala de 0 a 100, con pesos que suman uno.
- **Ejemplo:** pesos = [0,5; 0,3; 0,2], valores = [80; 60; 100] → **78**
- **Lectura:** Valídalo contra quién se fue: si los sanos también se van, cámbialo.
- **Ojo:** Pesos elegidos a ojo dan falsa precisión.

## Tiempo de puesta en marcha (mediana, días)
- **Cálculo:** `median(dias)`. Desde la firma o el pago hasta el primer uso completo.
- **Ejemplo:** dias = [7; 9; 12; 20; 45] → **12,0**
- **Lectura:** Cuanto antes llega el valor, menos bajas tempranas.
- **Ojo:** Las cuentas que nunca terminan quedan fuera: cuéntalas aparte.

## Cuentas por gestor
- **Cálculo:** `cuentas / gestores`. Cuentas activas por persona de Customer Success.
- **Ejemplo:** cuentas = 600, gestores = 8 → **75**
- **Lectura:** Depende del segmento y del nivel de atención.
- **Ojo:** Comparar segmentos distintos lleva a mal dimensionar.
