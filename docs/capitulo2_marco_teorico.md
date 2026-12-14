# Capítulo 2. Marco teórico (borrador)

> Borrador de redacción. Los lugares marcados con **[CITA]** necesitan una referencia. Cuando la cita indica autores y año (por ejemplo, **[CITA: Friedman, 2001]**), es una **sugerida**: es una obra conocida del tema, pero hay que verificarla (título, año, edición, páginas) antes de incluirla en la bibliografía. Ninguna cita está chequeada contra la fuente. El capítulo presenta solo los conceptos que se usan en los capítulos 4 y 5; no pretende ser una revisión exhaustiva de la literatura.

---

## 2.1 Riesgo de crédito y pérdida esperada

El **riesgo de crédito** es la posibilidad de que un deudor no cumpla con sus obligaciones en los términos pactados **[CITA: Comité de Supervisión Bancaria de Basilea, principios para la gestión del riesgo de crédito]**. Desde los acuerdos de Basilea, su medición se organiza alrededor de la **pérdida esperada**, que se descompone en tres factores **[CITA: Basilea II, 2004]**:

- la **probabilidad de incumplimiento** (PD, *probability of default*) en un horizonte dado;
- la **pérdida en caso de incumplimiento** (LGD, *loss given default*), la proporción de la deuda que no se recupera;
- la **exposición al momento del incumplimiento** (EAD, *exposure at default*).

Este trabajo se ocupa solo del primer componente, y de una forma restringida: no estima la PD como probabilidad calibrada, sino un **ordenamiento** de los clientes según su riesgo (sección 4.9). Esa elección responde al caso de uso: para decidir a qué clientes revisar primero alcanza con ordenarlos bien.

### La definición de incumplimiento

El incumplimiento (*default*) no tiene una definición única. El marco de Basilea lo asocia a un atraso de más de 90 días en una obligación significativa o a la probabilidad de que el deudor no pague sin que la entidad ejecute garantías **[CITA: Basilea II, párrafo sobre definición de default]**. Las normas contables agregan un umbral anterior: la NIIF 9 presume que el riesgo de un crédito **aumentó significativamente** cuando tiene más de 30 días de atraso, lo que obliga a reconocer las pérdidas esperadas por toda su vida y no solo las de los doce meses siguientes **[CITA: NIIF 9, párrafos 5.5.3 y 5.5.11]**.

Las tres variables objetivo del trabajo se ubican entre esos dos umbrales (sección 4.4): el target A (situación 2 o peor, más de 31 días) coincide con el de la NIIF 9; el target C (situación 3 o peor, más de 90 días) con el de Basilea; y el target B, el principal, exige dos meses seguidos en situación 2 o peor, lo que aproxima un atraso de 60 días o más. La elección de un evento intermedio es habitual en los sistemas de alerta temprana, que buscan detectar el deterioro antes de que llegue al incumplimiento regulatorio **[CITA]**.

---

## 2.2 Sistemas de alerta temprana

El término **sistema de alerta temprana** se usa en dos literaturas distintas. En la macroeconomía designa los modelos que buscan anticipar crisis cambiarias o bancarias a partir de indicadores agregados **[CITA: Kaminsky, Lizondo y Reinhart, 1998]**. En la gestión de riesgo bancario, que es el sentido de este trabajo, designa los procesos que monitorean a los deudores vigentes para detectar señales de deterioro antes de que se produzca el incumplimiento **[CITA: literatura o guías supervisoras sobre *early warning* en carteras de crédito]**.

Un EWS de cartera minorista tiene tres componentes:

1. **señales**: la información que se observa periódicamente sobre cada cliente (pagos, uso de productos, endeudamiento);
2. **un modelo** que convierte esas señales en una medida de riesgo y un ordenamiento de los clientes;
3. **un proceso de acción**: qué hace la entidad con los clientes señalados (contacto, refinanciación, reducción de límites, seguimiento).

El valor del sistema depende de los tres. Un modelo que discrimina bien sirve de poco si las alertas llegan cuando ya no hay margen para actuar o si señala más clientes de los que el área de gestión puede atender. Por eso, en este trabajo, la ventana del target empieza después del rezago de publicación (sección 4.4) y la evaluación se centra en lo que captura una lista de alertas de tamaño acotado (sección 4.9). El tercer componente, la efectividad de las acciones, queda fuera del alcance (limitación 11, sección 5.8).

Los EWS se emparentan con los modelos de **gestión temprana de cobranzas** (*early collections*), que priorizan a los clientes con atrasos recientes según su probabilidad de regularizar **[CITA]**. La diferencia es el momento: el EWS actúa sobre clientes que todavía están al día.

---

## 2.3 Modelos de *credit scoring*

### Scoring de originación y de comportamiento

El *credit scoring* es el uso de modelos estadísticos para estimar el riesgo de crédito de un individuo a partir de sus características **[CITA: Hand y Henley, 1997; Thomas, Edelman y Crook, 2002]**. Se distinguen dos usos:

- el **scoring de originación** (*application scoring*), que evalúa a un solicitante al momento de pedir un crédito, con la información de la solicitud y de los burós;
- el **scoring de comportamiento** (*behavioural scoring*), que evalúa a los clientes vigentes a partir de su comportamiento reciente: cómo vienen pagando, cuánto deben, cómo usan sus productos **[CITA: Thomas, Edelman y Crook, 2002, capítulo sobre behavioural scoring]**.

Un EWS es, en esencia, un modelo de comportamiento que se aplica periódicamente a toda la cartera. Este trabajo comparte esa estructura (cada mes se puntúa de nuevo a todos los clientes en situación normal), con una particularidad: las variables no provienen de los datos internos del banco sino de la información que todo el sistema reporta al BCRA.

### Información crediticia compartida

La literatura económica sobre información crediticia sostiene que compartir datos entre prestamistas reduce la asimetría de información: el prestamista observa el endeudamiento y el historial de pago del cliente con otras entidades, lo que mejora la selección de deudores y disciplina su comportamiento de pago **[CITA: Pagano y Jappelli, 1993; Jappelli y Pagano, 2002]**. Esa información puede circular a través de **burós privados** o de **registros públicos** administrados por el banco central, como la Central de Deudores del BCRA **[CITA: Djankov, McLiesh y Shleifer, 2007]**. Hay trabajos que usaron datos del registro público argentino para medir cuánto mejora la predicción del incumplimiento al pasar de la información de una sola entidad a la de todo el sistema **[CITA: Powell, Mylenko, Miller y Majnoni, 2004 — verificar]**.

Este trabajo se apoya en esa idea, pero desde el punto de vista de una entidad que ya tiene sus propios datos: la pregunta no es si la información del sistema sirve para otorgar crédito, sino cuánto anticipa el deterioro de clientes que el banco ya tiene. La sección 5.7 mide qué parte de lo que usa el modelo viene de fuera del banco.

### Crédito *fintech* y nuevos acreedores

El crecimiento de las plataformas digitales de crédito abrió una literatura sobre su papel en el riesgo de los hogares: si atienden a clientes que los bancos no cubren, si sus deudores tienen más riesgo y si el endeudamiento con ellas anticipa problemas con otros acreedores **[CITA: literatura sobre *fintech lending* y riesgo, por ejemplo trabajos del BIS o de bancos centrales]**. En este trabajo, la deuda con billeteras virtuales y otros proveedores no financieros resultó una de las señales de riesgo más fuertes (sección 5.7).

---

## 2.4 Métodos de clasificación

### Regresión logística

La **regresión logística** modela el logaritmo de las chances (*log-odds*) de incumplimiento como una combinación lineal de las variables explicativas **[CITA: Hosmer, Lemeshow y Sturdivant, 2013]**:

$$
\log\frac{P(y=1\mid x)}{1-P(y=1\mid x)} = \beta_0 + \beta_1 x_1 + \dots + \beta_k x_k
$$

Es el estándar de la industria por su interpretabilidad (cada coeficiente indica cómo cambian las chances al cambiar una variable), su estabilidad y su aceptación por parte de los supervisores **[CITA: Siddiqi, 2017]**. Su limitación es la forma funcional: cada variable aporta de manera lineal y aditiva, salvo que el analista agregue a mano transformaciones e interacciones. En la práctica de *scoring* esto se compensa agrupando las variables en tramos (*binning*) y transformándolas con el peso de la evidencia (WoE) **[CITA: Siddiqi, 2017]**. En este trabajo se usa como modelo de referencia, con estandarización y codificación de categorías, pero sin *binning* (sección 4.8).

### Árboles de decisión y métodos de ensamble

Un **árbol de decisión** divide el espacio de variables en regiones mediante cortes sucesivos y asigna a cada región una predicción **[CITA: Breiman, Friedman, Olshen y Stone, 1984]**. Captura no linealidades e interacciones sin especificarlas, pero un árbol solo es inestable y tiende a sobreajustar. Los **métodos de ensamble** combinan muchos árboles para reducir ese problema: el *bagging* y los bosques aleatorios promedian árboles entrenados sobre muestras distintas **[CITA: Breiman, 2001]**, mientras que el *boosting* los construye en secuencia, cada uno corrigiendo los errores de los anteriores.

### *Gradient boosting*

El ***gradient boosting*** formula el *boosting* como una optimización: cada árbol nuevo se ajusta al gradiente de la función de pérdida evaluado en las predicciones del modelo acumulado, y se suma con un peso chico (la tasa de aprendizaje) **[CITA: Friedman, 2001]**. Para clasificación binaria la pérdida es la log-verosimilitud de la logística, de modo que el modelo produce, como la regresión logística, un valor en escala de *log-odds*, pero como suma de árboles en lugar de una combinación lineal.

Dos implementaciones dominan la práctica actual:

- **XGBoost** agrega regularización explícita sobre la complejidad de los árboles, una aproximación de segundo orden de la pérdida y algoritmos eficientes para encontrar los cortes en datos grandes **[CITA: Chen y Guestrin, 2016]**;
- **LightGBM** acelera el entrenamiento discretizando las variables en histogramas y haciendo crecer los árboles hoja por hoja **[CITA: Ke et al., 2017]**.

Los hiperparámetros principales son la cantidad de árboles, su profundidad (o cantidad de hojas), la tasa de aprendizaje, el tamaño mínimo de las hojas, la fracción de filas y columnas usada en cada árbol y la regularización. La cantidad de árboles suele fijarse con **parada temprana** sobre un conjunto de validación (sección 4.8).

### La evidencia comparativa

Los estudios que comparan métodos de clasificación en *credit scoring* sobre muchos conjuntos de datos encuentran que los ensambles, y en particular el *boosting*, superan en promedio a la regresión logística, aunque las diferencias varían según los datos y las métricas **[CITA: Baesens et al., 2003; Lessmann, Baesens, Seow y Thomas, 2015]**. También se señala que la ganancia de los métodos más complejos puede reducirse cuando la población cambia en el tiempo **[CITA: Hand, 2006]**, lo que justifica evaluar los modelos fuera de tiempo (sección 2.6). La comparación de la sección 5.3 replica este tipo de análisis en un caso concreto.

---

## 2.5 Evaluación de clasificadores con clases desbalanceadas

### Desbalance

En los problemas de riesgo de crédito los incumplimientos son una minoría: en este trabajo, alrededor del 7,5% de las observaciones del target principal. El desbalance afecta tanto al entrenamiento como a la evaluación **[CITA: Brown y Mues, 2012]**. En el entrenamiento, el modelo puede concentrarse en la clase mayoritaria; las respuestas habituales son dar más peso a la clase minoritaria o remuestrear los datos de entrenamiento, nunca los de evaluación **[CITA: He y Garcia, 2009]**. Este trabajo usa el peso de clase (sección 4.8).

### Curva ROC, AUC y Gini

La **curva ROC** grafica, para todos los umbrales posibles, la proporción de positivos detectados (sensibilidad) contra la proporción de negativos señalados por error. El **AUC** (área bajo esa curva) es la probabilidad de que un positivo elegido al azar reciba un score mayor que un negativo elegido al azar **[CITA: Fawcett, 2006]**. En riesgo de crédito se reporta también el **coeficiente de Gini** (o *accuracy ratio*), igual a 2·AUC − 1 **[CITA: Siddiqi, 2017]**.

El AUC no depende de la prevalencia, lo que lo hace útil para comparar el ordenamiento entre poblaciones con distinta tasa de morosos. Por la misma razón, con clases muy desbalanceadas puede ser alto aunque la lista de clientes señalados tenga muchos falsos positivos: una gran cantidad de negativos bien ordenados en la parte baja del ranking lo mejora, pero no ayuda al usuario del sistema, que solo mira la parte alta **[CITA: Saito y Rehmsmeier, 2015]**.

### Curva de precisión y sensibilidad

La **curva de precisión y sensibilidad** (*precision-recall*) grafica, para cada umbral, qué proporción de los señalados son positivos (precisión) contra qué proporción de los positivos fueron señalados (sensibilidad). Su área (PR-AUC, o precisión promedio) se concentra en la parte alta del ranking y tiene como referencia aleatoria la prevalencia, no 0,5 **[CITA: Davis y Goadrich, 2006; Saito y Rehmsmeier, 2015]**. La contracara es que depende de la prevalencia: dos meses con la misma capacidad de ordenar pero distinta tasa de morosos tienen PR-AUC distintos (sección 5.2).

### Métricas por corte: captura, precisión y *lift*

Cuando el modelo se usa para armar una lista de tamaño fijo, las métricas más directas son las que se calculan en un corte del ranking, por ejemplo el 10% de clientes con mayor score **[CITA: literatura sobre curvas de ganancia y *lift* en marketing y riesgo]**:

- **captura** (o tasa de detección): qué proporción de todos los morosos queda dentro del corte;
- **precisión**: qué proporción de los clientes del corte cae en mora;
- ***lift***: cuántas veces la precisión del corte supera a la tasa de morosos de la población.

Estas son las métricas principales del trabajo (sección 4.9), porque responden la pregunta operativa del EWS: si el banco revisa al 10% de sus clientes, cuántos de los problemas futuros encuentra.

### Calibración

Un modelo está **calibrado** cuando sus scores se pueden leer como probabilidades: entre los clientes con score 0,10, cae en mora alrededor del 10% **[CITA: Niculescu-Mizil y Caruana, 2005]**. La calibración se mide con el **puntaje de Brier** (el error cuadrático medio entre el score y el resultado) o con curvas de confiabilidad, y puede corregirse después de entrenar con métodos como la regresión isotónica o el escalado de Platt. Dar más peso a la clase minoritaria descalibra los scores aunque no altera el ordenamiento, por lo que este trabajo los usa solo como ranking (sección 4.9).

---

## 2.6 Validación y cambios en el tiempo

### Validación dentro y fuera de tiempo

Un modelo se evalúa sobre datos que no usó para entrenar. La forma más simple es separar una parte de las observaciones al azar. En datos de panel, donde un mismo cliente aparece muchas veces, la separación tiene que hacerse por cliente para que el modelo no se evalúe sobre personas que ya vio **[CITA: Roberts et al., 2017, sobre validación con datos agrupados]**. Aun así, entrenamiento y evaluación comparten los mismos meses: el modelo se evalúa en las mismas condiciones en que aprendió.

En riesgo de crédito se recomienda además la **validación fuera de tiempo** (*out-of-time*): entrenar con un período y evaluar en uno posterior, como ocurre al usar el modelo en la práctica **[CITA: Siddiqi, 2017; Anderson, 2007]**. La diferencia entre ambas validaciones mide cuánto se degrada el modelo cuando las condiciones cambian. Este trabajo usa las dos (sección 4.7).

### Fuga de información

Se llama **fuga de información** (*data leakage*) a cualquier situación en la que el modelo usa, al entrenar o al evaluar, información que no estaría disponible al momento de usarlo **[CITA: Kaufman, Rosset, Perlich y Stitelman, 2012]**. En problemas temporales las formas más comunes son incluir variables posteriores al momento de la predicción, calcular transformaciones (estandarizaciones, cortes de deciles, imputaciones) con datos de evaluación y, en paneles, dejar que el mismo individuo aparezca en entrenamiento y evaluación. Las secciones 4.3, 4.4 y 4.8 describen cómo se evitó cada una.

### Cambios en la población

Los modelos de *scoring* se entrenan con datos del pasado y se aplican al futuro, lo que supone que la relación entre las variables y el incumplimiento se mantiene. Esa estabilidad no está garantizada: cambian la composición de la cartera, la oferta de crédito, la situación económica y las políticas de la propia entidad **[CITA: Moreno-Torres et al., 2012, sobre *dataset shift*; Hand, 2006]**. En el sector se monitorea con indicadores como el índice de estabilidad poblacional (PSI) **[CITA: Siddiqi, 2017]**. El capítulo 3 muestra que el período analizado tuvo cambios fuertes tanto en la morosidad como en la composición de los acreedores, lo que hace especialmente relevante la validación fuera de tiempo.

### Variables macroeconómicas

Una forma de incorporar el ciclo económico a un modelo de comportamiento es agregar variables macroeconómicas **[CITA: Bellotti y Crook, 2009]**. En un corte de clientes de un mismo mes, esas variables son iguales para todos, por lo que solo pueden aportar a través del cambio entre meses o de su interacción con las variables individuales. Con pocos meses de historia, el modelo puede usarlas para reconocer el período más que para aprender una relación con el ciclo, un riesgo que se evalúa en la sección 5.6.

---

## 2.7 Interpretación de modelos

La regresión logística se interpreta a partir de sus coeficientes. Los modelos de ensamble no tienen una representación tan directa, lo que es un problema en riesgo de crédito: la entidad necesita entender qué está haciendo el modelo, explicar sus decisiones y detectar comportamientos indeseados **[CITA: EBA, 2020, sobre uso de *machine learning* en modelos internos; normativa o guía local si existe]**.

Las medidas más simples son las de **importancia global**: cuánto reduce la pérdida cada variable en los cortes en que se usa (ganancia) o cuánto empeora el modelo si se permutan sus valores **[CITA: Breiman, 2001]**. Indican qué variables pesan, pero no en qué sentido ni para qué clientes.

Los **valores SHAP** (*SHapley Additive exPlanations*) descomponen la predicción de cada observación en la contribución de cada variable, con base en el valor de Shapley de la teoría de juegos cooperativos **[CITA: Shapley, 1953; Lundberg y Lee, 2017]**. Para cada cliente, la suma del valor base y las contribuciones es igual al score del modelo. Agregando los valores SHAP sobre muchas observaciones se obtiene la importancia de cada variable (la media del valor absoluto) y la forma de su efecto (cómo cambia la contribución según el valor de la variable). Para modelos de árboles existe un algoritmo exacto y eficiente, TreeSHAP **[CITA: Lundberg et al., 2020]**, que es el que se usa en la sección 5.7.

Los valores SHAP describen **cómo usa el modelo** cada variable, no relaciones causales: que la cantidad de acreedores aumente el score no implica que endeudarse en otra entidad cause la mora. Además, cuando dos variables traen información parecida, el modelo puede repartir el efecto entre ellas **[CITA: Molnar, 2022]**.

### Equidad

El uso de atributos personales en modelos de crédito plantea cuestiones de trato equitativo, aun cuando mejoran la predicción **[CITA: literatura sobre *fairness* en *credit scoring*; normativa argentina citada en 5.6]**. Excluir esos atributos no garantiza por sí solo un trato equitativo, porque otras variables pueden estar correlacionadas con ellos, pero sí permite medir cuánto depende el modelo de ellos. Este trabajo reporta el modelo con y sin edad y sexo (sección 5.6).

---

## 2.8 Síntesis y aporte del trabajo

La literatura revisada ofrece los elementos de este trabajo: los modelos de comportamiento como base de un EWS, el valor de la información crediticia compartida, la ventaja de los métodos de *boosting* frente a la regresión logística, las métricas adecuadas para clases desbalanceadas y los métodos para interpretar modelos complejos. El aporte del trabajo está en combinarlos en un caso concreto con restricciones reales:

- usa la **Central de Deudores del BCRA como fuente principal** de un EWS de un banco, y mide qué parte del poder predictivo viene de la información del resto del sistema;
- diseña la variable objetivo a partir del **uso real**, incluido el rezago de publicación, y no de una definición estándar;
- evalúa en un período de **alta inflación y cambios fuertes en la morosidad y en los acreedores**, con validación fuera de tiempo;
- reporta métricas pensadas para la **operación de una lista de alertas** y la sensibilidad de los resultados a las principales decisiones de diseño.

**[CITA: si existen trabajos previos que usen la Central de Deudores para modelos de mora de personas humanas, citarlos aquí y marcar la diferencia; no se hizo una búsqueda sistemática.]**
