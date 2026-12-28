# Diagramas

Un archivo `diagramas/<nombre>.json` por diagrama. Siempre: `tipo`, `titulo` (el mensaje) y `descripcion` (para lector de pantalla).

| `tipo` | Úsalo para | Campos |
|---|---|---|
| `arquitectura` | Capas y sistemas | `grupos[]`, `nodos[{id, texto, grupo, destacar}]`, `conexiones[{de, a}]` |
| `flujo` | Secuencia con decisiones | `nodos[{id, texto, inicio, destacar}]`, `conexiones[{de, a, texto}]` |
| `proceso` | Quién hace cada paso | `carriles[]`, `pasos[{id, texto, carril, destacar}]`, `conexiones[]` |
| `arbol` | Descomponer | `raiz{texto, hijos[]}` |
| `decision` | Opciones con probabilidad | `raiz` con `opciones` y `azar` (formato en `problem-solving`), `unidad` |
| `matriz` | Priorizar en dos ejes | `eje_x`, `eje_y`, `cuadrantes[4]` (de izquierda a derecha y de arriba abajo), `puntos[{texto, x, y}]` de 0 a 1 |
| `hoja_de_ruta` | Plan en el tiempo | `periodos[]`, `carriles[{nombre, barras[{texto, desde, hasta}]}]` |

Una cascada o un embudo son gráficas con datos: van en el tablero o en la historia, no aquí.

- Un mensaje por diagrama y hasta 12 elementos. Si no cabe, haz vista general y detalle.
- Textos de dos a cinco palabras. Escribe los nodos en el orden en que se leen.
- Resalta uno o dos nodos: los que explican el título.
- Si el código avisa que una línea pasa sobre una caja, reordena los nodos o quita conexiones que no aportan.
- El SVG escala sin perder calidad. Si el destino no lo admite, exporta a PNG al doble de tamaño desde el navegador.
