# Herramientas internas

Elige lo más simple que resuelva la tarea. Cada nivel cuesta más de mantener que el anterior.

| Necesidad | Solución | Cuándo no |
|---|---|---|
| Consultar cifras y filtrarlas | Excel del caso (`formatos: excel`) | Varias personas lo editan a la vez |
| Repetir un cálculo con otro archivo | Script con `templates/script.py` | Quien lo usa no abre una terminal |
| Ver lo mismo cada semana | Tablero en la herramienta de BI de la empresa | Nadie decide con él |
| Capturar o aprobar datos | Formulario de una herramienta existente | Necesita reglas que la herramienta no tiene |
| Reglas propias y varios usuarios | Aplicación: escribe requisitos y pásala a ingeniería | Lo anterior ya alcanza |

Antes de construir, escribe: usuario, tarea, veces por semana, minutos actuales, dato sensible, responsable y qué pasa si falla.
Sin responsable de mantenimiento no se entrega.
