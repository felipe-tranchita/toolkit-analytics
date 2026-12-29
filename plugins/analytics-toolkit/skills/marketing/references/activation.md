# Activación

El mejor indicador adelantado cuando la retención todavía tarda en verse.

## Tasa de activación
- **Cálculo:** `activados / registrados`. Registros que hacen la acción que prueba el primer valor, dentro de una ventana (por ejemplo, emitir la primera factura).
- **Ejemplo:** registrados = 800, activados = 320 → **40,0 %**
- **Lectura:** Valida el evento: los activados deben retener mejor a 30 y 90 días. Después no lo cambies.
- **Ojo:** Mover el evento a un paso más fácil sube la tasa sin mejorar nada.

## Tiempo al primer valor
- **Cálculo:** `median(dias)`. Días entre el registro y el evento de activación. Usa la mediana y el percentil 90.
- **Ejemplo:** dias = [1; 1; 2; 3; 14] → **2,0**
- **Lectura:** Menos es mejor; una cola larga señala un paso que frena a algunos.
- **Ojo:** Quien nunca llega queda fuera: léelo junto a la tasa de activación.

## Conversión de prueba a pago
- **Cálculo:** `pagan / pruebas`. Pruebas iniciadas que pagan dentro de la ventana. Distingue prueba con y sin tarjeta.
- **Ejemplo:** pruebas = 320, pagan = 80 → **25,0 %**
- **Lectura:** Compárala por cohorte de inicio y por canal.
- **Ojo:** Las pruebas que aún no vencen no van en el denominador.

## Adopción de una función
- **Cálculo:** `usan / activos`. Cuentas activas que usan la función en el periodo.
- **Ejemplo:** activos = 500, usan = 175 → **35,0 %**
- **Lectura:** Muestra si una función aporta; crúzala con retención.
- **Ojo:** Los que la usan pueden ser ya los más comprometidos: no prueba que la función retenga.

## Frecuencia de uso (DAU/MAU)
- **Cálculo:** `dau / mau`. Activos diarios promedio sobre activos del mes, con «activo» definido por una acción de valor.
- **Ejemplo:** dau = 1 200, mau = 4 000 → **30,0 %**
- **Lectura:** Qué es bueno depende de cada cuánto se necesita el producto: facturar no es chatear.
- **Ojo:** Contar un inicio de sesión como uso infla la cifra.
