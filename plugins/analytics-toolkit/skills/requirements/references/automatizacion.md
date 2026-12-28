# ¿Conviene automatizar?

Primero simplifica: automatizar un paso que sobra lo vuelve permanente. Parte del proceso actual ya dibujado.

| Pregunta | A favor | En contra |
|---|---|---|
| ¿Sigue reglas escritas? | Dos personas deciden igual | Requiere criterio |
| ¿La entrada es estructurada? | Campos fijos | Texto libre, imágenes |
| ¿Es estable? | Sin cambios en meses | Pantallas o reglas cambian seguido |
| ¿Cuántas excepciones hay? | Pocas y conocidas | Se descubren al operar |
| ¿Cuánto tiempo consume? | Medido, no estimado | Pocas horas al mes |
| ¿Qué pasa si falla? | Se detecta y se corrige | Afecta dinero, clientes o ley sin aviso |

## Qué tipo, en este orden

1. **Eliminar o simplificar** el paso.
2. **Función que ya existe** en la herramienta actual.
3. **Integración por API:** más estable que imitar clics.
4. **RPA:** cuando no hay API y la pantalla es estable.
5. **Modelo de IA:** si la entrada no es estructurada, con revisión humana.

## Qué se entrega

- Tiempo por caso, volumen y tasa de excepción, medidos con una muestra. Con eso, el costo y el beneficio van en `caso_negocio.json`
  (skill `problem-solving`), incluido el mantenimiento.
- Requisitos de operación: quién atiende las excepciones, qué registro queda, cómo se detiene y cómo se vuelve al modo manual.
- Una prueba acotada antes de extenderlo.

El toolkit diagnostica y especifica; no construye ni opera robots.
