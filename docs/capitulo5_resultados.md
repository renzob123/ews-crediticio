# Capítulo 5. Resultados (borrador)

> Borrador de redacción. Las cifras salen de `resultados/tablas/tablas.md` y de `resultados/xgboost_target_b_cuit_principal_sinmacro/` (métricas por mes). Las referencias entre corchetes a `decisiones_metodologicas.md` son para control interno y se sacan en la versión final. Los lugares marcados con **[CITA]** necesitan una referencia bibliográfica.

---

## 5.1 Cómo leer las métricas

### El problema del desbalance

En la población evaluada, solo alrededor del 7,6% de los clientes en situación normal en el mes *t* cae en mora en los meses siguientes (target B). Con clases tan desbalanceadas, las métricas más difundidas pueden dar una imagen engañosa. El AUC mide la probabilidad de que un moroso elegido al azar tenga un score más alto que un no moroso elegido al azar. No depende de la prevalencia, por lo que puede ser alto aunque la lista de clientes señalados contenga muchos más falsos positivos que morosos **[CITA: Saito y Rehmsmeier, 2015; Davis y Goadrich, 2006]**. En un sistema de alerta temprana interesa otra pregunta: **si el banco revisa a los clientes con peor score, cuántos de los futuros morosos encuentra y cuántas alertas desperdicia**.

Por eso las métricas se ordenan en tres grupos [2.14]:

**Métricas principales**, que responden la pregunta operativa del sistema. Se ordena a los clientes de cada mes de mayor a menor score y se toma el X% superior (X = 5, 10 y 20):

- **Captura (o recall) en el top X%:** proporción de todos los morosos del mes que quedan dentro del X% superior. Si el score fuera aleatorio, la captura sería X%.
- **Precisión en el top X%:** proporción de morosos dentro del X% superior; es decir, de cada 100 alertas, cuántas resultan correctas. Al azar, sería igual a la tasa de morosos del mes.
- **Lift en el top X%:** cociente entre la precisión del top X% y la tasa de morosos (equivalentemente, captura / X). Indica cuántas veces más morosos encuentra el modelo que una selección al azar del mismo tamaño.
- **PR-AUC (área bajo la curva precisión-recall):** resume la precisión en todos los cortes posibles. Su valor de referencia al azar es la prevalencia (~0,076), no 0,5 como el AUC, y por eso es más exigente con clases desbalanceadas.

**Métricas secundarias:** el **AUC** y el **coeficiente de Gini** (Gini = 2·AUC − 1). Son el estándar en riesgo de crédito y se incluyen para comparar con la literatura **[CITA]**, pero no se usan para elegir entre modelos.

**Diagnóstico de calibración:** el **puntaje de Brier** (error cuadrático medio entre el score y el resultado 0/1) y el **cociente entre el score medio y la tasa observada** (1 indicaría un score calibrado). Se reportan solo como diagnóstico, por la razón que se explica más abajo.

Un aspecto a tener en cuenta al comparar resultados: **el PR-AUC y la precisión dependen de la prevalencia**. Un mismo modelo obtiene un PR-AUC mayor en un mes o con un target que tiene más morosos, aunque su capacidad de ordenar sea la misma. Para comparar meses o targets con distinta tasa de morosos se usan la captura y el lift, que se expresan en relación con la base aleatoria.

### Unidad de evaluación: el mes de scoring

El panel tiene una fila por cliente y por mes, y un mismo cliente aparece en muchos meses con características muy parecidas. Si las métricas se calcularan juntando todas las filas de test, los clientes con más meses en el panel pesarían más y los intervalos de confianza serían demasiado estrechos, porque tratarían como independientes observaciones que no lo son [2.6].

Por eso todas las métricas se calculan **por mes de scoring**, replicando el uso real del sistema: cada mes, al publicarse la Central de Deudores, se ordena a la cartera en situación normal y se genera la lista de alertas. En cada mes hay una sola fila por cliente. Se reporta:

- la **media entre meses** de cada métrica, que es la cifra principal;
- el **desvío estándar entre meses**, que mide qué tanto varía el desempeño de un mes a otro;
- un **intervalo de confianza del 95%** para la media, obtenido con un bootstrap por clusters: se remuestrean clientes (CUITs) con todas sus filas, con 100 réplicas [2.11].

Las dos medidas de variabilidad responden preguntas distintas. El intervalo bootstrap indica cuánto podría cambiar el promedio si se hubiera evaluado sobre otra muestra de clientes; con cientos de miles de clientes por mes, es muy estrecho. El desvío entre meses indica cuánto cambia el desempeño con el paso del tiempo, y es el que importa para juzgar la estabilidad del sistema.

### El score ordena, pero no es una probabilidad de default

Los modelos se entrenaron dando más peso a la clase minoritaria (`scale_pos_weight` en XGBoost), una práctica habitual para que el modelo aprenda mejor los casos de mora cuando son pocos **[CITA]**. La contracara es que los scores quedan desplazados hacia arriba: en el modelo principal, el score medio es unas **5 veces** la tasa de morosos observada. Ese desplazamiento no altera el orden entre clientes, por lo que no afecta a ninguna de las métricas principales, pero impide leer el score como una probabilidad.

En consecuencia, el sistema se presenta como una herramienta de **ordenamiento**: indica a qué clientes conviene mirar primero, no cuál es su probabilidad de default (PD) [2.15]. Los scores no deben usarse para provisiones ni para cálculos de capital. Obtener una PD requeriría un paso adicional de recalibración (por ejemplo, con regresión isotónica o de Platt), que queda como línea de trabajo futuro (sección 6.x).

---

## 5.2 Desempeño del modelo principal

### Configuración

El modelo principal es un XGBoost entrenado para el target B (mora de aproximadamente 60 días o más, definida como situación 2 o peor durante dos meses consecutivos, entre *t+2* y *t+7*), con validación por CUIT y sin variables macroeconómicas. Usa 41 variables: el historial de situación del cliente en Santander y en el resto del sistema, la cantidad y el tipo de entidades con las que tiene deuda, los montos (en pesos constantes, como ratios y como deciles) y dos variables demográficas inferidas del CUIT (rango de edad y sexo).

- **Entrenamiento:** 23,2 millones de filas de 1,64 millones de clientes, meses 202407 a 202601, con 7,5% de positivos.
- **Test:** 5,8 millones de filas de 409 mil clientes que no aparecen en entrenamiento, en los mismos 19 meses de scoring (aproximadamente 305 mil clientes por mes), con 7,6% de positivos.
- **Hiperparámetros** elegidos por búsqueda aleatoria con validación cruzada agrupada por CUIT: profundidad máxima 6, tasa de aprendizaje 0,05 y 721 árboles (detalle en el anexo).

### Resultados

**Tabla 5.1.** Desempeño del modelo principal en test (XGBoost, target B, validación por CUIT, sin macro). Media de los 19 meses de scoring, desvío entre meses e intervalo de confianza del 95% por bootstrap por CUIT.

| Métrica | Top 5% | Top 10% | Top 20% |
|---|---|---|---|
| Captura | 26,6% | **42,0%** (± 1,0) [41,7; 42,3] | 61,3% |
| Precisión | 40,0% | 31,7% | 23,2% |
| Lift | 5,32× | **4,20×** | 3,07× |
| Referencia al azar: captura / precisión | 5% / 7,6% | 10% / 7,6% | 20% / 7,6% |

| Métrica global | Media entre meses | Desvío entre meses | IC 95% |
|---|---|---|---|
| PR-AUC (azar: 0,076) | **0,308** | 0,056 | [0,306; 0,311] |
| AUC | 0,805 | 0,014 | [0,803; 0,806] |
| Gini | 0,609 | 0,028 | [0,606; 0,612] |
| Brier (diagnóstico) | 0,174 | 0,017 | [0,173; 0,174] |
| Score medio / tasa observada (diagnóstico) | 5,2 | 0,8 | [5,1; 5,2] |

**Figura 5.1.** Captura según el porcentaje de clientes revisados, comparada con una selección al azar (`fig2_captura_por_corte`).

El resultado central es que **el 10% de los clientes con mayor score concentra el 42,0% de los que caerán en mora** en los meses siguientes, 4,2 veces más que una selección al azar del mismo tamaño. Ampliar la lista al 20% eleva la captura al 61,3%, mientras que restringirla al 5% la reduce al 26,6%.

La Figura 5.1 muestra que los rendimientos son decrecientes: el primer 5% de la lista captura 26,6 puntos de morosos, el segundo 5% agrega 15,4 y el siguiente 10% agrega 19,3. La precisión cae en la misma dirección, del 40,0% en el top 5% al 23,2% en el top 20%. Dónde cortar la lista no es una decisión estadística sino operativa: depende de cuántos clientes puede revisar el área de riesgo cada mes y de cuánto cuesta una alerta que no se confirma frente a un moroso no detectado.

Para dar una idea de escala: en la muestra de test hay unos 305 mil clientes por mes. Una lista del top 10% tendría unas 30.500 alertas, de las cuales alrededor de 9.700 (31,7%) corresponderían a clientes que efectivamente caen en mora. Si las alertas se eligieran al azar, serían unas 2.300 (7,6%). Sobre la cartera completa, las cantidades se escalan en la misma proporción.

En las métricas globales, el PR-AUC de 0,308 es cuatro veces la referencia aleatoria (0,076). El AUC de 0,805 (Gini 0,609) **[CITA: comparar con valores reportados en la literatura para modelos de comportamiento con datos de buró]**.

### Estabilidad entre meses

El desempeño es estable a lo largo de los 19 meses de test. La **captura del top 10% se mantiene entre 40,2% y 43,1%** (desvío de 1,0 punto) y el lift entre 4,0 y 4,3. El AUC varía entre 0,774 (202407) y 0,821 (202504).

El PR-AUC, en cambio, varía mucho más: va de 0,188 en 202407 a 0,373 en 202507. Esta variación no refleja cambios en la capacidad de ordenar del modelo, sino en la **tasa de morosos de cada mes**, que pasó de 4,5% a 9,2% en el período, en línea con el aumento de la morosidad en el sistema financiero durante 2025 **[CITA: Informe de Estabilidad Financiera BCRA o similar]**. Como el PR-AUC y la precisión dependen de la prevalencia, suben y bajan con ella, mientras que la captura, que se mide contra la base aleatoria, apenas se mueve. La Figura 5.2 (sección 5.3) muestra ambas series junto a la tasa mensual de morosos.

### Robustez a la forma de agregar

Las métricas por mes son la medida principal, pero el resultado no depende de esa elección. Si se juntan todas las filas de test en una sola evaluación, el AUC es 0,810 y la captura del top 10% es 43,0%, valores muy cercanos a los promedios mensuales.

Si se toma una sola fila al azar por cliente, el AUC es 0,815. En este caso el PR-AUC sube a 0,483, pero no por un mejor desempeño: la prevalencia se duplica (14,9%). Los clientes que caen en mora salen de la situación normal y aportan menos meses al panel que los buenos pagadores, por lo que pesan más cuando se toma un mes por cliente [2.11]. Este es un ejemplo concreto de por qué el PR-AUC no es comparable entre poblaciones con distinta tasa de morosos.

### Calibración

El puntaje de Brier es 0,174, peor que el de un predictor que asignara a todos la tasa promedio (0,070), y el score medio es 5,2 veces la tasa observada. Como se explicó en la sección 5.1, esto es consecuencia de la ponderación de la clase minoritaria en el entrenamiento y no afecta al ordenamiento. Confirma que el score debe usarse como ranking y no como probabilidad.
