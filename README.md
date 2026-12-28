# toolkit-analytics

Plugin de Claude Code para Data Analyst, Data Engineer, Business Analyst y BI. La IA hace los borradores y una persona
aprueba cada paso que importa.

```
pedido → start → intake → [G1] → data-engineer → [G2] → analyst → reviewer → [G3] → storyteller → [G4]
```

| Compuerta | Apruebas |
|---|---|
| G1 | Pregunta de negocio, alcance y definiciones de métricas |
| G2 | Fuentes, plan, limpieza y consultas |
| G3 | Hallazgos, supuestos y limitaciones |
| G4 | Cualquier envío o publicación externa (el toolkit nunca envía) |

## Rutas por rol

| Ruta | Úsala para | Entrega | Estado |
|---|---|---|---|
| `data-analyst` | Explicar qué pasó y recomendar | Hallazgos y tablero | Completa para embudos |
| `data-engineer` | Modelar y validar datos | Modelo y pruebas | Compuertas y plantillas |
| `business-analyst` | Definir el problema y comparar opciones | Árbol y recomendación | Compuertas y plantillas |
| `bi` | Medir de forma recurrente | Métricas, modelo semántico y tablero | Compuertas y plantillas |

Los skills especializados de las tres últimas llegan en las fases B a D de la [SPEC](docs/SPEC.md).

## Qué hace distinto

- **Entrevista previa.** Sin decisión, periodo, fuentes, permisos y demás campos, G1 no se aprueba.

- **Compuertas en código.** Cada aprobación guarda la huella de los archivos. Si algo cambia, vence.
- **Sin cifras escritas a mano.** Los hallazgos usan marcadores ligados a una celda de un resultado.
- **Revisión automática** antes de G3: definiciones completas, resultados al día, totales conciliados.
- **Solo lectura** y trazabilidad: el tablero muestra consultas, limpieza y quién aprobó qué.

El caso incluido es un embudo de Growth de un SaaS para pymes con **datos sintéticos** (semilla fija).
Mira el resultado en [`examples/growth-funnel/tablero.html`](examples/growth-funnel/tablero.html).

## Instalación

Necesitas Claude Code y Python 3.8 o superior. No hay más dependencias.

En una sesión de Claude Code en terminal, con este repositorio clonado:

```
/plugin marketplace add /ruta/a/toolkit-analytics
/plugin install analytics-toolkit@toolkit-analytics
```

O desde la shell:

```bash
claude plugin marketplace add /ruta/a/toolkit-analytics
```

```bash
claude plugin install analytics-toolkit@toolkit-analytics
```

Reinicia la sesión para que carguen los skills y hooks.

## Primeros pasos

1. Abre Claude Code en una carpeta vacía.
2. Di **«Configura mi toolkit»**. Revisa Python, crea `casos/`, genera un tablero de ejemplo
   (con aprobaciones simuladas y marcado como tal) y ofrece proteger tus datos en el `.gitignore`.
3. Describe tu pregunta, por ejemplo: *«Quiero un tablero de demo: por qué subió el gasto de adquisición en el
   tercer trimestre sin crecer los clientes pagos, para nuestro SaaS para pymes»*.
4. Responde la entrevista y aprueba cada compuerta cuando te la pida.
5. Recibe el paquete en `entregas/<proyecto>/<fecha>_<nombre>/`, con una ficha de fuentes y aprobaciones.

## Contenido

| Pieza | Qué hay |
|---|---|
| Skills | `start`, `intake`, `setup`, `data-quality`, `sql-python`, `metrics`, `statistics`, `dashboard`, `marketing` |
| Agents | `data-engineer`, `analyst`, `reviewer`, `storyteller` |
| Reglas | `plugins/analytics-toolkit/rules/` |
| Hooks | Cargan las reglas, confirman compuertas y frenan escrituras, borrados y publicaciones |
| CLI | `scripts/tk.py`, determinista, solo biblioteca estándar |

## Límites de esta versión

- El tablero está hecho para casos de embudo; otra forma de datos necesita adaptarlo.
- Estadística básica: descriptiva, proporciones y medias. Sin series de tiempo ni regresión.
- El hook es una red de seguridad por patrones, no un aislamiento. Un comando ofuscado puede saltárselo.
  En modos sin confirmación de permisos, revisa `decisiones.md`.
- Las reglas completas y los bloqueos solo actúan en carpetas con la marca `.analytics-toolkit`.
- Probado en macOS con Python 3.9. No probado en Linux ni Windows; en Windows los hooks suponen Git Bash.
- En las rutas de documentos, las cifras del texto las revisan el agent y la persona, no el código.
- Customer Success y WFM, finanzas, comunicación y conectores: fases siguientes ([SPEC](docs/SPEC.md)).

## Desarrollo

```bash
python3 -m unittest discover tests
```

Documentos: [SPEC](docs/SPEC.md) · [Plan](docs/PLAN.md) · [Decisiones](docs/decisiones.md) · [Fuentes](docs/fuentes.md) · [Guion de demo](docs/demo.md)
