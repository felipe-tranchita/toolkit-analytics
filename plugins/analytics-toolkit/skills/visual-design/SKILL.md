---
name: visual-design
description: Elige la gráfica correcta, define la marca y crea diagramas ejecutivos en SVG - arquitectura, flujo, proceso, árbol, matriz, hoja de ruta. Úsalo cuando pidan un diagrama, colores o estilo, o duden qué gráfica usar. Para armar el tablero completo usa dashboard; para el relato, storytelling.
---

# visual-design

Archivos: `diagramas/*.json` (G3), `casos/marca.json`

Es la única fuente de reglas visuales del toolkit. Los demás skills la citan; no la repiten.

- **Qué gráfica usar y cómo se compone una página:** `references/graficas.md`.
- **Diagramas:** `references/diagramas.md`. Tú describes nodos y relaciones en un JSON; el código dibuja, valida y rechaza lo
  que no se lee. No escribas coordenadas ni SVG a mano.

## Marca

`casos/marca.json` para todos los casos, o `marca.json` dentro de uno si es distinta. Todo es opcional:
`nombre`, `tipografia`, `colores{fondo, superficie, texto, texto_suave, linea, principal, neutro, positivo, alerta, negativo}` y
`series[]` (hasta tres). El toolkit rechaza una marca sin contraste: 4,5:1 en texto y 3:1 en marcas.

## Reglas de siempre

- El color tiene un significado y lo conserva en todo el entregable: `principal` para lo que importa, `neutro` para lo demás.
- El título dice el hallazgo; el subtítulo, la métrica, la unidad y el periodo.
- Sin 3D, doble eje, velocímetros ni color decorativo. Nada depende solo del color.
- **Abre y mira cada visual antes de entregarlo.** El código comprueba tamaños y choques, no si el mensaje se entiende.
