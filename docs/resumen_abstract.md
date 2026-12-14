# Resumen y abstract (borrador)

> Borrador. Las cifras salen del capítulo 5 (modelo principal: XGBoost, target B, validación por CUIT, sin macro). Verificar el largo máximo que pide la facultad (suele ser de 250 a 300 palabras) y si el abstract en inglés es obligatorio.

---

## Resumen

Esta tesis evalúa en qué medida la Central de Deudores del Sistema Financiero del BCRA permite anticipar el deterioro crediticio de los clientes de un banco que se encuentran al día, con la antelación necesaria para actuar. Se construyó un sistema de alerta temprana para los clientes de Banco Santander Argentina que son personas humanas: un panel mensual de 35,4 millones de observaciones de 2,1 millones de clientes, con información de su deuda en todo el sistema financiero entre 2024 y 2026. El evento a predecir es un atraso de unos 60 días o más en cualquier entidad dentro de los seis meses siguientes. La ventana se definió a partir del rezago con que se publica la Central, para que cada alerta llegue a tiempo para actuar. Los montos se deflactaron por CER y se complementaron con variables que no dependen del nivel de precios.

Un modelo XGBoost concentra en el 10% de clientes con mayor score el 42% de los que caen en mora, 4,2 veces lo que se obtendría al azar, y supera a la regresión logística en unos 4 puntos de captura en todos los meses. El desempeño es estable: validado fuera de tiempo pierde 1,3 puntos de captura en los mismos meses. Las variables macroeconómicas no aportan fuera de tiempo, y excluir la edad y el sexo cuesta alrededor de un punto. Según los valores SHAP, la mitad de lo que usa el modelo proviene de la relación del cliente con el resto del sistema, en especial la cantidad de entidades con las que tiene deuda y el endeudamiento con billeteras virtuales.

Los resultados muestran que la información pública del BCRA permite construir un sistema de alerta temprana útil y estable, que complementa la visión interna del banco.

**Palabras clave:** riesgo de crédito; sistemas de alerta temprana; Central de Deudores; *credit scoring*; *gradient boosting*; XGBoost; SHAP.

---

## Abstract

This thesis assesses to what extent the Argentine Central Bank's credit registry (*Central de Deudores del Sistema Financiero*) can anticipate credit deterioration among a bank's performing borrowers early enough to act on it. An early warning system was built for the individual customers of Banco Santander Argentina: a monthly panel of 35.4 million observations on 2.1 million customers, covering their debt across the whole financial system between 2024 and 2026. The target event is a delinquency of roughly 60 days or more with any lender within the following six months. The prediction window accounts for the registry's publication lag, so that every alert arrives in time to act. Amounts were deflated by the CER index and complemented with price-level-free features.

An XGBoost model captures 42% of future defaulters in the top 10% of scores, 4.2 times a random selection, and outperforms logistic regression by about 4 percentage points of capture in every month. Performance is stable: out-of-time validation loses 1.3 points of capture over the same months. Macroeconomic variables add nothing out of time, and excluding age and sex costs about one point. According to SHAP values, half of what the model relies on comes from the customer's relationship with the rest of the financial system, especially the number of lenders and borrowing from digital wallets.

The results show that the Central Bank's public data can support a useful and stable early warning system that complements the bank's internal view.

**Keywords:** credit risk; early warning systems; public credit registry; credit scoring; gradient boosting; XGBoost; SHAP.
