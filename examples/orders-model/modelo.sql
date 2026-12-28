-- Diseño generado desde modelo.json. No se ejecuta desde el toolkit: lo despliega el equipo dueño de la base.

-- Grano: versión de cliente
CREATE TABLE dim_cliente (
  cliente_version VARCHAR(255) NOT NULL,
  cliente_id VARCHAR(255),
  ciudad VARCHAR(255),
  segmento VARCHAR(255),
  valido_desde DATE,
  valido_hasta DATE,
  PRIMARY KEY (cliente_version)
);

-- Grano: producto
CREATE TABLE dim_producto (
  producto_id VARCHAR(255) NOT NULL,
  producto VARCHAR(255),
  categoria VARCHAR(255),
  PRIMARY KEY (producto_id)
);

-- Grano: día
CREATE TABLE dim_fecha (
  fecha DATE NOT NULL,
  mes VARCHAR(255),
  trimestre VARCHAR(255),
  PRIMARY KEY (fecha)
);

-- Grano: línea de pedido
CREATE TABLE hecho_venta (
  venta_id VARCHAR(255) NOT NULL,
  fecha DATE,
  cliente_version VARCHAR(255),
  producto_id VARCHAR(255),
  estado VARCHAR(255),
  unidades BIGINT,
  venta_usd NUMERIC(18,4),
  PRIMARY KEY (venta_id),
  FOREIGN KEY (fecha) REFERENCES dim_fecha (fecha),
  FOREIGN KEY (cliente_version) REFERENCES dim_cliente (cliente_version),
  FOREIGN KEY (producto_id) REFERENCES dim_producto (producto_id)
);
