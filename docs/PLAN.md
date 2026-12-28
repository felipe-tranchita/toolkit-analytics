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
