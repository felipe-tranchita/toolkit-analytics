---
name: start
description: Punto de entrada de analytics-toolkit. Recibe un pedido de análisis de datos, ingeniería de datos, business analysis o BI, elige la ruta y coordina el caso hasta la entrega. Úsalo al empezar un caso, al retomarlo o si no está claro qué skill usar.
---

# start: del pedido a la entrega

Corre en la conversación principal: solo aquí se piden aprobaciones. `tk` abrevia
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/tk.py"` (en Windows, `python`).

## 1. Caso o modo rápido

**Modo rápido:** para una duda puntual (explicar una fórmula, corregir una consulta) responde directo con el skill que
corresponda, sin caso ni subagentes, con supuestos escritos y sin publicar.

**Caso:** si hay una decisión de negocio detrás. Elige la ruta por lo que se va a entregar, no por el cargo de quien pide:

| Ruta | Cuándo | Entrega |
|---|---|---|
| `data-analyst` | Explicar qué pasó y por qué, comparar, medir un efecto, pronosticar, recomendar con datos | Hallazgos y tablero |
| `data-engineer` | Modelar tablas, unir fuentes, validar calidad, diseñar un pipeline | Modelo probado y su documento |
| `business-analyst` | Problema sin definir, requisitos, procesos, opciones, prioridades, caso de negocio | Árbol y recomendación |
| `bi` | Medición recurrente: KPI, modelo semántico, tablero que se consulta cada semana o mes | Tablero y especificación |

Si el pedido cruza roles, combina rutas: cada compuerta aprueba los archivos de todas. Si dudas entre dos, pregunta qué
entrega necesita. Confirma la ruta en una frase.

Crea el caso: `tk init --case casos/<nombre> --route <ruta>` (repetible). Para una demo, `--example <nombre>`;
`tk init --help` los lista.

Suma un skill de dominio si aplica: `marketing`, `cs-ops` o `finance`. Aporta definiciones y trampas; no cambia el flujo.

## 2. Avanzar

Al retomar un caso, `tk status` muestra qué está aprobado y por quién.

Repite hasta terminar: ejecuta `tk next --case <caso>` y haz **solo** ese paso. No adelantes pasos ni los deduzcas de memoria.

| Responsable | Qué haces |
|---|---|
| `intake`, `metrics` | Usa ese skill aquí, con la persona |
| `tk` | Ejecuta el comando que indica |
| `business-analyst`, `data-engineer`, `analyst`, `bi-developer`, `storyteller`, `reviewer` | Delega en `analytics-toolkit:<agent>`. Dale la carpeta del caso, el paso y el skill de dominio; no le resumas las reglas |
| `persona` | Muestra el resumen, pregunta y detente |

En un ejemplo, el plan ya viene escrito y `tk draft` copia los borradores de resultados: revísalos con la persona igual.

## 3. Compuertas

- Muestra lo mínimo para decidir: qué se aprueba, qué quedó como supuesto y qué riesgo tiene. En G3 incluye el veredicto y
  las observaciones del reviewer.
- Tras un sí explícito: `tk approve --case <caso> --gate G# --by "<nombre>"`. Si pide cambios, `tk reject` con `--note`.
- Si algo ya aprobado cambia, `tk next` vuelve a la compuerta que venció. Explícalo en una frase.

## 4. Entrega

Entrega las rutas de los archivos y un resumen de tres líneas. Pregunta el nombre del proyecto y ejecuta `tk package`. El
toolkit no envía ni publica: si la persona quiere compartir fuera, di qué saldría y a quién, pide G4 y deja que ella lo envíe.
