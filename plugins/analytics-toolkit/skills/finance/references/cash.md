# Caja y capital de trabajo

La utilidad no paga cuentas: estas cifras miran el efectivo.

## Flujo de caja libre
- **Cálculo:** `flujo_operativo - inversion_en_activos`. Caja de la operación menos inversión en activos.
- **Ejemplo:** flujo_operativo = 90 000, inversion_en_activos = 35 000 → **US$ 55.000**
- **Lectura:** Lo disponible para deuda, dividendos o crecimiento.
- **Ojo:** Aplazar pagos lo mejora solo por un tiempo.

## Burn neto mensual
- **Cálculo:** `salidas - entradas`. Caja que sale menos caja que entra en el mes, sin contar financiación.
- **Ejemplo:** salidas = 180 000, entradas = 130 000 → **US$ 50.000**
- **Lectura:** Cuánto se consume la reserva cada mes.
- **Ojo:** Un cobro anual grande lo esconde: usa varios meses.

## Runway (meses de caja)
- **Cálculo:** `caja / burn_neto`. Caja disponible sobre burn neto promedio.
- **Ejemplo:** caja = 600 000, burn_neto = 50 000 → **12,0 meses**
- **Lectura:** Tiempo para lograr equilibrio o conseguir fondos.
- **Ojo:** Supone que el burn no cambia.

## DSO (días de cobro)
- **Cálculo:** `cuentas_por_cobrar / ventas_a_credito * dias`. Saldo por cobrar sobre ventas a crédito del periodo.
- **Ejemplo:** cuentas_por_cobrar = 45 000, ventas_a_credito = 90 000, dias = 90 → **45,0**
- **Lectura:** Compáralo con el plazo pactado.
- **Ojo:** Las ventas concentradas al cierre lo inflan.

## DPO (días de pago)
- **Cálculo:** `cuentas_por_pagar / compras_a_credito * dias`. Saldo por pagar sobre compras a crédito.
- **Ejemplo:** cuentas_por_pagar = 30 000, compras_a_credito = 90 000, dias = 90 → **30,0**
- **Lectura:** Más días ayudan a la caja mientras no dañen al proveedor.
- **Ojo:** Subirlo por atraso no es eficiencia.

## Capital de trabajo
- **Cálculo:** `activo_corriente - pasivo_corriente`. Lo que se cobra o usa en un año menos lo que se paga en un año.
- **Ejemplo:** activo_corriente = 220 000, pasivo_corriente = 150 000 → **US$ 70.000**
- **Lectura:** Positivo: hay con qué cubrir el corto plazo.
- **Ojo:** Cartera incobrable o inventario viejo lo maquillan.
