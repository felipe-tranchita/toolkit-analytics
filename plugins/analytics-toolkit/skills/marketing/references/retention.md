# Retención

Cambia despacio. El presupuesto también la mueve, porque cambia la mezcla de clientes que entra.

## Retención por cohorte
- **Cálculo:** `activos_mes_n / clientes_cohorte`. Clientes que empezaron el mismo mes y siguen activos N meses después.
- **Ejemplo:** clientes_cohorte = 200, activos_mes_n = 164 → **82,0 %**
- **Lectura:** Importa que la curva se aplane, más que su altura.
- **Ojo:** Compara solo cohortes que ya cumplieron N meses.

## Churn de clientes (logos)
- **Cálculo:** `bajas / clientes_al_inicio`. Cuentas perdidas en el mes sobre las que había al empezar. Con ventanas parciales usa bajas sobre meses-cliente.
- **Ejemplo:** clientes_al_inicio = 500, bajas = 15 → **3,0 %**
- **Lectura:** Se acumula: un churn mensual de 5 % deja cerca de la mitad de la base en un año.
- **Ojo:** Las altas del mes no van en el denominador.

## Churn de ingreso bruto
- **Cálculo:** `(mrr_bajas + contraccion) / mrr_inicial`. MRR perdido por bajas y bajadas de plan sobre el MRR inicial.
- **Ejemplo:** mrr_inicial = 20 000, mrr_bajas = 1 500, contraccion = 600 → **10,5 %**
- **Lectura:** Si difiere del churn de logos, se van cuentas grandes o pequeñas.
- **Ojo:** No le restes la expansión: eso es retención neta.

## NRR o NDR (retención neta de ingreso)
- **Cálculo:** `(mrr_inicial + expansion - contraccion - bajas) / mrr_inicial`. Solo las cuentas que ya estaban al inicio; sin clientes nuevos. Se mide a doce meses o por cohorte.
- **Ejemplo:** mrr_inicial = 20 000, expansion = 1 800, contraccion = 600, bajas = 1 500 → **98,5 %**
- **Lectura:** Sobre 100 % la base crece sola. De 120 a 140 % es referencia de empresas destacadas, sin fuente primaria; con clientes pymes suele ser menor.
- **Ojo:** Mezclar altas nuevas la infla.

## GRR (retención bruta de ingreso)
- **Cálculo:** `(mrr_inicial - contraccion - bajas) / mrr_inicial`. Igual que NRR, sin sumar expansión. Nunca pasa de 100 %.
- **Ejemplo:** mrr_inicial = 20 000, contraccion = 600, bajas = 1 500 → **89,5 %**
- **Lectura:** Muestra la fuga que la expansión puede estar tapando.
- **Ojo:** Publicar solo NRR esconde cuánto se pierde.

## Tasa de recompra
- **Cálculo:** `recompran / compradores`. Compradores con dos o más compras en la ventana. Para negocios sin suscripción.
- **Ejemplo:** compradores = 1 000, recompran = 280 → **28,0 %**
- **Lectura:** Compárala por cohorte de primera compra.
- **Ojo:** Una ventana corta castiga a quien compra poco por naturaleza.

## Vida media del cliente (meses)
- **Cálculo:** `1 / churn_mensual`. Inverso del churn mensual.
- **Ejemplo:** churn_mensual = 0,03 → **33,3 meses**
- **Lectura:** Traduce el churn a tiempo de permanencia.
- **Ojo:** Con churn muy bajo da vidas irreales: pon un tope.
