---
name: requirements
description: Escribe requisitos con criterios de aceptación, historias de usuario, mapas de proceso e interesados. Úsalo cuando pidan levantar requisitos, documentar o mejorar un proceso, o definir qué debe hacer un sistema. Para encontrar la causa o comparar opciones usa problem-solving.
---

# requirements

Archivo: `requisitos.md` (se aprueba en G3)

1. **Interesados:** quién usa, quién paga, quién aprueba, quién se ve afectado. Qué necesita cada uno.
2. **Proceso actual** antes del deseado. Dibuja con el diagrama `proceso` (formato en el skill `visual-design`): pasos por
   responsable, esperas y devoluciones. Pregunta por las excepciones; ahí suele estar el trabajo.
3. **Requisitos:** uno por fila con id, requisito, criterio de aceptación y prioridad.
4. **No funcionales:** permisos, datos personales, volumen, tiempos, registro de cambios.
5. **Trazabilidad:** cada requisito responde a una rama del `arbol.json`. Si no, está fuera de alcance.

Si preguntan qué automatizar o por RPA, lee `references/automatizacion.md`.

## Cómo se escribe

- El requisito dice qué se necesita, no cómo se construye.
- El criterio se puede probar: «Dado <contexto>, cuando <acción>, entonces <resultado observable>».
- Sin palabras que no se miden: «rápido», «fácil», «amigable». Pide el umbral.
- Prioridad: imprescindible, importante, deseable o fuera de esta versión. Si todo es imprescindible, no hay prioridad.
