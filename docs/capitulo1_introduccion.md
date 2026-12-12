# Capítulo 1. Introducción (borrador)

> Borrador de redacción. Los objetivos y la pregunta de investigación son una **propuesta** construida a partir del trabajo realizado; hay que confirmarlos o ajustarlos. La estructura de capítulos de la sección 1.7 asume un capítulo 2 de marco teórico y un capítulo 3 de contexto, todavía no escritos. Los lugares marcados con **[CITA]** necesitan una referencia bibliográfica.

---

## 1.1 Contexto y motivación

La gestión del riesgo de crédito en un banco no termina cuando se otorga un préstamo. Durante toda la vida del crédito, la situación del deudor puede deteriorarse, y cuanto antes la entidad detecte ese deterioro, más opciones tiene para actuar: contactar al cliente, ofrecerle una refinanciación, ajustar sus límites o reforzar el seguimiento antes de que el atraso se consolide **[CITA: literatura sobre gestión temprana de cobranzas / *early collections*]**. Los **sistemas de alerta temprana** (EWS, por *early warning systems*) cumplen esa función: identifican, entre los clientes que todavía cumplen con sus pagos, a los que tienen más probabilidad de dejar de hacerlo, para concentrar en ellos la atención del área de riesgo.

La relevancia de anticipar el deterioro se refuerza con el marco contable vigente. La NIIF 9, aplicada por las entidades financieras argentinas por disposición del BCRA **[CITA: comunicación del BCRA que dispone la aplicación de la NIIF 9]**, exige reconocer pérdidas esperadas por toda la vida del crédito cuando se produce un **aumento significativo del riesgo** desde el otorgamiento, y no solo cuando el incumplimiento ya ocurrió **[CITA: NIIF 9, sección 5.5]**. Detectar a tiempo qué clientes se están deteriorando pasa a ser, además de una herramienta de gestión, una necesidad de la medición del riesgo.

Para construir un sistema de este tipo, un banco cuenta en primer lugar con la información de su propia cartera: cómo viene pagando el cliente, cuánto debe y cómo usa sus productos. Esa visión, sin embargo, es parcial. Un cliente puede seguir al día con el banco mientras se endeuda con otras entidades o empieza a atrasarse con ellas, y esa señal no aparece en los datos internos hasta que el problema llega a la propia entidad. La parcialidad es mayor en un sistema financiero como el argentino, donde en los últimos años, junto a los bancos tradicionales, crecieron los bancos digitales, las billeteras virtuales y los proveedores no financieros de crédito, y un mismo cliente puede tener deudas con varios de ellos a la vez **[CITA: BCRA, Informe de Inclusión Financiera o de Estabilidad Financiera]**.

La **Central de Deudores del Sistema Financiero**, que publica el BCRA, ofrece justamente esa visión del conjunto. Todos los meses informa, para cada deudor, su deuda y su situación crediticia en cada una de las entidades que le prestan, incluidos los proveedores no financieros que están obligados a informar **[CITA: BCRA, Central de Deudores]**. Se trata de una fuente pública, mensual y que abarca a todo el sistema, y por lo tanto un insumo natural para un sistema de alerta temprana. Al mismo tiempo, su uso con este fin plantea problemas propios: se publica con un mes de rezago, informa la situación del deudor y no los días de atraso, sus montos están expresados en pesos corrientes en un contexto de alta inflación, y su volumen (decenas de millones de registros por mes) exige un procesamiento cuidadoso.

---

## 1.2 Planteo del problema

Esta tesis aborda el problema desde la perspectiva de un banco concreto, Banco Santander Argentina. El caso de uso es el siguiente: cuando el BCRA publica la Central de Deudores de un mes, el banco puntúa a todos sus clientes que en ese mes estaban en situación normal en todo el sistema y obtiene una lista ordenada por riesgo, para priorizar acciones preventivas sobre los que tienen mayor probabilidad de caer en mora en los meses siguientes.

El banco ya conoce los atrasos de sus clientes con la propia entidad a través de sus procesos internos. Lo que se busca determinar es **cuánto puede anticipar el deterioro la información del resto del sistema financiero**, combinada con la que la misma Central informa sobre la relación del cliente con el banco, y si esa anticipación es útil en las condiciones reales de uso: con el rezago de publicación, sin conocer el futuro al entrenar y con una capacidad limitada para gestionar alertas.

---

## 1.3 Pregunta de investigación

La pregunta que guía el trabajo es:

> **¿En qué medida la información de la Central de Deudores del BCRA permite anticipar, con la antelación necesaria para actuar, el deterioro crediticio de los clientes de un banco que se encuentran en situación normal?**

De ella se derivan cuatro preguntas específicas:

1. ¿Qué proporción de los futuros morosos puede concentrarse en una lista de alertas de tamaño acotado, y cuán estable es ese desempeño en el tiempo?
2. ¿Mejoran los modelos de *boosting* sobre árboles de decisión a la regresión logística, el estándar de la industria, en esta tarea?
3. ¿Qué información explica el riesgo, y cuánto aporta la relación del cliente con el resto del sistema financiero frente a su comportamiento con el propio banco?
4. ¿Dependen los resultados de las decisiones de diseño: el horizonte de predicción, el tratamiento de la inflación, las variables macroeconómicas o los atributos demográficos?

---

## 1.4 Objetivos

### Objetivo general

Desarrollar y evaluar un sistema de alerta temprana que, a partir de la Central de Deudores del BCRA, ordene mensualmente a los clientes de un banco que se encuentran en situación normal según su riesgo de caer en mora en los meses siguientes, utilizando solo información disponible al momento de puntuar.

### Objetivos específicos

1. Construir un panel mensual de clientes a partir de la Central de Deudores, con variables que describan su comportamiento crediticio en el banco y en el resto del sistema financiero, incorporando el rezago de publicación de la fuente y el efecto de la inflación sobre los montos.
2. Definir variables objetivo de mora que sean accionables para el banco, con distintos horizontes de predicción y severidad.
3. Entrenar y comparar modelos de *boosting* (XGBoost y LightGBM) con un modelo de regresión logística de referencia.
4. Evaluar el desempeño con métricas adecuadas al uso operativo de una lista de alertas y con clases desbalanceadas, y validar su estabilidad en el tiempo mediante una validación fuera de tiempo.
5. Analizar la sensibilidad de los resultados a las principales decisiones de diseño: horizonte e inicio de la ventana del target, medición de los montos, variables macroeconómicas y variables demográficas.
6. Identificar qué variables explican el riesgo estimado por el modelo y cuantificar el aporte de la información sobre el resto del sistema financiero frente a la del propio banco.

---

## 1.5 Alcance

El estudio se limita a **personas humanas argentinas, mayores de edad, con deuda en Banco Santander Argentina**, observadas entre julio de 2024 y mayo de 2026 a partir de dos archivos históricos de la Central de Deudores que, combinados, cubren 31 meses. Quedan fuera del alcance las personas jurídicas, los extranjeros y los clientes del banco sin financiamiento.

El trabajo usa **solo información pública**: la Central de Deudores y, como complemento, series macroeconómicas del BCRA. No incorpora información interna del banco (movimientos de cuenta, ingresos, uso de productos), de modo de aislar lo que aporta la visión del sistema financiero.

El sistema se diseña como una herramienta de **ordenamiento** para priorizar la gestión preventiva. No estima probabilidades de default calibradas ni se propone para decisiones de otorgamiento, provisiones o capital. Tampoco evalúa el efecto de las acciones que el banco tome sobre los clientes alertados.

---

## 1.6 Aportes

El trabajo contribuye en tres planos.

- **Empírico:** muestra que, con información pública del BCRA, es posible concentrar en el 10% de la cartera con mayor riesgo a cerca del 42% de los clientes que caerán en mora entre dos y siete meses después, con un desempeño estable en el tiempo, y que la mitad de esa capacidad proviene de la relación del cliente con el resto del sistema financiero, en particular de la cantidad de acreedores y del endeudamiento con billeteras virtuales y proveedores no financieros.
- **Metodológico:** propone un diseño de evaluación ajustado al uso real de la Central de Deudores: una ventana del target que descuenta el rezago de publicación, métricas calculadas mes a mes y centradas en la lista de alertas, una validación fuera de tiempo con un hueco igual al horizonte del target y un tratamiento explícito de la inflación.
- **Práctico:** ofrece un esquema replicable por otras entidades con la misma fuente pública, junto con pautas para su implementación (tamaño de la lista, explicación de cada alerta, monitoreo y reentrenamiento). El código se encuentra disponible en un repositorio público **[agregar enlace en la versión final]**.

---

## 1.7 Estructura de la tesis

La tesis se organiza en seis capítulos. Después de esta introducción **[confirmar los capítulos 2 y 3]**:

- El **capítulo 2** presenta el marco teórico: el riesgo de crédito y los sistemas de alerta temprana, los modelos de *credit scoring*, los métodos de *boosting* y su comparación con la regresión logística, la evaluación de clasificadores con clases desbalanceadas y los métodos de interpretación de modelos.
- El **capítulo 3** describe el contexto: el sistema financiero argentino, la Central de Deudores del BCRA y la evolución de la morosidad en el período analizado.
- El **capítulo 4** desarrolla los datos y la metodología: la construcción del panel, las definiciones de mora, las variables, los esquemas de validación y los modelos.
- El **capítulo 5** presenta los resultados: el desempeño del modelo principal, la comparación entre modelos, la validación fuera de tiempo, los distintos horizontes, las sensibilidades y la interpretación del modelo.
- El **capítulo 6** expone las conclusiones, las implicancias para la implementación y las líneas de trabajo futuro.
