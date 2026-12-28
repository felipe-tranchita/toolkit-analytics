---
name: data-modeling
description: Diseña tablas de hechos y dimensiones, llaves, historia y carga repetible de un pipeline. Úsalo cuando pidan un modelo de datos, esquema estrella, data mart, ETL o ELT. Para limpiar y probar datos usa data-quality; para métricas en una herramienta de BI, bi-delivery.
---

# data-modeling

Archivo: `modelo.json` (se aprueba en G2). Genera el documento del modelo y `modelo.sql`. El toolkit diseña y prueba con una
copia de los datos; no crea tablas en ninguna base ni despliega.

1. **Proceso y grano.** Qué evento se mide y qué representa una fila. Si no se dice en una frase, hay dos hechos distintos.
2. **Hechos.** Medidas aditivas con ese grano. Las tasas se calculan después, no se guardan.
3. **Dimensiones.** Quién, qué, dónde y cuándo. Una sola versión compartida entre hechos.
4. **Historia.** `sobrescribe` si solo importa el valor actual; `versiona` si un reporte pasado debe conservar el valor de su
   momento. Al versionar, cada versión tiene su llave y sus fechas `valido_desde` (incluida) y `valido_hasta` (sin incluir).
5. **Sin pareja.** Un hecho sin dimensión apunta a una fila «sin ficha»; nunca se pierde en un `JOIN`.
6. **Carga.** Repetirla no duplica filas: se borra y se inserta el rango en una transacción, o se actualiza por llave.

## `modelo.json`

```
tablas[{nombre, tipo: hecho|dimension, consulta, grano, llave[], historia, columnas[{nombre, tipo, descripcion}]}]
relaciones[{de: "hecho.columna", a: "dimension.llave", cardinalidad: muchos_a_uno|uno_a_uno}]
pipeline{frecuencia, incremental_por, reproceso, responsable}
```

`tipo` de columna: entero, decimal, texto, fecha, fecha_hora, booleano. `historia` de un hecho: «no aplica».
Cada tabla tiene su consulta en `consultas/` (skill `sql-python`), que la construye con datos reales.

`tk check` exige en `calidad.json` llave única y sin vacíos por tabla, referencia por relación y una conciliación con la fuente.
Ejemplo completo: `tk init --case <caso> --example orders-model`.
