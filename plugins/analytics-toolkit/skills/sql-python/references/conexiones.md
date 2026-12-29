# Leer de una base de datos

`tk extract` copia lo necesario a `datos/raw/` y el resto del caso trabaja sobre esa copia. Así el resultado se puede repetir y la
fuente se consulta una vez.

1. Escribe `fuentes.json` y un `extracciones/<tabla>.sql` por tabla, en el dialecto de la fuente.
2. `tk extract` muestra qué leería, sin conectarse. La persona lo revisa.
3. Con su sí y G1 aprobada, `tk extract --run`. Un crudo existente no se reemplaza.

```json
{"conexiones": {"ventas": {"motor": "postgresql", "servicio": "ventas_lectura", "maximo_filas": 200000, "segundos": 120}},
 "extracciones": {"orders": "ventas"}}
```

| `motor` | Campo | Requiere | Protección |
|---|---|---|---|
| `sqlite` | `archivo` | Nada | Archivo abierto en solo lectura |
| `postgresql` | `servicio` | `psql` y un servicio en `~/.pg_service.conf` | Transacción de solo lectura y tiempo límite |
| `bigquery` | `proyecto`, `maximo_gb` (1 si falta) | `bq` con la sesión de la persona | Simulacro de costo antes y tope de bytes facturados |

**BigQuery en Windows, Databricks, Snowflake y otros:** la persona exporta el CSV desde su herramienta. Guarda el SQL usado junto al caso.

## Reglas

- **Credenciales:** nunca en el chat, en `fuentes.json` ni en un comando. Las guarda la herramienta de la fuente (`~/.pgpass`, inicio
  de sesión de `bq`). Si alguien pega una, pide que la cambie.
- Pide un usuario de solo lectura. La protección del toolkit es la segunda barrera, no la primera.
- Trae solo columnas y periodo necesarios. Nada de nombres, correos o documentos: cuenta o agrega en la fuente.
- Prefiere una réplica a la base que atiende clientes.
