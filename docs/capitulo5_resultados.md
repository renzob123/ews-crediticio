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

**Métricas secundarias:** el **AUC** y el **coeficiente de Gini** (Gini = 2·AUC − 1). Son el estándar en riesgo de crédito y se incluyen para comparar con la literatura **[CITA]**. **El AUC no se usó para elegir modelos ni hiperparámetros**: los hiperparámetros se ajustaron maximizando el PR-AUC [2.11] y las comparaciones del capítulo se leen en captura, lift y PR-AUC. El AUC tiene, sin embargo, una propiedad útil que se aprovecha en algunos puntos: como no depende de la prevalencia, permite comparar el ordenamiento entre poblaciones con distinta tasa de morosos.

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

Las métricas por mes son la medida principal, pero el resultado no depende de esa elección. Si se juntan todas las filas de test en una sola evaluación, la captura del top 10% es 43,0% y el PR-AUC 0,320, valores muy cercanos a los promedios mensuales.

Si se toma una sola fila al azar por cliente, el PR-AUC sube a 0,483, pero no por un mejor desempeño: la prevalencia se duplica (14,9%). Como en este caso cambia la tasa de morosos, la comparación justa es con el AUC, que no depende de ella: 0,815, prácticamente igual al de la evaluación por mes (0,805). Los clientes que caen en mora salen de la situación normal y aportan menos meses al panel que los buenos pagadores, por lo que pesan más cuando se toma un mes por cliente [2.11]. Este es un ejemplo concreto de por qué el PR-AUC no es comparable entre poblaciones con distinta tasa de morosos.

### Calibración

El puntaje de Brier es 0,174, peor que el de un predictor que asignara a todos la tasa promedio (0,070), y el score medio es 5,2 veces la tasa observada. Como se explicó en la sección 5.1, esto es consecuencia de la ponderación de la clase minoritaria en el entrenamiento y no afecta al ordenamiento. Confirma que el score debe usarse como ranking y no como probabilidad.

---

## 5.3 Comparación de modelos

### Qué se compara

El modelo principal se comparó con dos alternativas, entrenadas con las mismas 41 variables, el mismo target (B), la misma validación por CUIT y evaluadas en los mismos clientes y meses de test:

- **LightGBM**, otra implementación de *gradient boosting*. Construye los árboles de otra manera (crece hoja por hoja en lugar de nivel por nivel), pero pertenece a la misma familia de modelos. Se incluye para comprobar si el resultado depende de la implementación elegida.
- **Regresión logística**, el modelo de referencia en *credit scoring* **[CITA: Thomas, Edelman y Crook; Siddiqi]**. Supone que cada variable aporta al riesgo de forma lineal y aditiva (en log-odds), salvo por las transformaciones que se le hagan a mano. Se preprocesaron los datos como es habitual: logaritmo de los montos, recorte de valores extremos, imputación de faltantes con un indicador, estandarización y codificación *one-hot* de las variables categóricas [2.11].

Los dos modelos de *boosting* ajustaron sus hiperparámetros con el mismo procedimiento: búsqueda aleatoria con validación cruzada agrupada por CUIT y PR-AUC como criterio [2.11]. La regresión logística no requiere ajuste relevante con este volumen de datos. Por limitaciones de memoria, se entrenó con el 25% de los clientes de entrenamiento (5,8 millones de filas)¹.

### Resultados

**Tabla 5.2.** Comparación de modelos (target B, validación por CUIT, sin macro). Media de los 19 meses de test; IC 95% por bootstrap por CUIT.

| Modelo | Captura top 5 / 10 / 20% | Precisión top 10% | Lift top 10% | PR-AUC [IC 95%] | AUC [IC 95%] | Gini |
|---|---|---|---|---|---|---|
| XGBoost (principal) | 26,6% / 42,0% / 61,3% | 31,7% | 4,20× | 0,308 [0,306; 0,311] | 0,805 [0,803; 0,806] | 0,609 |
| LightGBM | 26,7% / 42,1% / 61,4% | 31,8% | 4,21× | 0,310 [0,307; 0,312] | 0,805 [0,804; 0,806] | 0,610 |
| Regresión logística | 23,3% / 37,8% / 56,8% | 28,5% | 3,78× | 0,261 [0,258; 0,263] | 0,778 [0,776; 0,779] | 0,555 |

*Métricas principales a la izquierda; AUC y Gini, secundarias, a la derecha (sección 5.1).*

| Diferencia contra XGBoost (mismos 19 meses) | Δ captura top 10% | Meses en que la alternativa gana (captura) | Δ PR-AUC | Δ AUC |
|---|---|---|---|---|
| LightGBM | +0,1 pts | 16 de 19 | +0,001 | +0,0005 |
| Regresión logística | −4,3 pts | 0 de 19 | −0,048 | −0,027 |

**Figura 5.2.** Captura del top 10%, PR-AUC y tasa de morosos por mes de scoring, para los tres modelos (`fig1_modelos_por_mes`).

¹ *Para descartar que la diferencia con la logística se deba a la menor cantidad de datos, se compararon dos corridas de prueba con submuestras: XGBoost entrenado con el 20% de los clientes (4,6 millones de filas) obtuvo prácticamente las mismas métricas que con todos los datos (AUC 0,807; captura top 10% 42,4%), y la logística entrenada con el 5% de los clientes (1,2 millones de filas), las mismas que con el 25% (AUC 0,780; captura 38,0%). Ninguno de los dos modelos mejora de forma apreciable con más datos a partir de ese volumen, por lo que la brecha no se explica por el tamaño de la muestra de entrenamiento. (Corridas con variables macro, evaluadas sobre el 20% de los clientes de test.)*

### XGBoost y LightGBM son equivalentes

Las dos implementaciones de *boosting* dan resultados prácticamente idénticos. LightGBM supera a XGBoost por una décima de punto de captura y una milésima de PR-AUC, con intervalos de confianza superpuestos. Aunque la ventaja es sistemática (LightGBM sale apenas mejor en 16 de los 19 meses en captura), su magnitud no tiene relevancia práctica: sobre una lista de 30.500 alertas mensuales, equivale a unas 20 alertas correctas más. En la Figura 5.2, las dos series no se distinguen.

Los dos modelos también coinciden en qué variables usan: las cuatro más importantes son las mismas y con pesos similares (sección 5.7). El resultado, por lo tanto, no depende de la implementación del *boosting*. Se mantiene XGBoost como modelo principal por ser el más difundido en la literatura de riesgo crediticio **[CITA]** [2.11].

### El boosting supera a la regresión logística en todos los meses

La diferencia con la regresión logística, en cambio, es clara: **XGBoost captura 4,3 puntos más de morosos en el top 10%** (42,0% contra 37,8%), con un PR-AUC 0,048 mayor y un AUC 0,027 mayor. Los intervalos de confianza no se superponen y la ventaja se repite en **los 19 meses** y en todos los cortes de la lista (top 5, 10 y 20%). En términos operativos, sobre una lista de 30.500 alertas, el modelo de *boosting* encuentra unos 1.000 morosos más por mes que la logística (y por lo tanto, unas 1.000 alertas desperdiciadas menos).

La brecha no es constante en el tiempo. Durante 2024 y la primera mitad de 2025 la diferencia de captura oscila entre 3,2 y 4,4 puntos; a partir de mediados de 2025 se amplía en forma progresiva, hasta 5,5 puntos en 202601. En ese tramo final, la captura de la logística baja de 38,9% a 34,7%, mientras que la de XGBoost se mantiene por encima del 40%. Una interpretación posible es que, en la fase en que la morosidad del sistema empieza a ceder, cambia la combinación de perfiles que caen en mora, y un modelo lineal se adapta peor a esos cambios que uno basado en árboles, que puede combinar variables y captar umbrales. Con los datos disponibles no se puede confirmar esta explicación, por lo que se presenta como hipótesis.

Que el *boosting* supere a la logística es consistente con la literatura que compara métodos de clasificación en *credit scoring* **[CITA: Lessmann et al., 2015]**. En estos datos, la ventaja tiene una explicación concreta, que se desarrolla en la sección 5.7: algunas de las variables más importantes actúan con **umbrales** y no de forma lineal. El caso más claro es la cantidad de meses seguidos en situación normal en Santander: haber tenido cualquier mes fuera de situación normal en el último semestre sube el riesgo casi lo mismo, sea uno o sean cinco. Una variable así, tratada como continua en la logística, impone un efecto proporcional que no existe. Los árboles captan estas formas automáticamente, y también las interacciones entre variables. La logística solo podría hacerlo si se le construyeran a mano los tramos e interacciones correspondientes, un trabajo de ingeniería de variables que en la práctica de *scorecards* se hace con agrupamientos (*binning*) y WoE **[CITA: Siddiqi]** y que excede el alcance de esta tesis.

Esta ventaja tiene un costo: la regresión logística es más fácil de explicar y de auditar, que es una de las razones por las que sigue siendo el estándar regulatorio para modelos de PD. Para un sistema de alerta temprana, cuyo objetivo es priorizar la revisión de clientes y no fijar provisiones, la pérdida de transparencia se compensa en parte con las herramientas de interpretación de la sección 5.7.

### La forma de las curvas en el tiempo

La Figura 5.2 muestra además un patrón común a los tres modelos, que confirma lo señalado en las secciones 5.1 y 5.2. El PR-AUC dibuja una forma de campana: sube durante 2024, llega a un máximo a mediados de 2025 y luego baja. Esa forma sigue casi exactamente a la tasa de morosos del mes (panel inferior). La captura del top 10%, en cambio, se mueve en una franja de pocos puntos. Por eso la captura es la métrica que se usa para comparar corridas a lo largo del tiempo en el resto del capítulo: refleja la capacidad de ordenar del modelo sin mezclarla con los cambios en la morosidad del sistema.

---

## 5.4 Estabilidad en el tiempo: validación fuera de tiempo

### Por qué la validación por CUIT no alcanza

En la validación por CUIT, los clientes de test nunca aparecen en entrenamiento, pero los **meses** sí: el modelo se entrenó con otros clientes observados en los mismos 19 meses en que se lo evalúa. Así, puede aprovechar rasgos propios de cada momento (qué perfiles estaban cayendo en mora ese mes, qué entidades se expandían) que no estarían disponibles al usarlo de verdad. En la práctica, un modelo siempre se entrena con el pasado y se aplica a meses que no vio. Si el comportamiento de los deudores cambia con el tiempo, la validación por CUIT sobreestima el desempeño **[CITA: sobre validación temporal / *out-of-time* en credit scoring]**.

Para medir ese efecto se repitió el entrenamiento con una **validación fuera de tiempo (OOT, *out-of-time*)**: el modelo se entrena con los primeros meses del panel y se evalúa en los últimos [2.9].

### Cómo se arma la validación OOT

La validación OOT reproduce lo que el banco tendría disponible en el momento de usar el modelo. Para el target B, la etiqueta de un mes *t* recién se conoce cuando se observa la Central de Deudores de *t+7*. Por lo tanto, al puntuar a los clientes del mes 202511, los últimos meses con etiqueta completa son los anteriores a 202505: 202504 es el último mes cuya ventana (202506 a 202511) ya se cerró. De ahí el **hueco** entre entrenamiento y test: no es una elección arbitraria, sino el tiempo que tarda en conocerse el resultado. Si no se dejara ese hueco, el modelo se entrenaría con etiquetas que en la realidad todavía no existen.

| Target | Entrenamiento (meses *t*) | Hueco | Test (meses *t*) |
|---|---|---|---|
| A (t+2..t+4) | 202407–202510 (16 meses; 19,7 M filas) | 3 meses | 202602–202604 (847 mil filas) |
| B (t+2..t+7) | 202407–202504 (10 meses; 12,3 M filas) | 6 meses | 202511–202601 (876 mil filas) |

Para que la comparación sea limpia, el test OOT usa **los mismos clientes** que el test de la validación por CUIT (los que nunca aparecen en entrenamiento), en los tres últimos meses válidos de cada target. Así, las dos validaciones se comparan **sobre exactamente las mismas filas**, y la única diferencia es con qué datos se entrenó el modelo. El target C no tiene validación OOT, porque con 12 meses de ventana no quedan meses para entrenar [2.5].

### Resultados

**Tabla 5.3.** Validación fuera de tiempo contra validación por CUIT, en los mismos meses y clientes de test (XGBoost, sin macro). Media de los 3 meses.

| Target | Validación | Captura top 10% | Precisión top 10% | Lift top 10% | PR-AUC | AUC |
|---|---|---|---|---|---|---|
| A | Por CUIT | 39,5% | 23,1% | 3,95× | 0,228 | 0,788 |
| A | OOT | 38,6% | 22,6% | 3,86× | 0,221 | 0,783 |
| A | **Diferencia** | **−0,9 pts** | −0,5 pts | −0,09 | **−0,007** | −0,0049 |
| B | Por CUIT | 40,4% | 29,6% | 4,04× | 0,285 | 0,793 |
| B | OOT | 39,0% | 28,7% | 3,90× | 0,271 | 0,787 |
| B | **Diferencia** | **−1,3 pts** | −1,0 pts | −0,13 | **−0,014** | −0,0065 |

*El modelo OOT pierde en los 3 meses, en todas las métricas, para los dos targets.*

**Figura 5.3.** Captura del top 10% en los meses de test OOT, con las dos validaciones, para los targets A y B (`fig3_oot_vs_cuit`).

Entrenado solo con el pasado, el modelo **pierde alrededor de un punto de captura**: 0,9 puntos en el target A y 1,3 en el B. La pérdida es sistemática, porque se repite en los tres meses y en todas las métricas, lo que confirma que la validación por CUIT es algo optimista. Pero su magnitud es chica: el modelo OOT sigue capturando el 39% de los morosos en el top 10%, casi cuatro veces más que una selección al azar.

La pérdida es todavía más chica si se tiene en cuenta que el modelo OOT trabaja en condiciones más exigentes que las de un uso real:

- **Menos historia:** en el target B, el modelo OOT se entrenó con 10 meses y 12,3 millones de filas, cerca de la mitad que el modelo por CUIT. Una parte de la pérdida se debe a tener menos datos, y no solo al paso del tiempo.
- **Un período distinto:** se entrenó con meses en que la tasa de morosos del panel subía (de 4,5% en 202407 a 8,8% en 202504) y se evaluó en meses en que ya bajaba (de 7,6% a 7,0%). Aun así, el ordenamiento se sostiene.

La comparación entre targets va en la misma dirección. El target A, con 16 meses de entrenamiento y un hueco de 3, pierde menos (0,9 puntos) que el B, con 10 meses y un hueco de 6 (1,3 puntos). Con solo dos casos no se puede separar el efecto de la cantidad de historia del de la distancia entre entrenamiento y test, pero ambos sugieren que la pérdida debería achicarse a medida que el panel acumule más meses.

### Consecuencias para la lectura del capítulo

Las cifras de las secciones 5.2 y 5.3 provienen de la validación por CUIT, que permite evaluar en 19 meses y obtener comparaciones más precisas entre modelos. Esta sección indica cómo leerlas: **para estimar el desempeño esperado en uso real, conviene descontarles alrededor de un punto de captura**. La conclusión de las comparaciones no cambia, porque las diferencias entre modelos se miden con la misma validación para todos.

La validación OOT también se usó para controlar las sensibilidades más expuestas al paso del tiempo. Las variables macroeconómicas y las distintas formas de medir los montos se evaluaron con las dos validaciones (sección 5.6). En el caso de la macro, ese control resultó decisivo: la pequeña ganancia que mostraba en la validación por CUIT desaparece fuera de tiempo.

---

## 5.5 Horizonte de predicción: targets A, B y C

### Qué cambia entre los tres targets

Los tres targets responden preguntas parecidas con distinto horizonte y severidad [2.2, 2.3]. En todos los casos, la mora se mide en **cualquier entidad** del sistema, no solo en Santander.

| Target | Población en *t* | Ventana | Definición de mora | Tasa de positivos (test) |
|---|---|---|---|---|
| A | Situación 1 en todo el sistema | *t+2* a *t+4* (3 meses) | Situación 2 o peor (más de 31 días de atraso) | 6,5% |
| B (principal) | Situación 1 en todo el sistema | *t+2* a *t+7* (6 meses) | Situación 2 o peor durante dos meses consecutivos (~60 días o más) | 7,6% |
| C | Situación 1 **o 2** en todo el sistema | *t+2* a *t+13* (12 meses) | Situación 3 o peor (más de 90 días de atraso) | 13,4% |

C se diferencia de A y B en dos aspectos además del horizonte: exige un deterioro más grave (situación 3) y **admite a clientes que en *t* ya tienen atrasos de 31 a 90 días** (situación 2). Esta segunda diferencia es importante al comparar resultados, porque esos clientes ya muestran el problema en el momento de puntuarlos.

Elegir el horizonte implica un compromiso. Un horizonte largo da más **anticipación** (más tiempo para que el banco actúe) y más casos positivos para aprender, pero la etiqueta tarda más en conocerse, por lo que el modelo siempre se entrena con datos más viejos y hay menos meses para validarlo. Un horizonte corto da etiquetas más rápidas y permite validar mejor, pero deja menos margen de acción.

### Los tres modelos no se entrenaron en igualdad de condiciones

La ventana de cada target determina cuántos meses del panel se pueden etiquetar. Una ventana más larga necesita más meses futuros observados, de modo que con un panel de 31 meses el target C pierde gran parte de la historia disponible [2.5, 2.10]:

| Target | Meses *t* etiquetables | Filas de entrenamiento | Período cubierto | Validación fuera de tiempo |
|---|---|---|---|---|
| A | 22 | 26,6 M | 202407–202604 | Sí (16 meses de entrenamiento) |
| B | 19 | 23,2 M | 202407–202601 | Sí (10 meses de entrenamiento) |
| C | 13 | 16,6 M | 202407–202507 | No |

Esto tiene tres consecuencias para la comparación:

- **C se entrenó con menos datos y menos meses:** un 30% menos de filas que B y seis meses menos de historia.
- **C solo conoce una fase del ciclo:** sus 13 meses corresponden al período en que la tasa de morosos del panel subía, mientras que A y B incluyen también meses en que ya bajaba. Un modelo que solo vio una fase puede no generalizar a la otra, y con estos datos no hay forma de comprobarlo.
- **C no tiene validación fuera de tiempo:** su único control es la validación por CUIT, que es algo optimista (sección 5.4).

Por eso los resultados de C no son comparables en igualdad de condiciones con los de A y B. Lo que la comparación sí permite afirmar es más acotado: con la información disponible, extender el horizonte a 12 meses no empeora la capacidad de ordenar del modelo. Un panel más largo permitiría entrenar C con más historia y validarlo fuera de tiempo, y queda como línea de trabajo futuro.

### Resultados

Como cada target tiene distinta cantidad de meses de test (A: 22, B: 19, C: 13), la comparación se hace sobre los **13 meses comunes** (202407 a 202507) para no mezclar períodos.

**Tabla 5.4.** Desempeño según el horizonte (XGBoost, validación por CUIT, sin macro). Media de los 13 meses de test comunes a los tres targets; entre paréntesis, la validación fuera de tiempo (sección 5.4), cuando existe.

| Target | Captura top 5 / 10 / 20% | Precisión top 10% | Lift top 10% | PR-AUC | PR-AUC / tasa | AUC | Tasa de positivos |
|---|---|---|---|---|---|---|---|
| A (3 meses) | 26,8% / 41,7% / 60,9% | 26,2% | 4,17× (OOT: 3,86×) | 0,264 | 4,2 | 0,802 | 6,3% |
| B (6 meses) | 26,9% / 42,3% / 61,7% | 30,9% | 4,23× (OOT: 3,90×) | 0,304 | 4,2 | 0,806 | 7,3% |
| C (12 meses) | 27,6% / 43,3% / 62,6% | 57,4% | 4,33× (sin OOT) | 0,539 | 4,1 | 0,828 | 13,3% |

### Lectura: los tres horizontes ordenan de forma parecida

A primera vista, el target C parece mucho mejor: su PR-AUC (0,539) casi duplica el de B (0,304) y su precisión en el top 10% es del 57%. Pero esa diferencia se debe casi por completo a la **tasa de positivos**, que en C es casi el doble. Como se explicó en la sección 5.1, el PR-AUC y la precisión suben con la prevalencia aunque el modelo no ordene mejor. Si se divide el PR-AUC por la tasa de positivos (es decir, cuántas veces supera al azar), los tres targets quedan prácticamente empatados: 4,2, 4,2 y 4,1.

Las métricas que no dependen de la prevalencia cuentan una historia más moderada. La captura del top 10% crece con el horizonte, pero poco: 41,7% en A, 42,3% en B y 43,3% en C. El AUC sí sube más en C (0,828 contra 0,806), lo que indica que, a un año, el modelo ordena algo mejor al conjunto de la cartera, aunque esa mejora se concentra fuera del extremo de mayor riesgo que interesa al sistema de alertas. La ventaja de C en captura, además, no es pareja en el tiempo: es de 4,3 puntos en 202407 y se reduce a menos de medio punto desde fines de 2024.

Que C resulte algo más fácil de predecir tiene dos explicaciones, que con estos datos no se pueden separar. La primera es el horizonte: para C basta con anticipar **si** el cliente se deteriora en algún momento del año siguiente, mientras que para A hay que acertar además que ocurra **en los próximos tres meses**. La segunda es la población: C incluye a clientes que en *t* ya están en situación 2, un grupo con una señal de riesgo evidente y que pesa mucho entre los positivos. Es coherente con esto que en C la variable más importante, después del uso de billeteras virtuales, sea la **peor situación del cliente en el sistema en *t***, mientras que en A y B, donde todos parten de situación 1, domina la cantidad de entidades con las que el cliente tiene deuda (sección 5.7). Por eso la comparación entre C y los otros dos targets no aísla el efecto del horizonte.

### Por qué B es el target principal

B queda como target principal por el equilibrio entre anticipación, accionabilidad y posibilidad de validación:

- **Frente a A**, B ordena igual o apenas mejor (+0,6 puntos de captura, mejor en los 13 meses comunes), da el doble de horizonte para actuar y exige un deterioro más persistente (dos meses seguidos en situación 2 o peor), lo que reduce las alertas por atrasos puntuales que se regularizan solos.
- **Frente a C**, la ventaja de C (+1,0 punto de captura) es chica, en parte se explica por incluir clientes que ya están en atraso, y se obtuvo con un modelo entrenado en condiciones distintas: menos meses, una sola fase del ciclo y sin validación fuera de tiempo. Con una ventana de 12 meses, el hueco entre entrenamiento y test sería de un año, y con los 31 meses disponibles no quedan meses para entrenar un modelo OOT [2.5]. Por eso los resultados de C deben leerse como una **cota optimista** y no como evidencia de que un horizonte más largo funcione mejor.
- **En uso real**, el mismo hueco se traduce en un costo operativo: un modelo para C siempre se entrenaría con datos de al menos un año de antigüedad, mientras que uno para B usa datos de seis meses atrás.

A y C quedan como **sensibilidades**: muestran que la capacidad del modelo no depende de un horizonte particular y que la elección de B no está inflando los resultados.

---

## 5.6 Sensibilidades

Esta sección revisa si las principales decisiones de diseño condicionan los resultados. En cada caso se entrenó una variante del modelo principal que cambia una sola decisión, con su propio ajuste de hiperparámetros, y se la comparó con el modelo principal **en los mismos meses y clientes de test**. Se reporta la diferencia promedio por mes y en cuántos meses gana la alternativa: una diferencia chica pero que se repite en todos los meses es sistemática, aunque su magnitud no tenga relevancia práctica.

**Tabla 5.5.** Diferencia de cada variante contra el modelo principal (XGBoost, target B, sin macro), en los meses de test comunes. Entre paréntesis, meses en que la variante supera al principal.

| Decisión | Variante | Validación | Meses | Δ captura top 10% | Δ lift top 10% | Δ PR-AUC | Δ AUC |
|---|---|---|---|---|---|---|---|
| Variables macro | Con macro | CUIT | 19 | +0,6 pts (19/19) | +0,06 | +0,006 (19/19) | +0,0025 (19/19) |
| | Con macro | OOT | 3 | +0,2 pts (3/3) | +0,02 | +0,003 (3/3) | +0,0001 (2/3) |
| Medición de montos | Solo nominales | CUIT | 19 | +0,1 pts (11/19) | +0,01 | 0,000 (9/19) | +0,0002 (16/19) |
| | Solo reales | CUIT | 19 | −0,1 pts (7/19) | −0,01 | −0,001 (2/19) | −0,0007 (2/19) |
| | Solo ratios y deciles | CUIT | 19 | −1,2 pts (0/19) | −0,12 | −0,012 (0/19) | −0,0063 (0/19) |
| | Solo nominales | OOT | 3 | 0,0 pts (1/3) | 0,00 | −0,001 (1/3) | +0,0004 (2/3) |
| | Solo reales | OOT | 3 | 0,0 pts (3/3) | 0,00 | 0,000 (3/3) | −0,0001 (0/3) |
| | Solo ratios y deciles | OOT | 3 | −1,3 pts (0/3) | −0,13 | −0,013 (0/3) | −0,0065 (0/3) |
| Inicio de la ventana | *t+1* en lugar de *t+2* | CUIT | 19 | +0,9 pts (19/19) | +0,09 | −0,026 (0/19)¹ | +0,0024 (18/19) |
| Variables demográficas | Sin edad ni sexo | CUIT | 19 | −1,0 pts (0/19) | −0,10 | −0,012 (0/19) | −0,0091 (0/19) |

¹ *La variante tiene otra tasa de positivos (6,5% contra 7,6%), por lo que su PR-AUC no es comparable (sección 5.1).*

**Figura 5.4.** Diferencia de captura del top 10% de cada alternativa contra su base (`fig4_sensibilidades`). Incluye también las comparaciones de modelos (sección 5.3) y de validación (sección 5.4), para dimensionar todas las diferencias en una misma escala.

La Figura 5.4 resume el resultado general de la sección: **ninguna decisión de diseño mueve la captura más de 1,3 puntos**, una magnitud similar a la de validar fuera de tiempo y bastante menor que la diferencia entre el *boosting* y la regresión logística (4,3 puntos). Los resultados del capítulo no dependen de ninguna de estas elecciones en particular.

### Variables macroeconómicas

El modelo principal no usa variables macroeconómicas, aunque el diseño original las incluía. Se probaron diez series del BCRA —mora y situación 2 del sector privado y su variación, tasas de interés, tipo de cambio, crecimiento del crédito real y peso de los préstamos personales—, tomadas con el último dato publicado al momento de puntuar para no usar información futura [2.7].

En la validación por CUIT, la macro suma 0,6 puntos de captura y gana en los 19 meses. Pero esa ganancia **prácticamente desaparece fuera de tiempo** (+0,2 puntos, +0,0001 de AUC). La interpretación es que, cuando el modelo ve los mismos meses en entrenamiento y en test, las variables macro funcionan en parte como un **identificador del mes**: le permiten ajustar el nivel de riesgo de cada período, algo que no se puede trasladar a meses que no vio.

Hay además una razón estructural para que el aporte sea chico. Las series macro valen lo mismo para todos los clientes de un mes, de modo que por sí solas no pueden cambiar el orden dentro de la lista de alertas, que es lo que miden las métricas; solo pueden ayudar a través de interacciones con las variables del cliente. Y con 10 meses de entrenamiento en la validación OOT, cada serie toma apenas 10 valores distintos, muy poca variación para aprender esas interacciones.

Por eso el modelo principal se armó **sin variables macro**: con el mismo desempeño fuera de tiempo, es más simple y no depende de la publicación de series externas [2.13d]. Este resultado no implica que el contexto macroeconómico sea irrelevante para el riesgo de crédito, sino que **con 31 meses de historia no hay variación macro suficiente para aprovecharlo**. Un panel que abarque un ciclo económico completo permitiría volver a evaluarlo (línea de trabajo futuro).

### Medición de los montos de deuda

Con inflación alta, los montos nominales de un mes no son comparables con los de otro. Por eso el modelo principal usa los montos **deflactados por el CER** (en pesos constantes) junto con **ratios y deciles** que son libres de inflación por construcción: la participación de Santander en la deuda total del cliente y la posición del cliente en la distribución de deuda de ese mes [2.4]. Se compararon tres alternativas: solo montos nominales, solo montos reales y solo ratios y deciles.

- **Nominales, reales y principal dan lo mismo**, tanto en la validación por CUIT como fuera de tiempo (diferencias de una décima de punto o menos). Que deflactar no cambie nada en la validación por CUIT es esperable: dentro de un mismo mes el CER es igual para todos, y el orden entre clientes no cambia. Fuera de tiempo, en cambio, cabía esperar que los montos nominales se degradaran, porque entre el final del entrenamiento (202504) y los meses de test (202511 a 202601) pasaron entre 6 y 9 meses de inflación. No ocurrió. Una explicación posible es que los montos pesan poco frente a las variables de cantidad de entidades y de situación (sección 5.7), y que el modelo los usa sobre todo para separar deudas chicas de grandes, una distinción que unos meses de inflación no alcanzan a borrar.
- **Los ratios y deciles solos pierden** 1,2 puntos de captura en la validación por CUIT y 1,3 fuera de tiempo, en todos los meses. El tamaño de la deuda en pesos aporta información que la posición relativa no reemplaza.²

² *La pérdida no es pareja en el tiempo: es de 0,5 a 0,9 puntos en los meses de 2024 y crece hasta 1,5 a 1,8 puntos a fines de 2025. Con los datos disponibles no se pudo determinar la causa; una posibilidad es que, al calcularse los deciles dentro de cada mes, un mismo decil represente montos de deuda distintos a medida que cambia la distribución de la deuda. Se deja registrado como observación.*

Se mantiene el conjunto principal (montos reales más ratios). No mejora los resultados frente a los montos nominales, pero es la opción conceptualmente correcta y debería ser más robusta en horizontes más largos o con más inflación que los observados en el panel.

### Inicio de la ventana del target: *t+1* o *t+2*

La Central de Deudores del mes *t* se publica hacia fines de *t+1*, que es cuando el banco puede puntuar a sus clientes. Un cliente que figura en situación 2 al cierre de *t+1* ya tenía una cuota vencida antes de ese momento: su caída no es algo que el sistema pueda anticipar. Por eso la ventana del target empieza en *t+2* [2.3]. Como sensibilidad, se entrenó el target B con la ventana corrida un mes antes (*t+1* a *t+6*).

Con la ventana en *t+1* la captura sube 0,9 puntos y gana en los 19 meses. La mejora tiene una explicación directa: la variante incluye entre los positivos casos más fáciles de detectar, clientes cuyo deterioro ya estaba en curso al momento de puntuar. Es decir, **el modelo parece mejor porque se le pide anticipar menos**. Correr la ventana a *t+2* cuesta menos de un punto de captura y a cambio garantiza que todas las alertas correspondan a caídas que el banco todavía puede prevenir. Se mantiene *t+2*.

### Variables demográficas

El modelo usa dos variables inferidas del CUIT: un rango de edad (a partir del número de documento) y el sexo (a partir del prefijo). No son datos declarados por el cliente, y su uso en modelos de crédito plantea cuestiones de trato equitativo que el banco debería evaluar antes de llevar el modelo a producción. En Argentina, la Ley 23.592 de actos discriminatorios incluye el sexo entre los motivos protegidos (no menciona la edad); la Ley 24.240 de Defensa del Consumidor (art. 8 bis) obliga a los proveedores a garantizar un trato digno y equitativo, y las normas del BCRA sobre Protección de los Usuarios de Servicios Financieros reconocen el derecho a condiciones de trato equitativo **[CITA: verificar texto vigente de cada norma]**. Ninguna de estas normas regula de forma específica el uso de variables en modelos de *scoring*, y su aplicación a este caso excede el alcance de la tesis. En un sistema que solo prioriza revisiones, y no aprueba ni rechaza créditos, la cuestión es menos sensible; pero conviene saber cuánto depende el modelo de estas variables [limitación 9].

Sin edad ni sexo, el modelo pierde **1,0 punto de captura** (41,0% contra 42,0%) y lo hace en los 19 meses, por lo que la pérdida es sistemática. Pero es chica, del orden de la que implica validar fuera de tiempo, y la versión sin estas variables sigue muy por encima de la regresión logística. Las demás variables mantienen su orden de importancia. **El modelo no depende de los atributos demográficos**: si el banco no pudiera usarlos, la versión sin ellos es una alternativa viable con un costo de alrededor de un punto de captura. En esta tesis se mantiene el modelo principal con ambas variables, y la sección 5.7 discute qué efecto tiene la edad en el score.

---

## 5.7 Qué variables explican el riesgo

### Método: valores SHAP

Un modelo de *boosting* combina cientos de árboles y no tiene coeficientes que se puedan leer directamente, como los de una regresión. Para entender qué aprendió se usaron los **valores SHAP** (*SHapley Additive exPlanations*) **[CITA: Lundberg y Lee, 2017; Lundberg et al., 2020]**. Para cada cliente y cada mes, SHAP reparte el score entre las variables: el score es igual a un valor base (el promedio del modelo) más la suma de los aportes de cada variable. Un aporte positivo indica que esa variable, con el valor que tiene ese cliente, empuja el score hacia la mora; uno negativo, hacia el cumplimiento.

Los aportes están en **log-odds**, la escala interna del modelo. Para leerlos conviene recordar que una diferencia de aporte de *d* entre dos clientes equivale a multiplicar las chances (*odds*) de mora por *e^d*, con el resto de las variables iguales: una diferencia de 0,7 duplica las chances, y una de 1,1 las triplica. Como el score no está calibrado (sección 5.1), estas magnitudes sirven para comparar clientes entre sí, no para obtener probabilidades.

Se calcularon los valores SHAP exactos para árboles (*TreeSHAP*) del modelo principal sobre una muestra del 2% de los clientes de test (115.893 filas de 8.162 clientes, con 7,7% de positivos). Se verificó que, en cada fila, el valor base más la suma de los aportes reproduce el score del modelo. Se reportan dos resúmenes:

- **Importancia:** el promedio del valor absoluto del aporte de cada variable, que indica cuánto mueve el score en promedio, en cualquier dirección.
- **Dependencia:** el aporte promedio según el valor de la variable, que muestra la forma del efecto.

**Figura 5.5.** Importancia de cada variable según SHAP: las 15 principales, con el sentido del efecto (`fig6_shap_importancia`).

**Figura 5.6.** Aporte al score según el valor de cada variable, para las 9 principales: aporte medio por tramo y banda entre los percentiles 10 y 90 (`fig7_shap_dependencia`).

### Dónde está la información: dentro y fuera de Santander

Si se agrupan las variables por su origen, **la mitad de la capacidad explicativa del modelo (50%) proviene de la relación del cliente con el resto del sistema financiero**: con cuántas entidades tiene deuda, de qué tipo y por cuánto. El comportamiento con Santander aporta el 37%; la edad y el sexo, el 10%; y la participación de Santander en la deuda total, el 3%.

Este resultado es el argumento central para usar la Central de Deudores completa. Un modelo construido solo con los datos internos del banco perdería la variable más importante del modelo y la mitad de la información con la que ordena a los clientes. La señal de alerta temprana que aporta el BCRA es, precisamente, **lo que el banco no ve desde su propia cartera** [1].

### Las variables principales

**1. Cantidad de entidades con las que el cliente tiene deuda fuera de Santander.** Es la variable más importante y su efecto es casi lineal. Un cliente que solo tiene deuda con Santander (42% de los casos) recibe un aporte de −0,55; con una entidad más, −0,15; con dos, +0,29; y con cinco o más, +0,94. Entre el primer grupo y el último, las chances de mora se multiplican por 4,5. Endeudarse en muchos lugares a la vez es la señal de riesgo más fuerte que encuentra el modelo: puede reflejar necesidad de financiamiento, o el uso de una línea para cubrir otra **[CITA: literatura sobre sobreendeudamiento / *credit stacking*]**.

**2. Meses seguidos en situación normal en Santander (últimos 6).** Tiene un efecto **umbral**. Los clientes con 6 meses seguidos en situación 1 (87%) reciben −0,24; los que tuvieron al menos un mes fuera de la situación normal en el semestre reciben alrededor de +0,70, sin importar si fueron uno o cinco meses. Lo que el modelo aprende es si hubo algún tropiezo reciente, no cuántos. Es la principal señal interna de Santander, y un ejemplo de la forma no lineal que la regresión logística no capta sin transformaciones (sección 5.3).

**3. Deuda con billeteras virtuales y fintech.** Tener deuda con una billetera o una *fintech* (16% de los casos) suma +0,47; no tenerla, −0,19; las chances de mora se multiplican por 1,9. En la misma línea, y con menos fuerza, tener deuda con **proveedores no financieros de crédito** (19%) suma +0,29 contra −0,14. Son fuentes de crédito de acceso más rápido y con menores requisitos, a las que recurren con más frecuencia clientes con necesidades de liquidez o con menor acceso al crédito bancario **[CITA]**.

**4. Edad.** Los clientes de 18 a 30 años suman +0,58; los de 30 a 50, prácticamente cero; los de 50 a 65, −0,30; y los mayores de 65, −0,40. Entre el grupo más joven y el mayor, las chances de mora difieren en un factor de 2,7. Es una variable inferida del número de documento, con las salvedades discutidas en la sección 5.6.

**5. Montos y su evolución.** Las variables de monto tienen pesos individuales menores, pero en conjunto son relevantes. Cuando dos variables traen la misma información —el monto real con Santander y su logaritmo—, el modelo reparte el aporte entre ambas, así que su peso conjunto es la suma de las dos. Tres patrones se destacan:

- **Deudas altas con Santander suben el riesgo.** El aporte es levemente negativo y estable hasta el séptimo decil de deuda, y crece en los tres deciles superiores, hasta +0,35 en el 10% de mayor deuda.
- **Que la deuda con otras entidades haya crecido es una señal de riesgo.** Dado el monto actual, el decil de la deuda en otras entidades **tres meses antes** tiene un efecto negativo: haber debido mucho antes baja el riesgo (−0,27 en el decil 10) y haber debido poco o nada lo sube (+0,14 a +0,22). Leído en conjunto con el monto actual, lo que el modelo penaliza es el crecimiento reciente del endeudamiento fuera del banco.
- **La variación de la deuda con Santander en tres meses no tiene un efecto monótono.** Las reducciones fuertes (más del 30%) bajan el riesgo, probablemente porque reflejan cancelaciones o pagos anticipados. El aporte más alto corresponde a reducciones leves, de alrededor del 8%, que podrían reflejar el pago de las cuotas sin cancelaciones adicionales; los aumentos tienen efectos chicos.

### Variables sin efecto

Siete variables tienen aporte nulo. Seis de ellas —la situación actual en Santander y en el sistema, la cantidad de entidades con deuda en situación 2 o peor y los indicadores de juicio— **valen lo mismo para toda la población del target B**, que por definición incluye solo a clientes en situación 1 en todo el sistema en el mes *t* (sección 5.5): su información ya está contenida en la definición de la población. La séptima, el indicador de tener deuda en otras entidades, es redundante con la cantidad de entidades (equivale a que esa cantidad sea mayor que cero), y el modelo usa directamente esta última. En el target C, que admite clientes en situación 2, la peor situación en el sistema pasa a ser la segunda variable más importante.

### Consistencia con otras medidas de importancia

El orden de las variables según SHAP coincide con el de la importancia por ganancia de XGBoost (anexo), que mide cuánto mejora el ajuste cada vez que un árbol usa la variable. Las cuatro primeras son las mismas en ambas medidas, solo con distinto orden entre la deuda con billeteras y los meses en situación normal. También coinciden con las de LightGBM y con las de la validación fuera de tiempo (sección 5.3), lo que indica que **el modelo aprende patrones estables** y no particularidades de una corrida.

### Cómo leer estos resultados

SHAP describe **cómo usa el modelo cada variable**, no relaciones causales. Que tener deuda con una billetera virtual sume riesgo no implica que endeudarse con una billetera cause la mora: indica que, entre clientes por lo demás parecidos, quienes tienen ese tipo de deuda caen en mora con más frecuencia. Para el uso del sistema de alertas, esta lectura es suficiente: permite explicar por qué un cliente aparece en la lista (por ejemplo, "tiene deuda con cinco entidades y con una billetera virtual, y tuvo un mes en situación 2 en el semestre"), lo que facilita la revisión por parte de los analistas de riesgo y compensa en parte la menor transparencia del *boosting* frente a una regresión.

---

## 5.8 Limitaciones de los resultados

Los resultados de este capítulo deben leerse teniendo en cuenta las siguientes limitaciones. Se agrupan según el aspecto que afectan.

### Sobre los datos

- **Historia corta.** El panel cubre 31 meses. Una vez aplicadas las ventanas del target y la historia mínima de 6 meses, quedan 19 meses de scoring para B y solo 10 meses de entrenamiento en la validación fuera de tiempo. Esto limita la evaluación temporal a tres meses de test, impide validar fuera de tiempo el target C y no alcanza para observar un ciclo económico completo [limitaciones 1, 2].
- **Granularidad de la Central de Deudores.** La información es mensual y clasifica a cada deudor por situación, no por días de atraso. La mora de "60 días o más" del target B se aproxima con dos meses consecutivos en situación 2 o peor; no se conoce la fecha exacta del incumplimiento [limitación 4].
- **Rezago de publicación.** Como la Central del mes *t* se publica hacia fines de *t+1*, las caídas en ese primer mes no son anticipables y la ventana efectiva de predicción se acorta un mes (sección 5.6) [limitación 5].
- **Inflación.** Los montos se deflactan con el CER, que es una aproximación al nivel general de precios. Los resultados no cambiaron entre montos nominales y reales, pero el período analizado no permite saber qué pasaría con más inflación o con horizontes más largos (sección 5.6) [limitación 3].
- **Población acotada.** El estudio incluye solo a personas humanas argentinas, mayores de edad, con deuda en Santander. Quedan afuera las personas jurídicas, los extranjeros y los clientes del banco sin financiamiento. Los resultados no deben extrapolarse a esos grupos.

### Sobre el diseño de la evaluación

- **La validación por CUIT es algo optimista.** Las cifras principales del capítulo provienen de esta validación, que evalúa en meses que el modelo vio durante el entrenamiento. La validación fuera de tiempo indica una pérdida de alrededor de un punto de captura, pero se basa solo en tres meses de test (sección 5.4).
- **El target C no es comparable en igualdad de condiciones.** Se entrenó con menos meses, abarca una sola fase del ciclo de morosidad, incluye clientes que ya están en situación 2 y no tiene validación fuera de tiempo. Sus resultados son una cota optimista (sección 5.5) [limitación 1].
- **Variables macroeconómicas.** El resultado de que la macro no aporta está condicionado a la historia disponible, y las series se tomaron con sus valores revisados, no con los que el banco veía en cada momento [limitaciones 6, 7, 8].
- **Recursos de cómputo.** Por limitaciones de memoria y tiempo, la búsqueda de hiperparámetros se limitó a 6 configuraciones sobre el 20% de los clientes de entrenamiento, la regresión logística se entrenó con el 25% de los clientes y el análisis SHAP se hizo sobre el 2% de los clientes de test. Las pruebas realizadas indican que estas restricciones no cambian las conclusiones: las configuraciones de hiperparámetros probadas dan resultados casi idénticos entre sí, y ni XGBoost ni la logística mejoran con más datos a partir de esos volúmenes (sección 5.3) [2.11].

### Sobre el uso del score

- **El score es un ranking, no una probabilidad.** Por la ponderación de la clase minoritaria en el entrenamiento, el score medio es unas 5 veces la tasa de morosos observada. Sirve para priorizar clientes, pero no para estimar pérdidas esperadas, provisiones o capital (sección 5.1) [2.15].
- **Variables demográficas inferidas.** La edad y el sexo no son datos declarados, sino que se infieren del CUIT, y su uso plantea cuestiones de trato equitativo que el banco debería evaluar. El modelo sin ellas pierde alrededor de un punto de captura (sección 5.6) [limitación 9].
- **Interpretación no causal.** Los resultados de SHAP describen cómo usa el modelo cada variable, no los mecanismos que causan la mora (sección 5.7).
- **Efecto de las acciones del banco.** El modelo aprende de la historia observada, que ya incluye las gestiones de cobranza y las decisiones comerciales que el banco tomó en su momento. No se puede medir cuántas de las caídas detectadas se habrían evitado actuando sobre la lista de alertas: eso requeriría un diseño experimental o datos de las acciones de gestión, que no están disponibles.

---

## 5.9 Síntesis

Este capítulo evaluó un sistema de alerta temprana que, a partir de la Central de Deudores del BCRA, ordena a los clientes de Santander en situación normal según su riesgo de caer en mora en los meses siguientes. Los resultados permiten extraer cinco conclusiones.

**Primero, el modelo concentra a los futuros morosos en una lista corta.** El 10% de los clientes con mayor score incluye al 42% de los que caerán en mora en los seis meses siguientes, 4,2 veces más que una selección al azar. De cada 100 alertas, unas 32 corresponden a clientes que efectivamente caen en mora, contra 7,6 si las alertas se eligieran al azar (sección 5.2).

**Segundo, el desempeño es estable en el tiempo.** La captura del top 10% se mantuvo entre el 40% y el 43% en los 19 meses evaluados, aunque la tasa de morosos del panel se duplicó y luego empezó a bajar. Entrenado solo con datos del pasado y evaluado en meses que no vio, el modelo pierde alrededor de un punto de captura (secciones 5.2 y 5.4).

**Tercero, el *boosting* supera a la regresión logística en todos los meses.** XGBoost captura 4,3 puntos más de morosos en el top 10% que la regresión logística, el modelo tradicional en *credit scoring*, y la diferencia se repite en los 19 meses. La ventaja se explica porque varias de las variables más importantes actúan con umbrales que un modelo lineal no capta. XGBoost y LightGBM son equivalentes, por lo que el resultado no depende de la implementación (sección 5.3).

**Cuarto, las decisiones de diseño no condicionan los resultados.** Agregar variables macroeconómicas, cambiar la forma de medir los montos, mover el inicio de la ventana o quitar la edad y el sexo cambian la captura en 1,3 puntos o menos. Los tres horizontes de predicción ordenan a los clientes de forma parecida, y el target B ofrece el mejor equilibrio entre anticipación y posibilidad de validación (secciones 5.5 y 5.6).

**Quinto, la mitad de la señal está fuera del banco.** La variable más importante es la cantidad de entidades con las que el cliente tiene deuda fuera de Santander, y en conjunto la información sobre el resto del sistema financiero —incluido el endeudamiento con billeteras virtuales y proveedores no financieros— explica la mitad de lo que el modelo usa para ordenar. Este resultado justifica el uso de la Central de Deudores: un sistema de alerta basado solo en la cartera propia perdería precisamente la información que anticipa el deterioro (sección 5.7).

En conjunto, los resultados muestran que la información pública del BCRA permite construir un sistema de alerta temprana útil para priorizar la gestión preventiva de la cartera. El alcance del trabajo deja abiertas varias líneas de continuidad, que se desarrollan en la sección 6.x: recalibrar el score para obtener una probabilidad de default, reevaluar las variables macroeconómicas y el target C con un panel más largo que abarque un ciclo completo, y medir el efecto de las acciones del banco sobre los clientes alertados.
