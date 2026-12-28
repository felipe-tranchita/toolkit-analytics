# Guion de demo (máximo 5 minutos)

Todos los datos son sintéticos. Dilo al empezar.

## Antes de grabar (una vez, 15 minutos)

1. Instala el plugin (comandos al final) y **haz un ensayo completo**: es la primera vez que el flujo corre con el
   modelo en tu máquina.
2. Usa el modo de permisos que **pide confirmación** (no automático ni sin permisos), para que se vea la compuerta.
3. Ten una carpeta vacía nueva para la toma, p. ej. `~/Desktop/demo-toolkit`, y el tablero del ensayo a mano como
   respaldo por si una respuesta tarda.
4. Graba por tramos y corta las esperas. Sin cortes, los agents pueden pasar de 5 minutos.
5. Cierra notificaciones y cualquier ventana con datos personales.

En el ensayo comprueba: que «Configura mi toolkit» activa `setup`; que Claude se detiene en G1, G2 y G3; que al
registrar cada una aparece la confirmación del hook con el texto «Compuerta humana».

## Guion

| Tiempo | En pantalla | Qué decir |
|---|---|---|
| 0:00–0:30 | README, diagrama de compuertas | «El analista pierde tiempo armando, no decidiendo. Aquí la IA arma y la persona decide. Datos sintéticos.» |
| 0:30–0:55 | `Configura mi toolkit` | «Sin librerías: revisa Python y deja un ejemplo listo.» |
| 0:55–1:45 | Pega el brief. Aparecen la entrevista y las definiciones. **G1** | «Antes de calcular nada, acordamos qué es activación y qué entra en el CAC.» Aprueba con tu nombre y muestra la confirmación. |
| 1:45–2:30 | Perfil de datos, reglas y consultas. **G2** | «Encontró duplicados, canales escritos de varias formas y pagos con fecha imposible. Nada se ejecuta sin mi visto bueno.» |
| 2:30–3:30 | Consultas, revisión, hallazgos. **G3** | «Un agent revisor que no edita concilia totales. Ninguna cifra se escribe a mano.» |
| 3:30–4:30 | Tablero en el navegador | Resumen, compuertas, LTV/CAC, curva de activación, definiciones y trazabilidad. |
| 4:30–5:00 | Cambia una definición o enseña G4 pendiente | «Si cambio una definición, las aprobaciones vencen. Publicar requiere otra compuerta.» Cierra con los otros roles: el mismo flujo sirve a Data Engineer, Business Analyst y BI. |

## Brief para pegar

> Quiero un tablero de demo para nuestro SaaS para pymes: ¿por qué subió el gasto de adquisición en el tercer
> trimestre de 2026 sin que crecieran los clientes pagos, y a qué canal conviene mover presupuesto?

## Las cifras de la historia (para narrar sin leer)

- Social pago: activación de 40,5 % (enero a junio) a 27,2 % (julio a septiembre).
- CAC de ese canal: de US$ 604 a US$ 1.172. Gasto mensual: de US$ 4.226 a US$ 7.424.
- LTV/CAC: social pago 1,9×; búsqueda paga 3,1×; referidos 17,6×.

Las activaciones y consultas pueden variar si Claude ajusta los borradores; lee la pantalla.

## Prueba de la vencida (último tramo)

Pide: «Cambia el margen bruto a 70 % y dime qué compuertas vencen». Debe responder que G1, G2 y G3.

## Si preguntan en la entrevista

- **¿Qué evita que la IA se apruebe sola?** El comando de aprobación dispara una confirmación del hook y queda en
  `decisiones.md` con huella. Es una red de seguridad, no un control de acceso.
- **¿Qué pasa con datos reales?** Solo lectura, aprobación previa de consultas (G2) y agregados en entregables.
  Las bases se leen con `tk extract`, que pide confirmación y nunca recibe credenciales.
- **¿Cuánto tiempo ahorra?** Aún no medido. El método está en la SPEC, sección 11; no des una cifra sin medirla.

## Instalación

La CLI `claude` no está en tu PATH; este es el ejecutable que trae la app (la versión de la ruta cambia al
actualizarse):

```bash
"$HOME/Library/Application Support/Claude/claude-code/2.1.358/2e91923ba1d1/claude.app/Contents/MacOS/claude" plugin marketplace add "$HOME/Desktop/toolkit-analytics"
```

```bash
"$HOME/Library/Application Support/Claude/claude-code/2.1.358/2e91923ba1d1/claude.app/Contents/MacOS/claude" plugin install analytics-toolkit@toolkit-analytics
```

Después abre una sesión nueva. Para quitarlo: `plugin uninstall analytics-toolkit@toolkit-analytics`.
