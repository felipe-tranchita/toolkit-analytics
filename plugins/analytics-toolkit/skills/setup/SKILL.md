---
name: setup
description: Onboarding de analytics-toolkit. Úsalo cuando la persona diga "configura mi toolkit", "instalé el plugin", "primeros pasos" o algo falle al arrancar. Revisa Python, crea la carpeta de trabajo y genera un tablero de ejemplo.
---

# setup

1. Confirma en qué carpeta trabajará (por defecto, la actual).
2. Ejecuta `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/tk.py" doctor --dir .` (en Windows, `python`).
   - Si no hay Python 3.8+, explica cómo instalarlo para su sistema y detente. No instales nada sin permiso.
3. Muestra la ruta de `casos/_ejemplo/entregables/tablero.html` y aclara que sus aprobaciones son simuladas.
4. `casos/`, `entregas/` y `referencias/` se ignoran solas en git: dilo en una frase. Si `doctor` avisa que git ya sigue
   archivos privados, muestra cuáles y pide permiso antes de retirarlos. No reescribas el historial.
5. Explica en pocas líneas: las compuertas G1 a G4, que sus datos van en `casos/<caso>/datos/raw/`, y que
   para empezar basta describir su pregunta de negocio (skill `start`). Hay cuatro rutas: Data Analyst, Data Engineer,
   Business Analyst y BI.

`doctor` marca la carpeta con `.analytics-toolkit`: desde entonces el hook bloquea escrituras sobre bases de
datos y operaciones destructivas en ella, y pide confirmación antes de publicar.
