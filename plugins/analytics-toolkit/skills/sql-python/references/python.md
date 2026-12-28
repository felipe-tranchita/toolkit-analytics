# Guía de Python

Úsalo cuando el cálculo no quepa en SQL ni en un análisis de `tk`. Parte de `templates/script.py`.

- Funciones pequeñas: entrada y salida claras, sin leer ni escribir archivos a mitad del cálculo.
- Tipos en funciones públicas. `argparse` para rutas y parámetros; ninguna ruta fija.
- Errores que dicen qué falta y dónde. No atrapes excepciones para ocultarlas.
- Semilla fija si hay azar, y declárala.
- Sin credenciales en el código: variables de entorno.
- Una prueba con un resultado calculado a mano y otra con un caso límite (vacío, cero, nulo).
- Biblioteca estándar por defecto. Una dependencia se justifica, la aprueba la persona y se declara con versión.
