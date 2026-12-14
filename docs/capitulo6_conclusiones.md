# Capítulo 6. Conclusiones (borrador)

> Borrador de redacción. Las referencias a secciones (4.x, 5.x) apuntan a los capítulos de metodología y resultados. La sección 6.1 sigue la pregunta y los objetivos propuestos en la introducción (secciones 1.3 y 1.4); si se cambian, hay que ajustarla. Los lugares marcados con **[CITA]** necesitan una referencia bibliográfica.

---

## 6.1 Respuesta a la pregunta de investigación

Esta tesis se preguntó en qué medida la información de la Central de Deudores del BCRA permite anticipar, con la antelación necesaria para actuar, el deterioro crediticio de los clientes de un banco que se encuentran en situación normal (sección 1.3). Para responderla se desarrolló y evaluó un sistema de alerta temprana basado solo en información disponible al momento de puntuar. La respuesta es afirmativa, con matices que conviene precisar; las cuatro preguntas específicas se responden en la sección 6.2.

El sistema desarrollado ordena cada mes a los clientes de Santander en situación normal según su riesgo de caer en una mora de aproximadamente 60 días o más entre dos y siete meses después. El 10% de los clientes con mayor score concentra el **42% de los futuros morosos**, cuatro veces más que una selección al azar, y ese desempeño se mantiene entre el 40% y el 43% en los 19 meses evaluados, en un período en que la tasa de morosos de la población se duplicó y luego empezó a bajar (secciones 5.2 y 5.4). El resultado se obtuvo con un diseño deliberadamente conservador: la ventana del target excluye las caídas que ya no son anticipables al momento de puntuar, la evaluación replica el uso mes a mes y la validación fuera de tiempo, entrenando solo con el pasado, reduce la captura en apenas un punto.

El matiz principal se refiere a qué es lo que el sistema entrega. El score es un **ordenamiento** y no una probabilidad de default: sirve para decidir a quién mirar primero, no para estimar pérdidas ni provisiones (sección 5.1). Y el ordenamiento, aunque bueno, dista de ser perfecto: de cada 100 alertas del top 10%, unas 68 corresponden a clientes que no caen en mora en el horizonte. El valor del sistema está en concentrar el esfuerzo de revisión, no en identificar con certeza a cada moroso.

---

## 6.2 Principales hallazgos

Los hallazgos del capítulo 5 se resumen en cuatro afirmaciones, que responden a las preguntas específicas de la sección 1.3 (la 1 se respondió en 6.1).

**1. La información del resto del sistema financiero es la señal más valiosa.** La mitad de la capacidad explicativa del modelo proviene de lo que el cliente hace fuera del banco: con cuántas entidades se endeuda, de qué tipo y por cuánto. La variable más importante es la cantidad de entidades acreedoras distintas de Santander, con un efecto casi lineal: con cinco o más, las chances de mora son 4,5 veces las de un cliente que solo debe al banco. El endeudamiento con billeteras virtuales y proveedores no financieros de crédito aparece como una señal específica de riesgo, distinta de la deuda bancaria (sección 5.7). Este resultado es el argumento central del trabajo: el banco ya conoce los atrasos con su propia cartera, y lo que la Central de Deudores agrega es justamente lo que no ve desde adentro.

**2. Los modelos de *boosting* superan a la regresión logística de manera consistente.** XGBoost captura 4,3 puntos más de morosos en el top 10% que la regresión logística, y la ventaja se repite en todos los meses y todos los cortes de la lista. La diferencia tiene una explicación concreta en la forma de las relaciones: varias de las variables más importantes actúan con umbrales (haber tenido algún mes fuera de la situación normal en el semestre, más allá de cuántos) que un modelo lineal no capta sin una ingeniería de variables manual. XGBoost y LightGBM dan resultados equivalentes (sección 5.3), lo que coincide con la evidencia comparativa de la literatura **[CITA: Lessmann et al., 2015]**.

**3. El resultado es robusto a las decisiones de diseño.** Ninguna de las variantes evaluadas —agregar variables macroeconómicas, medir los montos en términos nominales o reales, correr la ventana del target o quitar la edad y el sexo— modifica la captura en más de 1,3 puntos, una magnitud similar a la de validar fuera de tiempo y menor a un tercio de la ventaja del *boosting* sobre la logística (sección 5.6). Los tres horizontes de predicción (3, 6 y 12 meses) ordenan de forma parecida (sección 5.5).

**4. Con 31 meses de historia, el contexto macroeconómico no mejora la predicción.** Las variables macro suman una ganancia chica cuando el modelo se evalúa en meses que vio durante el entrenamiento, pero esa ganancia desaparece fuera de tiempo, lo que indica que funcionaban como un identificador del período más que como una señal generalizable (sección 5.6). El resultado no implica que el ciclo económico sea irrelevante para el riesgo de crédito, sino que un panel tan corto no tiene variación macroeconómica suficiente para aprovecharlo.

---

## 6.3 Aportes del trabajo

Además del modelo en sí, el trabajo deja algunos aportes metodológicos que pueden ser útiles para otros desarrollos con datos de la Central de Deudores.

- **Incorporar el rezago de publicación en la definición del target.** La Central del mes *t* se publica hacia fines de *t+1*. Empezar la ventana del target en *t+2* evita premiar al modelo por detectar caídas que ya ocurrieron cuando se lo puede usar. La sensibilidad muestra que la definición convencional (*t+1*) mejora la captura en 0,9 puntos, pero a costa de incluir casos no prevenibles: una mejora aparente que no se traduce en valor operativo (secciones 4.4 y 5.6).
- **Evaluar como se usa.** Las métricas se calcularon mes a mes, con una fila por cliente en cada mes y con intervalos de confianza por bootstrap por cliente, y se priorizaron las métricas operativas (captura, precisión y lift en el extremo de la lista) sobre el AUC. El trabajo muestra con datos concretos por qué el PR-AUC y la precisión no son comparables entre meses o targets con distinta tasa de morosos, mientras que la captura y el lift sí (secciones 4.9 y 5.1).
- **Validar fuera de tiempo con un hueco igual al horizonte.** El hueco entre entrenamiento y test reproduce el tiempo que tarda en conocerse la etiqueta y evita entrenar con información que en la práctica todavía no existe. La comparación entre las dos validaciones sobre exactamente las mismas filas de test permite medir cuánto se pierde por el paso del tiempo y no por un cambio en la muestra (secciones 4.7 y 5.4).
- **Tratar la inflación de forma explícita.** En un contexto de inflación alta, se combinaron montos deflactados por el CER con variables relativas (participación del banco en la deuda y deciles dentro de cada mes), y se evaluó la diferencia fuera de tiempo. En el período analizado deflactar no cambió los resultados, pero el procedimiento queda disponible para períodos o horizontes en que la inflación pese más (secciones 4.5 y 5.6).
- **Una tipología de acreedores.** La clasificación de las entidades informantes en bancos públicos, privados y digitales, financieras, billeteras y proveedores no financieros resultó informativa por sí misma: el tipo de acreedor anticipa el riesgo más allá de la cantidad de deudas (sección 5.7).

---

## 6.4 Implicancias para la implementación

Los resultados sugieren algunas pautas para un eventual uso del sistema en el banco.

- **El tamaño de la lista es una decisión operativa.** La captura crece con rendimientos decrecientes: el primer 5% de la lista reúne el 27% de los morosos, el top 10% el 42% y el top 20% el 61% (sección 5.2). El corte debería fijarse según la cantidad de clientes que el área de riesgo puede gestionar cada mes y según el costo relativo de una alerta que no se confirma frente al de un moroso no detectado.
- **El score sirve para priorizar, no para provisionar.** Mientras no se recalibre, no debe usarse para estimar pérdidas esperadas, provisiones ni capital (sección 5.1).
- **Explicar cada alerta.** Los valores SHAP permiten acompañar cada alerta con los motivos que la generan (por ejemplo, la cantidad de entidades, el uso de billeteras o un mes reciente fuera de la situación normal), lo que facilita la revisión por parte de los analistas y compensa en parte la menor transparencia del *boosting* frente a una regresión (sección 5.7).
- **Monitorear y reentrenar.** La validación fuera de tiempo muestra una pérdida chica, pero medida sobre pocos meses. En producción convendría seguir la captura mensual a medida que se conocen las etiquetas (con el rezago propio del horizonte: unos siete meses para el target B) y reentrenar periódicamente incorporando los meses nuevos.
- **Evaluar el uso de las variables demográficas.** La edad y el sexo, inferidos del CUIT, aportan alrededor de un punto de captura. Antes de llevar el modelo a producción, el banco debería evaluar si su uso es compatible con sus políticas y con las normas de trato equitativo; la versión sin ellas es una alternativa viable (sección 5.6).

---

## 6.5 Limitaciones

Las limitaciones del trabajo se detallan en la sección 5.8. Las más relevantes para las conclusiones son tres. Primero, la **historia corta** (31 meses), que restringe la validación fuera de tiempo a tres meses de test, impide validar en el tiempo el target de 12 meses y no alcanza para observar un ciclo económico completo. Segundo, la **población acotada** a personas humanas argentinas, mayores de edad, con deuda en un solo banco: los resultados no deben extrapolarse a empresas, a otros perfiles de clientes ni, sin una nueva validación, a otras entidades. Tercero, la imposibilidad de **medir el efecto de las acciones del banco**: el modelo aprende de una historia que ya incluye las gestiones de cobranza, y no se puede saber cuántas de las caídas detectadas se habrían evitado actuando sobre las alertas.

---

## 6.6 Líneas de trabajo futuro

1. **Recalibrar el score para obtener una probabilidad de default.** Ajustar sobre un tramo de datos no usado en el entrenamiento una regresión isotónica o una calibración de Platt **[CITA: Platt, 1999; Zadrozny y Elkan, 2002]**, y evaluarla con el puntaje de Brier, el cociente entre score medio y tasa observada y curvas de confiabilidad por mes. Como la tasa de morosidad cambia en el tiempo, la calibración debería revisarse periódicamente. Con una PD calibrada, el score podría usarse para estimar pérdidas esperadas.
2. **Extender el panel hasta cubrir un ciclo económico completo.** Con más historia se podría volver a evaluar el aporte de las variables macroeconómicas, entrenar y validar fuera de tiempo el target de 12 meses, y medir con más precisión la degradación del modelo con el paso del tiempo.
3. **Medir el efecto de las alertas.** Un diseño experimental (por ejemplo, gestionar solo una parte aleatoria de los clientes alertados) o el registro sistemático de las acciones de gestión permitiría estimar cuánta mora evita el sistema, que es en definitiva la medida de su valor para el banco.
4. **Combinar la Central de Deudores con información interna del banco.** Este trabajo usó solo información pública para aislar el aporte de la visión del sistema. Agregar datos internos (movimientos de cuenta, uso de tarjetas, ingresos acreditados) permitiría medir cuánto suma cada fuente y si la señal externa sigue siendo la principal.
5. **Modelar el momento de la caída.** En lugar de un evento binario dentro de una ventana, un enfoque de análisis de supervivencia permitiría estimar cuándo es más probable que ocurra la mora y adaptar la urgencia de cada alerta **[CITA: Bellotti y Crook, 2009]**.

---

## 6.7 Reflexión final

El sistema financiero argentino se volvió más fragmentado en los últimos años: junto a los bancos crecieron las billeteras virtuales, las *fintech* y los proveedores no financieros de crédito, y un mismo cliente puede endeudarse en varios de ellos a la vez **[CITA: BCRA, Informe de Inclusión Financiera o de Estabilidad Financiera]**. En ese contexto, la visión que cada entidad tiene de su propia cartera es cada vez más parcial. Este trabajo muestra que la Central de Deudores, una fuente pública que el BCRA publica todos los meses, contiene la información necesaria para anticipar buena parte del deterioro de los clientes antes de que se manifieste en la propia entidad, y que esa información puede convertirse en un sistema de alerta temprana con un desempeño estable y con alertas explicables.
