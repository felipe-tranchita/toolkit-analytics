# Modelos con validación

`apto: 1` significa que superó una referencia simple con datos que no usó para ajustarse. Con `apto: 0` no se presenta como
hallazgo, gráfica ni historia; se informa que no hay evidencia suficiente. No cambies variables hasta que pase: eso es sobreajuste.

| Método | Exige para ser apto | No lo uses si |
|---|---|---|
| `ab_test` | Reparto como el diseñado (p ≥ 0,001) y muestra para detectar `efecto_minimo` con potencia de 80 % | Lo detuviste al ver un resultado favorable |
| `diff_in_diff` | Tendencias previas parecidas y cinco o más unidades por grupo | Otro cambio llegó a un solo grupo en la misma fecha |
| Regresión | Mejora a predecir el promedio en cuatro de cinco partes no vistas, y una variable clara tras corregir | Quieres afirmar causa, o los datos son una serie de tiempo |
| `kmeans` | Más separación que datos sin grupos, estabilidad de 0,8 y ningún grupo menor de 5 % | El negocio ya tiene una regla que sirve |
| `forecast` | Gana por 5 % a repetir el último ciclo, en tres de cada cuatro tramos y en un tramo final oculto | Hay menos de cuatro horizontes de historia |

## Al escribir el hallazgo

- `ab_test`: `efecto_minimo` se decide antes, con la persona: es el cambio más pequeño que justifica actuar.
- `diff_in_diff`: que las tendencias previas no difieran no prueba que habrían seguido iguales. Dilo como límite.
- Regresión: «se asocia con», nunca «causa». `vif` mayor de 5 indica variables que se pisan. En la logística se informa la razón
  de momios. No incluyas variables que se conocen después del resultado.
- `kmeans`: describe cada grupo por sus medias y comprueba si se le trataría distinto. Si no, no sirve. Las variables con pocos
  valores muy altos van en `log`.
- `forecast`: entrega el intervalo, no solo la línea. `cobertura_80` cerca de 0,8 indica un intervalo honesto. No conoce feriados
  ni campañas. Una serie con huecos se resuelve en la consulta, a la vista.

Medido con ruido puro (120 a 300 repeticiones), pasan por azar 3 % de las regresiones y 5 % de los pronósticos. Las compuertas
reducen el error, no lo eliminan.
