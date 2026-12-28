# Plan de las Fases 0 y 1

Fecha: 2026-12-28. Base: `docs/SPEC.md` v0.2. Restricción: demo grabable en 5 minutos el 2026-12-29.
Orden: primero el camino mínimo de punta a punta, después se completa.

## Fase 0: base
1. Manifiestos `marketplace.json` y `plugin.json`.
2. Reglas de gobernanza (una por archivo).
3. Hooks: carga de reglas (`SessionStart`, `SubagentStart`) y guardia (`PreToolUse`).
4. CLI determinista `scripts/tk.py` (solo biblioteca estándar): carpeta de caso, compuertas con huella, diagnóstico.
5. Skill `setup` y pruebas de manifiestos y hooks.

Salida: `claude plugin validate` pasa y el plugin se instala desde la carpeta local.

## Fase 1: MVP demo
1. Generador de datos sintéticos del embudo SaaS (semilla fija, con defectos de calidad a propósito).
2. Perfilado, limpieza declarativa con bitácora y SQL de solo lectura.
3. Diccionario de métricas, pruebas estadísticas básicas y revisión automática de cifras.
4. Tablero HTML autocontenido con compuertas, definiciones y trazabilidad.
5. Skills `start`, `data-quality`, `sql-python`, `metrics`, `statistics`, `dashboard`, `marketing`.
6. Agents `data-engineer`, `analyst`, `storyteller`, `reviewer`.
7. Caso resuelto en `examples/`, pruebas, `README.md` y `docs/demo.md`.

Salida: del brief al tablero con las compuertas visibles.

## Fuera de estas fases
Conectores, escritura en fuentes, envío de mensajes y las áreas de las fases 2 a 5.

# Plan de la SPEC 1.2

## Fase A: base común (rama `claude/spec-1.2-fase-a`)
1. Rutas por rol y compuertas configurables (`scripts/tkit/routes.py`), con plantillas para las rutas de documentos.
2. Skill `intake`, `caso.json` y bloqueo de G1 si falta un campo.
3. `tk package`: entrega en `entregas/<proyecto>/<fecha>_<nombre>/` con ficha. `tk protect`: `.gitignore` con permiso.
4. `docs/fuentes.md`: origen y nivel de evidencia de cada lineamiento.
5. Modelo por agent y salida corta de `tk query`.
6. Pruebas y 40 pedidos de ruta (`tests/routing_cases.json`).

Salida: el caso de Growth sigue pasando, G1 se bloquea con un campo vacío y al menos 36 de 40 pedidos llegan a su ruta.

Resultado, 2026-12-28: 38 pruebas pasan. Un agent con contexto limpio (Sonnet), que solo leyó el skill `start`, eligió la ruta
esperada en 40 de 40 pedidos. Los pedidos y las rutas esperadas los escribió el mismo equipo, así que mide coherencia, no uso
real. **Pendiente:** ensayo del flujo completo con el plugin instalado y una persona aprobando.

## Fases B a F (rama `claude/spec-1.2-fases-b-f`)

| Fase | Criterio de salida | Resultado, 2026-12-28 |
|---|---|---|
| B | Caso de Business Analyst resuelto | `refund-process`, del problema al caso de negocio |
| C | Un caso en tres formatos con la misma marca; SVG con controles y revisión visual | `growth-funnel` en tablero, one pager, presentación y mensaje; siete tipos de diagrama revisados a la vista |
| D | Casos de Data Engineer y BI | `orders-model` y `support-service` |
| E | Un caso por dominio; pronóstico contra línea base | `support-staffing` y `budget-variance`; marketing ya tenía `growth-funnel`. El pronóstico reduce 25 % el error de repetir la semana anterior |
| F | Conexiones documentadas y sin credenciales | SQLite probado de verdad; PostgreSQL y BigQuery con programas simulados |

**Coherencia.** `tests/test_coherence.py` comprueba responsables, referencias, comandos, descripciones, tamaños, fuentes y que
`examples/` esté al día. Un agent sin contexto, que solo vio las descripciones, eligió el skill esperado en 30 de 30 pedidos nuevos
(`tests/skill_cases.json`). Los escribió el mismo equipo: mide coherencia, no uso real.

**Pendiente**

- Ensayo completo con el plugin instalado y una persona aprobando.
- PostgreSQL y BigQuery contra un servicio real.
- Medir consumo de tokens y tiempo ahorrado (SPEC, sección 11).
- Paso a público y licencia.
