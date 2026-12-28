# Elegir y ordenar

Una sola matriz por lista. Tareas de una persona: Eisenhower. Iniciativas de un equipo: impacto y esfuerzo.

## Impacto y esfuerzo
- Define la escala **antes** de puntuar (por ejemplo, impacto en dinero por trimestre y esfuerzo en semanas-persona).
- Puntúa con quien hará el trabajo. Dibuja con el diagrama `matriz`.
- **Error común:** ajustar los puntajes para que gane la favorita. Si dos opciones quedan cerca, el orden no es firme.

## Eisenhower
- Urgente e importante: hacer. Importante, no urgente: agendar. Urgente, no importante: delegar. Ninguna: eliminar.
- Importante significa que acerca a un objetivo escrito.

## Árbol de decisión
- **Úsalo** con pocas opciones e incertidumbre que se pueda nombrar. Nodo: `{nombre, valor}`, `{nombre, azar:[{probabilidad, nodo}]}`
  u `{nombre, opciones:[nodo]}`. Va en `arbol_decision` de `caso_negocio.json`; se dibuja con el diagrama `decision`.
- Las probabilidades llevan fuente o se declaran como juicio. El valor esperado no muestra el peor caso: repórtalo también.

## Caso de negocio
- Compara al menos dos opciones contra seguir igual. Incluye el tiempo hasta que empieza el beneficio.
- Decide mirando el escenario pesimista y `beneficio_minimo`: la parte del beneficio que basta para no perder.
- No es asesoría financiera: la tasa y los montos los valida Finanzas.

## Del diagnóstico al plan
- Tabla: objetivo, indicador con línea base y meta, iniciativa, responsable, fecha. Cada iniciativa apunta a un solo objetivo.
- Dibuja con `hoja_de_ruta`. Si una iniciativa no mueve un indicador, sale del plan.
