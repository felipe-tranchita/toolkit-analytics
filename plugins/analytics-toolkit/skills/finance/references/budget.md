# Presupuesto contra real

Cuánto se desvió, hacia dónde y por qué parte.

## Variación
- **Cálculo:** `real - presupuesto`. Mismo periodo, moneda y criterio contable en ambos.
- **Ejemplo:** real = 920 000, presupuesto = 1 000 000 → **-US$ 80.000**
- **Lectura:** En ingresos, negativo es desfavorable; en costos, al revés.
- **Ojo:** Un desfase de fechas parece un desvío de negocio.

## Variación porcentual
- **Cálculo:** `(real - presupuesto) / presupuesto`. Variación sobre el presupuesto.
- **Ejemplo:** real = 920 000, presupuesto = 1 000 000 → **-8,0 %**
- **Lectura:** Fija antes desde qué tamaño merece explicación.
- **Ojo:** Sobre presupuestos cercanos a cero no tiene sentido.

## Cumplimiento
- **Cálculo:** `real / presupuesto`. Real como parte de la meta.
- **Ejemplo:** real = 920 000, presupuesto = 1 000 000 → **92,0 %**
- **Lectura:** Para metas de venta; en costos, menos de 100 % es ahorro.
- **Ojo:** Cumplir una meta mal puesta no dice nada.

## Efecto precio
- **Cálculo:** `(precio_real - precio_presupuesto) * unidades_reales`. Cuánto explica haber cobrado distinto, con las unidades reales.
- **Ejemplo:** precio_presupuesto = 50, precio_real = 48, unidades_reales = 1 100 → **-US$ 2.200**
- **Lectura:** Negativo: descuentos o precios por debajo.
- **Ojo:** Cambios de plan dentro de una línea aparecen como precio.

## Efecto volumen
- **Cálculo:** `(unidades_reales - unidades_presupuesto) * precio_medio_presupuesto`. Cambio en unidades totales, valorado al precio medio presupuestado.
- **Ejemplo:** unidades_reales = 1 100, unidades_presupuesto = 1 000, precio_medio_presupuesto = 50 → **US$ 5.000**
- **Lectura:** Separa vender más o menos de vender distinto.
- **Ojo:** Solo suma unidades comparables.

## Efecto mezcla
- **Cálculo:** `(unidades_reales_linea - unidades_reales_totales * peso_presupuestado) * precio_presupuesto_linea`. Por línea: unidades reales menos las que tocaban con el peso presupuestado. Se suman todas las líneas.
- **Ejemplo:** unidades_reales_linea = 300, unidades_reales_totales = 1 100, peso_presupuestado = 0,4, precio_presupuesto_linea = 80 → **-US$ 11.200**
- **Lectura:** Negativo: se vendió relativamente más de lo barato. Precio, volumen y mezcla suman la variación exacta.
- **Ojo:** Si no suma, hay un error o falta una línea.
