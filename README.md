# toolkit-analytics

**Un set de herramientas para producir más análisis con menos trabajo repetitivo.** Es un plugin de Claude Code para Data Analyst,
Data Engineer, Business Analyst y Business Intelligence: 17 skills, 6 agentes y 79 métricas documentadas que llevan una pregunta
de negocio hasta el tablero, el one pager o la presentación. El toolkit produce; tú decides en cuatro puntos de control.

![Flujo del toolkit: pedido, entrevista, plan, ejecución, revisión y entregables, con cuatro compuertas que aprueba una persona](docs/assets/flow.svg)

| Compuerta | Apruebas |
|---|---|
| G1 | Pregunta de negocio, alcance y definiciones |
| G2 | Fuentes, plan y consultas |
| G3 | Hallazgos, supuestos y limitaciones |
| G4 | Cualquier envío o publicación externa (el toolkit nunca envía) |

## Rutas por rol

| Ruta | Úsala para | Entrega | Ejemplos resueltos |
|---|---|---|---|
| `data-analyst` | Explicar qué pasó, medir un efecto, pronosticar | Hallazgos, tablero, one pager, presentación | `growth-funnel`, `support-staffing`, `budget-variance` |
| `data-engineer` | Modelar, unir y validar datos | Modelo probado, documento y DDL | `orders-model` |
| `business-analyst` | Definir el problema, comparar opciones, escribir requisitos | Árbol, caso de negocio, recomendación | `refund-process` |
| `bi` | Medir de forma recurrente | Modelo semántico, tablero, especificación, Excel | `support-service` |

Un caso puede combinar rutas. Los resultados están en [`examples/`](examples/); todos usan **datos sintéticos** con semilla fija.

## Qué hace distinto

- **Un solo siguiente paso.** `tk next` lo deduce de los archivos: el orden no depende de la memoria del modelo.
- **Un responsable por archivo.** Cada archivo lo escribe un solo agent y lo explica un solo skill. Una prueba lo comprueba.
- **Aprobaciones con huella.** Si cambia algo aprobado, la compuerta vence.
- **Sin cifras escritas a mano.** Se ligan a una celda de un resultado. La revisión repite el plan y compara.
- **Freno al sobreajuste.** Los análisis se declaran antes de ver resultados. Un modelo que no supera una referencia simple no
  llega a hallazgos ni gráficas.
- **Solo lectura.** Las bases se leen con límites y confirmación; las credenciales nunca pasan por el toolkit.

## Instalación

Necesitas Claude Code y Python 3.8 o superior. No hay más dependencias. En una sesión de Claude Code en terminal:

```
/plugin install analytics-toolkit --marketplace felipe-tranchita/toolkit-analytics
```

Mientras el repositorio sea privado, tu cuenta de GitHub necesita acceso. Con una copia local:

```
/plugin marketplace add /ruta/a/toolkit-analytics
/plugin install analytics-toolkit@toolkit-analytics
```

Abre una sesión nueva para que carguen los skills y hooks.

## Primeros pasos

1. Abre Claude Code en una carpeta vacía y di **«Configura mi toolkit»**. Revisa Python, genera un tablero de ejemplo con
   aprobaciones simuladas y crea tus carpetas privadas.
2. Describe tu pregunta de negocio. Claude elige la ruta y te entrevista.
3. Copia tus datos (CSV o Excel) o declara una conexión, y aprueba cada compuerta cuando te la pida.
4. Recibe el paquete en `entregas/<proyecto>/<fecha>_<nombre>/`, con una ficha de fuentes y aprobaciones.

## Tus datos se quedan en tu equipo

- `casos/`, `entregas/` y `referencias/` se crean con un `.gitignore` propio que ignora todo su contenido, incluso dentro de otro
  repositorio. El toolkit no modifica tu `.gitignore`.
- `doctor`, `status` y `package` preguntan a git qué ve y avisan si algo privado ya estaba en un repositorio.
- El hook pide confirmación ante `git add -f`, `git push` y otros envíos.
- **Claude sí lee** lo que necesita para trabajar: perfiles, muestras de filas y resultados. No uses datos que no puedas compartir con
  ese servicio. Una carpeta sincronizada (iCloud, Drive, Dropbox) también saca copias de tu equipo.

## Contenido

| Pieza | Qué hay |
|---|---|
| Entrada | `setup`, `start`, `intake` |
| Pensar | `problem-solving`, `requirements` |
| Preparar | `data-quality`, `data-modeling`, `sql-python` |
| Analizar | `metrics`, `statistics`; dominios `marketing`, `cs-ops`, `finance` |
| Comunicar | `storytelling`, `visual-design`, `dashboard`, `bi-delivery` |
| Agents | `business-analyst`, `data-engineer`, `analyst`, `bi-developer`, `storyteller`, `reviewer` |
| Reglas y hooks | Seis reglas; los hooks confirman compuertas y frenan escrituras, borrados y publicaciones |
| CLI | `scripts/tk.py`: cálculo, revisión y dibujo deterministas |

## Límites

- PostgreSQL y BigQuery se probaron con programas simulados, no contra un servicio real. SQLite, sí. Otros motores: exporta CSV.
- El toolkit diseña modelos y tableros; no despliega, no crea archivos `.pbix` o `.twb` ni envía mensajes.
- La presentación es HTML que se imprime a PDF. No genera PowerPoint.
- El hook es una red de seguridad por patrones, no un aislamiento. Usa un usuario de solo lectura en tus bases.
- Los bloqueos solo actúan en carpetas con la marca `.analytics-toolkit`.
- Las compuertas estadísticas reducen los falsos hallazgos, no los eliminan.
- Las pruebas corren en Linux, macOS y Windows, con Python 3.8 y 3.14. El uso con Claude Code solo se ha ensayado en macOS.

## Licencia

[MIT](LICENSE): puedes usarlo y modificarlo conservando el aviso de autoría.

## Desarrollo

```bash
python3 tests/run_all.py
```

GitHub las repite en cada solicitud y en `main`. Si cambias un ejemplo o el dibujo: `python3 tests/build_examples.py`.

Documentos: [SPEC](docs/SPEC.md) · [Plan](docs/PLAN.md) · [Decisiones](docs/decisiones.md) · [Catálogo de métricas](docs/metricas.md) · [Fuentes](docs/fuentes.md) · [Guion de demo](docs/demo.md)
