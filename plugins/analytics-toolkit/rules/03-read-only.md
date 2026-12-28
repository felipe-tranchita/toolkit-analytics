# Solo lectura por defecto
- Sobre cualquier fuente solo se ejecutan consultas de lectura. Nunca DROP, DELETE, TRUNCATE, UPDATE, INSERT, ALTER, GRANT.
- Los datos crudos no se modifican: la limpieza escribe copias y deja bitácora.
