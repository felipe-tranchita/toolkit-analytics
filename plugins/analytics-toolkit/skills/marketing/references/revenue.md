# Crecimiento de ingresos

Dice a qué velocidad crece el ingreso recurrente y de dónde viene.

## MRR (ingreso recurrente mensual)
- **Cálculo:** `clientes * arpa`. Suscripciones activas al cierre del mes, los planes anuales divididos entre doce. Sin cobros únicos ni impuestos.
- **Ejemplo:** clientes = 500, arpa = 40 → **US$ 20.000**
- **Lectura:** Es el nivel, no el ritmo: míralo junto a su composición y su crecimiento.
- **Ojo:** Sumar la caja cobrada de un plan anual infla el mes.

## ARR (ingreso recurrente anual)
- **Cálculo:** `mrr * 12`. El MRR del cierre anualizado.
- **Ejemplo:** mrr = 20 000 → **US$ 240.000**
- **Lectura:** Sirve para comparar tamaño y para metas anuales.
- **Ojo:** No es el ingreso del año ni una proyección: supone que nada cambia.

## MRR neto nuevo
- **Cálculo:** `nuevo + expansion - bajas - contraccion`. Cuatro movimientos del mes por cliente: altas, subidas de plan, cancelaciones y bajadas de plan.
- **Ejemplo:** nuevo = 4 200, expansion = 1 800, bajas = 1 500, contraccion = 600 → **US$ 3.900**
- **Lectura:** Positivo: la base crece. Muestra siempre los cuatro componentes.
- **Ojo:** El mismo neto puede salir de mucha venta y mucha baja: un negocio con fuga.

## Crecimiento mensual (MoM)
- **Cálculo:** `(mrr_fin - mrr_inicio) / mrr_inicio`. MRR al cierre contra el cierre del mes anterior.
- **Ejemplo:** mrr_inicio = 20 000, mrr_fin = 21 000 → **5,0 %**
- **Lectura:** Útil en etapas tempranas y para ver cambios rápidos.
- **Ojo:** La estacionalidad y los días hábiles lo mueven sin que cambie el negocio.

## Crecimiento anual (YoY)
- **Cálculo:** `(mrr_hoy - mrr_hace_un_ano) / mrr_hace_un_ano`. Mismo mes del año anterior.
- **Ejemplo:** mrr_hace_un_ano = 15 000, mrr_hoy = 21 000 → **40,0 %**
- **Lectura:** Quita la estacionalidad. Referencia orientativa sin fuente primaria: de 20 a 30 % se ve saludable y más de 50 % destaca; depende de la etapa.
- **Ojo:** Sobre una base muy pequeña cualquier porcentaje parece enorme.

## Crecimiento mensual compuesto (CMGR)
- **Cálculo:** `(mrr_fin / mrr_inicio) ** (1 / meses) - 1`. Ritmo mensual constante que llevaría del inicio al final.
- **Ejemplo:** mrr_inicio = 10 000, mrr_fin = 17 716, meses = 6 → **10,0 %**
- **Lectura:** Compara periodos de distinta duración sin que un mes suelto engañe.
- **Ojo:** Oculta caídas intermedias: acompáñalo de la serie.

## ARPA (ingreso medio por cuenta)
- **Cálculo:** `mrr / cuentas`. Cuentas que pagan, no usuarios ni leads.
- **Ejemplo:** mrr = 20 000, cuentas = 500 → **US$ 40**
- **Lectura:** Si sube, mira si fue precio, plan o que se fueron las cuentas pequeñas.
- **Ojo:** Un promedio esconde dos clientelas distintas: sepáralas por plan o tamaño.
