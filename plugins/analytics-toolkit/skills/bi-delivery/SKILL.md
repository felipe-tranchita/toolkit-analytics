---
name: bi-delivery
description: Prepara la entrega de un tablero recurrente - modelo semántico, permisos, actualización y especificación para Power BI, Tableau o Looker, o una herramienta interna. Úsalo cuando el tablero se vaya a construir o repetir fuera del caso. Para dibujar el tablero usa dashboard.
---

# bi-delivery

Archivo: `modelo_semantico.json` (se aprueba en G2). Genera la especificación; no crea archivos `.pbix` ni `.twb`.

1. **¿Hace falta?** Confirma quién decide con el tablero, cada cuánto y qué hará distinto. Si es una sola vez, basta el caso.
2. **Métricas.** Se citan por `id` de `metricas.json`; no se redefinen. Para uso recurrente cada una completa su ficha
   (skill `metrics`): sentido, umbral, frecuencia, fuente, contrapeso y tipo.
3. **Relaciones.** De muchos a uno, desde el hecho hacia la dimensión. Una relación de muchos a muchos se resuelve en el modelo
   de datos, no en la herramienta.
4. **Permisos.** Por rol y con el mínimo acceso. Prueba la vista de cada rol antes de publicar.
5. **Actualización.** Frecuencia acorde con la decisión y un responsable que recibe el aviso si falla.
6. **Aceptación.** La persona compara tres cifras del tablero con `resultados.xlsx` del caso aprobado.

```
herramienta: power_bi|tableau|looker|ninguna
entidades[{nombre, tabla, grano, llave}]   relaciones[{de, a, cardinalidad}]   metricas[id]
jerarquias[{nombre, niveles[]}]   permisos[{rol, alcance}]   actualizacion{frecuencia, responsable}
```

Si piden una herramienta interna en vez de un tablero, lee `references/herramientas-internas.md`.
Ejemplo completo: `tk init --case <caso> --example support-service`.
