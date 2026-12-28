# Bitácora de limpieza

Los archivos de `datos/raw` no se modifican.

## leads

| regla | filas afectadas |
|---|---|
| filas de entrada | 7255 |
| normalizar `channel` | 265 |
| rellenar `company_size` vacío con `sin_dato` | 229 |
| eliminar duplicados por lead_id | 107 |
| excluir: cuentas de prueba | 23 |
| excluir: pago con fecha anterior al registro | 5 |
| filas de salida | 7120 |

## spend

| regla | filas afectadas |
|---|---|
| filas de entrada | 45 |
| filas de salida | 45 |
