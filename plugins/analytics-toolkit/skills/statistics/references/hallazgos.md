# Formato de `hallazgos.json`

```
titulo, resumen, evidencia{}
hallazgos[{id, titulo, texto, evidencia{}, confianza, limitacion}]
recomendaciones[{texto, evidencia{}}]
supuestos[], limitaciones[]
```

- Cada cifra va como `{marcador}` y `evidencia.marcador = {query, where, column, format}` o `{param, format}`. Debe señalar una sola celda.
- Formatos: `int, num, dec, pct, pp, usd, months, minutes, ratio, pvalue, text`.
- La revisión rechaza cifras escritas a mano. Se permiten años, fechas ISO y trimestres (Q3, S1).
- `confianza`: **alta** si el efecto es claro, la muestra alcanza y se cumplen los supuestos; **media** si falla uno;
  **baja** si es un indicio.
- `limitacion`: qué podría hacer falso este hallazgo, no una frase general.
- Título: el hallazgo en una frase. Recomendación: una acción que alguien pueda aprobar.
