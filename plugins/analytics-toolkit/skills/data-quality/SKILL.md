---
name: data-quality
description: Perfila datos, limpia con reglas declaradas y define pruebas de calidad y conciliación. Úsalo al recibir un CSV o una fuente nueva, o cuando pidan revisar duplicados, nulos, formatos o si dos totales cuadran. Para diseñar tablas usa data-modeling.
---

# data-quality

Archivos: `limpieza.json`, `calidad.json` (se aprueban en G2)

1. `tk profile` y lee `perfil.md`. Busca duplicados, variantes de una categoría, nulos, fechas imposibles, cuentas de prueba y
   rangos raros.
2. Mide los faltantes antes de tocarlos: cuántos son y si se concentran en un grupo. Excluirlos sin decirlo sesga el resultado.
3. Una regla por problema, con su motivo. Lo que no se pueda corregir se declara como limitación; no inventes el dato.
4. `tk run` aplica las reglas a una copia, deja `bitacora_limpieza.md` y evalúa las pruebas.

## `limpieza.json`

`{"tables": {tabla: reglas}}`: `normalize` {columna: {variante: valor}}, `fill` {columna: valor}, `dedupe_on` [columnas],
`drop_if` [{column, equals, reason}], `drop_if_before` [{column, before, reason}]. Si no hay nada que limpiar, `{"tables": {}}`.

## `calidad.json`

`{"pruebas": [{id, tipo, tabla, ...}]}`. `tabla` es una tabla limpia o el nombre de una consulta. Con `gravedad: "aviso"` no bloquea.

| `tipo` | Campos | Comprueba |
|---|---|---|
| `unico`, `no_nulo` | `columnas` | Llave sin repetir; sin vacíos |
| `valores`, `rango` | `columna, permitidos` / `columna, minimo, maximo` | Dominio válido |
| `referencia` | `columna, a_tabla, a_columna` | Cada valor existe en la otra tabla |
| `frescura` | `columna, fecha_corte, dias_max` | Datos recientes |
| `decreciente` | `columnas` | Cada etapa es menor o igual que la anterior |
| `suma_igual` | `columna, a_tabla, a_columna` | Dos totales cuadran |
| `recalculo` | `columna, origen, operacion, campo, donde` | El total de una consulta coincide con contarlo aparte |

Incluye al menos una conciliación (`recalculo` o `suma_igual`) por total que se vaya a publicar.
