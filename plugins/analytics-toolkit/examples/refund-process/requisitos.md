# Requisitos

## Interesados

| Interesado | Necesita | Participación |
|---|---|---|
| Soporte | Resolver sin esperar a Finanzas | Diseña y prueba |
| Finanzas | Control del gasto | Aprueba el monto límite |
| Cliente | Saber cuándo recibe su dinero | Informado |

## Requisitos funcionales

| Id | Requisito | Criterio de aceptación | Prioridad |
|---|---|---|---|
| R-A | El formulario exige comprobante y motivo | Dado un envío sin comprobante, cuando el cliente confirma, entonces ve qué falta y no se crea el caso | Imprescindible |
| R-B | Bajo el monto límite no se pide segunda firma | Dado un monto bajo el límite, cuando Soporte aprueba, entonces pasa directo a pago | Imprescindible |
| R-C | El cliente recibe la fecha estimada | Dado un caso aprobado, cuando pasa a pago, entonces se notifica la fecha | Deseable |

## Requisitos no funcionales

Registro de quién aprobó, con fecha y monto. Revisión mensual por muestra.
