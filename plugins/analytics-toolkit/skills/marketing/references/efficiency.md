# Eficiencia

Dice si el crecimiento vale lo que cuesta. Recortar gasto puede maquillarla por un trimestre.

## LTV (valor de vida del cliente)
- **Cálculo:** `arpa * margen_bruto / churn_mensual`. Margen mensual por cliente sobre churn mensual, con tope de meses declarado.
- **Ejemplo:** arpa = 40, margen_bruto = 0,8, churn_mensual = 0,04 → **US$ 800**
- **Lectura:** Es una proyección: muestra el supuesto de churn al lado.
- **Ojo:** Usar ingreso en vez de margen lo infla.

## LTV:CAC
- **Cálculo:** `ltv / cac`. LTV y CAC del mismo segmento o canal.
- **Ejemplo:** ltv = 800, cac = 250 → **3,2×**
- **Lectura:** Referencia orientativa sin fuente primaria: cerca de 3 es sano; bajo 1 pierde dinero; muy por encima de 5 puede haber espacio para invertir más.
- **Ojo:** Hereda todos los supuestos del LTV.

## Payback del CAC (meses)
- **Cálculo:** `cac / (arpa * margen_bruto)`. Meses de margen que recuperan lo gastado en un cliente.
- **Ejemplo:** cac = 250, arpa = 40, margen_bruto = 0,8 → **7,8 meses**
- **Lectura:** Menos es mejor. Referencia orientativa: menos de 12 meses; más de 18 aprieta la caja.
- **Ojo:** Ignora que parte de los clientes se va antes de cumplirlo.

## Margen de contribución por cliente
- **Cálculo:** `arpa - costos_variables`. Ingreso menos lo que cuesta atender a un cliente más: infraestructura, pasarela, soporte variable.
- **Ejemplo:** arpa = 40, costos_variables = 11 → **US$ 29**
- **Lectura:** Es lo que cada cliente deja para pagar adquisición y costos fijos.
- **Ojo:** No restes aquí costos fijos.

## Burn multiple
- **Cálculo:** `burn_neto / arr_neto_nuevo`. Caja quemada sobre ARR neto nuevo del mismo periodo.
- **Ejemplo:** burn_neto = 600 000, arr_neto_nuevo = 400 000 → **1,5×**
- **Lectura:** Menos es mejor. Escala de David Sacks (2020): bajo 1 excelente, de 1 a 1,5 muy bueno, de 1,5 a 2 bueno, de 2 a 3 dudoso, sobre 3 malo.
- **Ojo:** No aplica si la empresa no quema caja o el ARR neto es negativo.

## Magic number (eficiencia comercial)
- **Cálculo:** `(ingreso_trim - ingreso_trim_anterior) * 4 / gasto_comercial_anterior`. Ingreso recurrente trimestral anualizado que agregó el gasto de ventas y marketing del trimestre previo.
- **Ejemplo:** ingreso_trim = 330 000, ingreso_trim_anterior = 300 000, gasto_comercial_anterior = 150 000 → **0,80**
- **Lectura:** Cerca de 1, el gasto se recupera en un año de ingreso.
- **Ojo:** No descuenta margen y supone un desfase de un trimestre.

## ROAS (retorno del gasto publicitario)
- **Cálculo:** `ingreso_atribuido / gasto_publicidad`. Ingreso atribuido a anuncios sobre su gasto, con ventana y modelo de atribución.
- **Ejemplo:** ingreso_atribuido = 9 000, gasto_publicidad = 3 000 → **3,0×**
- **Lectura:** Para optimizar campañas; en suscripción, decide con LTV y payback.
- **Ojo:** Dos plataformas pueden atribuirse la misma venta.
