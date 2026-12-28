# SPEC: toolkit-analytics

Versión 0.2, 2026-12-28. Ajustada tras verificar la documentación de plugins (ver `decisiones.md`).

## 1. Objetivo

Un repositorio que es a la vez marketplace y plugin de Claude Code para Data Analysts. Convierte las tareas que más tiempo consumen en flujos ejecutados por IA, con lineamientos, gobernanza y revisión humana, para que el analista dedique su tiempo a decidir y resolver problemas de negocio.

Debe servir además como demostración pública: entendible en 5 minutos.

## 2. Principios

1. **Human in the loop siempre.** La IA propone y ejecuta borradores; la persona aprueba.
2. **Definición antes que cálculo.** Ninguna métrica se calcula sin definición escrita y aprobada.
3. **Solo lectura por defecto** en cualquier fuente de datos.
4. **Sin datos reales en el repositorio.** Todos los ejemplos son sintéticos y generados con semilla fija. Nada de empleadores actuales o anteriores.
5. **Trazabilidad.** Cada entregable dice de qué fuentes, consultas y supuestos sale.
6. **No inventar.** Si falta un dato, se pregunta o se declara la limitación.
7. **Portable.** macOS, Linux y Windows. Dependencias mínimas y declaradas.

## 3. Enfoques de negocio

| Enfoque | Preguntas típicas | Métricas base |
|---|---|---|
| Marketing / Growth | Embudo, canales, campañas, cohortes | CAC, LTV, payback, conversión, activación, churn, MRR, NRR |
| Customer Success / Contact Center | Calidad de servicio, capacidad, productividad | SLA, AHT, FCR, CSAT, NPS, abandono, ocupación, shrinkage, forecast accuracy |
| Análisis financiero | Variaciones, rentabilidad, proyecciones | Margen, EBITDA, flujo de caja, presupuesto vs real, unit economics |

## 4. Capacidades

| Área | Contenido | Fase |
|---|---|---|
| Gestión y limpieza de datos | Perfilado, calidad, reglas de limpieza, bitácora de cambios | 1 |
| SQL, Python y scripts | Generación, revisión, pruebas sobre muestra | 1 |
| Definición de métricas | Diccionario de métricas, grano, fórmula, dueño | 1 |
| Métodos estadísticos | Descriptiva, comparación de grupos, A/B, series de tiempo, supuestos | 1 básico, 2 completo |
| Dashboards HTML y artefactos | Tablero autocontenido desde datos aprobados | 1 |
| Marketing analytics | Embudo, canales, cohortes, unit economics | 1 |
| Operaciones CS y WFM | Diagnóstico de servicio, forecast, Erlang C, planeación de turnos | 2 |
| Análisis financiero | Variaciones, rentabilidad, escenarios | 3 |
| Negocio y estrategia | Business analysis, BI, árboles de problema, planeación estratégica, consultoría | 4 |
| Reportería | Slides / PowerPoint, resumen ejecutivo, mensajes y bots de Slack | 4 |
| Desarrollo de herramientas analíticas | Plantillas para scripts y apps internas | 4 |
| Diagnóstico RPA | Inventario de procesos, candidatos, ROI, riesgos | 5 |
| Conectores | Google (Sheets, Drive), Databricks, AWS | 5 |

## 5. Arquitectura

```
toolkit-analytics/
├── .claude-plugin/marketplace.json
├── plugins/analytics-toolkit/
│   ├── .claude-plugin/plugin.json
│   ├── skills/
│   │   ├── start/          # router: entiende el pedido y orquesta
│   │   ├── setup/          # onboarding
│   │   ├── data-quality/
│   │   ├── sql-python/
│   │   ├── metrics/
│   │   ├── statistics/
│   │   ├── dashboard/
│   │   └── marketing/      # luego: cs-ops/, finance/, strategy/, reporting/, rpa/
│   ├── agents/
│   │   ├── data-engineer.md
│   │   ├── analyst.md
│   │   ├── storyteller.md
│   │   └── reviewer.md
│   ├── rules/              # gobernanza, una regla por archivo
│   ├── hooks/              # carga las reglas al iniciar y bloquea operaciones peligrosas
│   └── scripts/            # Python determinista (perfilado, métricas, render)
├── examples/               # salida de los casos resueltos
├── tests/
├── docs/                   # SPEC, arquitectura, onboarding, decisiones
├── CLAUDE.md               # reglas para desarrollar el repositorio
└── README.md
```

## 6. Orquestación

- **Skills** = cómo hacer una tarea. **Agents** = quién la ejecuta, con herramientas limitadas. **Rules** = lo que nunca se salta.
- El orquestador es el skill `start`, que corre en la conversación principal: las compuertas necesitan hablar con la persona. Los agents no lanzan otros subagentes.
- Los plugins no cargan `rules/` ni `CLAUDE.md` automáticamente (verificado): los hooks `SessionStart` y `SubagentStart` inyectan las reglas (tope de 10.000 caracteres) y cada skill enlaza las que le aplican.
- Las compuertas se aplican con código: aprobación con huella de los archivos y un hook que pide confirmación al registrarla.
- `reviewer` no edita: valida cifras, definiciones y supuestos antes de cada entrega.

```
pedido → start → [G1] → data-engineer → [G2] → analyst → reviewer → [G3] → storyteller → [G4]
```

| Compuerta | La persona aprueba |
|---|---|
| G1 | Pregunta de negocio, alcance y definiciones de métricas |
| G2 | Fuentes y consultas antes de ejecutarlas fuera de datos de ejemplo |
| G3 | Hallazgos, supuestos y limitaciones |
| G4 | Cualquier envío o publicación externa |

Cada caso de trabajo deja una carpeta con `brief.md`, `metricas.md`, consultas, `decisiones.md` (quién aprobó qué) y entregables.

## 7. Onboarding

1. `/plugin marketplace add <usuario>/toolkit-analytics`
2. `/plugin install analytics-toolkit@toolkit-analytics`
3. «Configura mi toolkit»: el skill `setup` revisa Python, crea la carpeta de trabajo y corre el caso de ejemplo.

Criterio: en una máquina limpia, del paso 1 al primer tablero en menos de 10 minutos.

## 8. Fases

| Fase | Entregable | Criterio de salida |
|---|---|---|
| 0. Base | Estructura, manifiestos, reglas, hooks, `setup`, pruebas mínimas | El plugin valida e instala desde la carpeta local |
| 1. MVP demo | `start`, 4 agentes, datos, SQL/Python, métricas, tablero HTML; caso de embudo de Growth con datos sintéticos | Del brief al tablero con las compuertas visibles |
| 2. CS y WFM | Diagnóstico de contact center, forecast, capacidad | Caso de ejemplo resuelto y probado |
| 3. Finanzas | Variaciones, rentabilidad, escenarios | Ídem |
| 4. Comunicación y estrategia | Slides, Slack, consultoría, planeación | Del hallazgo a la presentación |
| 5. Conectores y RPA | Google, Databricks, AWS, diagnóstico RPA, release público | Conexiones en solo lectura y documentadas |

## 9. Medición de valor

Por cada flujo: minutos manuales estimados por la persona contra minutos con el toolkit (incluida la revisión). Se publican solo cifras medidas, con su método.

## 10. Fuera de alcance por ahora

Escritura en bases de datos, envío automático de mensajes, datos personales reales, interfaz web propia.

## 11. Decisiones abiertas

- Nombre del usuario y visibilidad del repositorio en GitHub (por defecto: privado hasta revisar).
- Idioma: propuesta, documentación en español e inglés; nombres de skills en inglés.
- Licencia: propuesta MIT.
