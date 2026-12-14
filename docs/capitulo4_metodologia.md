# Capítulo 4. Datos y metodología (borrador)

> Borrador de redacción. El detalle de cada decisión está en `decisiones_metodologicas.md`; las referencias entre corchetes (por ejemplo, [2.3]) apuntan a sus secciones y se sacan en la versión final. Los lugares marcados con **[CITA]** necesitan una referencia bibliográfica. La numeración del capítulo (4) es provisoria: se asume que los resultados son el capítulo 5.

---

## 4.1 Planteo del problema y caso de uso

El objetivo es construir un **sistema de alerta temprana** (EWS, por *early warning system*) que, cada mes, ordene a los clientes de Banco Santander Argentina que están al día según su riesgo de caer en mora en los meses siguientes, para que el banco pueda priorizar acciones preventivas antes de que el atraso ocurra.

El diseño parte de cómo se usaría el sistema en la práctica [1]. El Banco Central de la República Argentina (BCRA) publica la Central de Deudores del mes *t* aproximadamente a fines del mes *t+1*. En ese momento el banco puntúa a todos sus clientes que estaban en situación normal en *t* y obtiene una lista ordenada de mayor a menor riesgo. El banco ya conoce los atrasos de sus clientes con la propia entidad a través de sus procesos internos; lo que aporta la Central de Deudores es la **visión de la deuda del cliente en todo el sistema financiero**: con cuántas entidades se endeuda, de qué tipo son, cuánto debe en cada una y cómo viene pagando fuera del banco.

Este caso de uso condiciona tres elecciones metodológicas que se desarrollan en el capítulo: la ventana del target empieza en *t+2* y no en *t+1* (sección 4.4), las métricas se calculan mes a mes (sección 4.9) y el resultado del modelo es un ordenamiento y no una probabilidad de default (sección 4.9).

---

## 4.2 Fuente de datos

### La Central de Deudores del Sistema Financiero

La fuente principal es la **Central de Deudores del Sistema Financiero** del BCRA, en su versión de archivo histórico de 24 meses (24DSF) **[CITA: BCRA, Central de Deudores del Sistema Financiero, diseño de registro]**. Para cada mes, el archivo informa una fila por deudor (identificado por su CUIT/CUIL) y por entidad acreedora, con el monto adeudado y la **situación** del deudor en esa entidad.

La situación es la clasificación que cada entidad debe asignar a sus deudores según las normas del BCRA **[CITA: BCRA, Clasificación de deudores, texto ordenado]**. Para la cartera de consumo y vivienda, que es la relevante en este trabajo, la clasificación depende principalmente de los días de atraso:

| Situación | Denominación (cartera de consumo) | Atraso |
|---|---|---|
| 1 | Normal | hasta 31 días |
| 2 | Riesgo bajo | más de 31 y hasta 90 días |
| 3 | Riesgo medio | más de 90 y hasta 180 días |
| 4 | Riesgo alto | más de 180 días y hasta un año |
| 5 | Irrecuperable | más de un año |
| 6 | Irrecuperable por disposición técnica | — |

El archivo no informa los días de atraso exactos ni la fecha del incumplimiento, solo la situación al cierre de cada mes; los días de mora se infieren de la situación (limitación 4 en la sección 5.8).

### Combinación de dos archivos

Cada archivo 24DSF cubre 24 meses. Para extender la historia disponible, lo que es necesario para la validación fuera de tiempo, se combinaron **dos archivos superpuestos**: uno que abarca de febrero de 2024 a enero de 2026 y otro de septiembre de 2024 a agosto de 2026. Cada mes se toma del archivo más reciente que lo contiene, y el archivo anterior solo aporta los siete meses que el nuevo ya no trae. En los meses compartidos se verificó que los dos archivos coinciden en el 100% de los registros [4.2]. El resultado es una historia de **31 meses** (febrero de 2024 a agosto de 2026).

### Población

Se trabaja con los deudores que tienen deuda con **Santander** (entidad 72) y que cumplen además estas condiciones, inferidas del CUIT [10]:

- **personas humanas**: prefijos 20, 23, 24 o 27 (se excluyen las personas jurídicas);
- **argentinas**: número de documento menor a 90 millones (se excluyen los documentos asignados a extranjeros);
- **mayores de edad**: número de documento menor a 48 millones, que corresponde aproximadamente a los nacidos antes de 2008.

Para cada uno de estos clientes se reconstruye su deuda en **todas** las entidades del sistema, no solo en Santander. Quedan fuera del alcance las empresas, los extranjeros y las personas sin financiamiento en el banco; los resultados no deben extrapolarse a esas poblaciones.

### Datos macroeconómicos

Como fuente complementaria se descargaron series mensuales del BCRA (morosidad del sistema, tasas de interés, tipo de cambio, crédito al sector privado) y el **Coeficiente de Estabilización de Referencia (CER)**, que se usa para deflactar los montos [2.4, 2.7]. Su tratamiento se describe en las secciones 4.5 y 4.6.

---

## 4.3 Construcción del panel

### Unidad de observación

La unidad de análisis es el par **cliente × mes** (*t*): una fila por CUIT y por período, con la información disponible al cierre de *t* y la variable objetivo construida con los meses posteriores. Un mismo cliente aparece, por lo tanto, en muchos meses. Esta estructura replica el uso del sistema (cada mes se vuelve a puntuar a toda la cartera) y permite aprender de cada momento en que el cliente estuvo en situación normal, pero tiene consecuencias para la validación y la evaluación, que se tratan en las secciones 4.7 y 4.9 [2.6].

### Ventanas de historia fijas

Las variables que resumen la historia del cliente usan **ventanas fijas de 3 y 6 meses** hacia atrás desde *t* [2.1]. Se descartó usar toda la historia disponible o ventanas de 12 meses: con ventanas de largo variable, una misma variable significaría cosas distintas según el período (un cliente observado en 2024 tendría menos historia que uno observado en 2026), y la información de los primeros meses del archivo se mezclaría con la de los últimos. Por la misma razón se exige una **historia mínima de 6 meses**: solo se generan filas para los períodos en que las seis observaciones previas están dentro del archivo, de modo que todas las ventanas estén completas. Como consecuencia, el primer período con filas es julio de 2024.

### Dimensiones del panel

El panel final tiene **35.378.076 filas** (CUIT × período, de 202407 a 202605) de **2.110.047 clientes** [2.10]. No todas las filas tienen definida cada variable objetivo: depende de la condición de entrada de cada target y de que haya meses suficientes hacia adelante para observar su ventana (sección 4.4).

---

## 4.4 Variable objetivo

### Tres definiciones de mora

Se construyeron tres variables objetivo, que difieren en la severidad del evento y en el horizonte [2.2]:

| Target | Evento | Ventana | Población (condición en *t*) | Rol |
|---|---|---|---|---|
| A | Situación 2 o peor en alguna entidad (mora de más de 31 días) | 3 meses | situación 1 en todo el sistema | Secundario |
| **B** | **Situación 2 o peor en alguna entidad durante dos meses consecutivos** | **6 meses** | **situación 1 en todo el sistema** | **Principal** |
| C | Situación 3 o peor en alguna entidad (mora de más de 90 días) | 12 meses | situación 1 o 2 en todo el sistema | Secundario |

El evento se evalúa en **cualquier entidad del sistema**, no solo en Santander: un cliente que deja de pagar en otra entidad es una señal de alerta para el banco aunque todavía esté al día con él.

**El target B es el principal.** Como la Central de Deudores no informa los días de atraso y la situación 2 cubre de 31 a 90 días, exigir dos meses consecutivos en situación 2 o peor aproxima un atraso de 60 días o más y deja afuera los atrasos puntuales que se regularizan al mes siguiente. Con una ventana de 6 meses ofrece un equilibrio entre anticipación (tiempo para actuar), severidad del evento y posibilidad de validación fuera de tiempo. El target A ofrece menos anticipación y captura atrasos más leves; el target C, de mayor severidad y horizonte, no puede validarse fuera de tiempo con la historia disponible (ver más abajo).

### Rezago de publicación: la ventana empieza en *t+2*

La Central de Deudores del mes *t* se publica a fines de *t+1*, que es cuando el banco puntúa. Un cliente que aparece en situación 2 al cierre de *t+1* ya tenía una cuota vencida durante *t* o *t+1*, es decir, antes o en el mismo momento en que el sistema genera la alerta: esa caída **no es anticipable** y no tiene sentido premiar al modelo por detectarla [2.3].

Por eso la ventana de cada target empieza en *t+2* y termina en *t+H+1*, donde *H* es el horizonte:

- A: de *t+2* a *t+4*;
- B: de *t+2* a *t+7*, con los dos meses consecutivos dentro de la ventana;
- C: de *t+2* a *t+13*.

Las variables explicativas se toman siempre en *t* (la foto completa de la Central de Deudores de ese mes). Los clientes que caen en *t+1* y siguen en mora en *t+2* o después cuentan como positivos; no se excluye ninguna fila. Como análisis de sensibilidad se construyeron también los targets con la ventana convencional *t+1..t+H* (sufijo `_t1`), y se compara el desempeño de ambas definiciones en la sección 5.6.

### Meses disponibles y prevalencia

Cada target necesita observar su ventana completa hacia adelante, así que cuanto más largo el horizonte, menos meses *t* pueden etiquetarse. El cuadro resume lo disponible para cada target [2.10]:

| Target | Filas válidas | % de positivos | Meses de *t* etiquetados |
|---|---|---|---|
| A (*t+2..t+4*) | 33,3 millones | 6,5% | 22 (202407–202604) |
| B (*t+2..t+7*) | 29,0 millones | 7,5% | 19 (202407–202601) |
| C (*t+2..t+13*) | 20,7 millones | 13,3% | 13 (202407–202507) |

El target C solo puede etiquetarse para 13 meses, todos en la misma fase del ciclo de morosidad, y no quedan meses suficientes para entrenarlo y validarlo fuera de tiempo. Además, su población incluye a clientes que ya están en situación 2 en *t*. Por estos motivos queda como target secundario y sus resultados se interpretan como una cota optimista [2.5].

---

## 4.5 Variables explicativas

### Grupos de variables

El modelo principal usa **41 variables**, todas calculadas con información disponible al cierre de *t*. Se agrupan en cinco bloques:

| Bloque | Variables | Descripción |
|---|---|---|
| Comportamiento en Santander | `sit_sant_t`, `sit_sant_t1`, `sit_sant_t2`, `sit_sant_t3`, `meses_consec_normal_sant_6m`, `meses_con_deuda_sant_3m`, `meses_con_deuda_sant_6m`, `judicial_sant_t` | Situación en el banco en *t* y en los tres meses previos; meses seguidos en situación normal (hasta 6); meses con deuda en las ventanas de 3 y 6 meses; si tiene deuda en gestión judicial |
| Deuda en otras entidades | `n_entidades_otras_t`, `peor_sit_otras_t`, `n_ent_sit2_otras_t`, `n_ent_sit3plus_otras_t`, `tiene_judicial_otras_t`, `tiene_deuda_otras` | Cantidad de otras entidades acreedoras, peor situación fuera de Santander, cantidad de entidades en situación 2 y en situación 3 o peor |
| Tipo de entidad acreedora | `otras_tiene_banco_publico`, `otras_tiene_banco_privado`, `otras_tiene_banco_digital`, `otras_tiene_financiera`, `otras_tiene_billetera`, `otras_tiene_prov_nofin`, `otras_n_tipos_entidad` | Si tiene deuda con cada tipo de entidad fuera de Santander y cuántos tipos distintos |
| Sistema total | `n_entidades_total_t`, `peor_sit_sistema_t`, `meses_con_deuda_sistema_3m`, `meses_con_deuda_sistema_6m`, `deuda_sistema_t5` | Cantidad total de entidades, peor situación en todo el sistema, meses con deuda en cualquier entidad y si ya tenía deuda en el sistema cinco meses antes (antigüedad) |
| Montos | 7 montos en pesos constantes y 6 ratios y deciles (detalle abajo) | Deuda con Santander y con otras entidades, en *t* y en *t−3* |
| Demográficas | `rango_edad_proxy`, `sexo_proxy` | Inferidas del CUIT (detalle abajo) |

Para clasificar a las entidades acreedoras por tipo se usó su código en la Central de Deudores: bancos públicos, bancos privados, bancos digitales, compañías financieras y billeteras virtuales; el resto de las entidades informantes se agrupan como proveedores no financieros de crédito **[CITA: BCRA, listado de entidades / registro de proveedores no financieros de crédito]**. La lista de códigos usada está en `02_construir_dataset.py`.

### Tratamiento de la inflación

Durante el período analizado la inflación argentina fue elevada, por lo que un mismo monto nominal de deuda no representa lo mismo al principio y al final del panel. Esto es relevante sobre todo para la validación fuera de tiempo: un modelo entrenado con montos de 2024 se aplica a montos de 2026, que pueden quedar fuera del rango observado en entrenamiento. Se adoptaron dos estrategias complementarias [2.4]:

1. **Deflactar los montos con el CER.** Los montos de deuda con Santander y con otras entidades, en *t* y en *t−3*, se expresan en pesos del último período del panel, usando el CER del propio mes de cada monto. Se derivan también sus logaritmos y la variación de la deuda con Santander en tres meses. Se eligió el CER, un índice que el BCRA publica diariamente a partir de la evolución del índice de precios al consumidor, en lugar de usar el IPC del INDEC en forma directa **[CITA: BCRA, CER]**. [Completar el motivo de la elección.]
2. **Variables que no dependen del nivel de precios:**
   - la **participación de Santander** en la deuda total del cliente (`share_sant`), en *t* y en *t−3*;
   - el **decil** del monto adeudado dentro de su propio mes, para la deuda con Santander y con otras entidades, en *t* y en *t−3*. El decil 0 corresponde a no tener deuda y los deciles 1 a 10 se calculan entre los clientes con deuda. Los cortes de cada mes se calculan con la población de los targets A y B (clientes en situación 1 en todo el sistema), para que un mismo decil signifique lo mismo en todos los períodos.

Como sensibilidad, el modelo se reentrenó con montos nominales, solo con montos reales y solo con ratios y deciles; los resultados se presentan en la sección 5.6.

### Variables demográficas

La edad y el sexo no figuran en la Central de Deudores, pero pueden inferirse del CUIT. El **rango de edad** se aproxima por el número de documento, que se asigna en forma correlativa a la fecha de nacimiento (18–30, 30–50, 50–65 y más de 65 años). El **sexo** se infiere del prefijo del CUIT (20 para varones, 27 para mujeres; los prefijos 23 y 24 se usan para ambos sexos y quedan como indeterminados). Ambas son aproximaciones y no datos declarados. Como su uso en decisiones de crédito puede plantear cuestiones de trato equitativo, se entrenó también una versión del modelo sin ellas (sección 5.6) [limitación 9].

---

## 4.6 Variables macroeconómicas

Se evaluó si el contexto macroeconómico mejora la predicción. Tras depurar las series descargadas (los datos no publicados venían como cero en vez de faltantes y varias series estaban vacías o mal codificadas) y eliminar las redundantes (los niveles en pesos correlacionan entre 0,97 y 0,999 entre sí porque reflejan sobre todo la inflación), se conservaron **10 variables** [2.7, 4.4]:

| Variable | Mes usado |
|---|---|
| Tasa de morosidad (situación 3 o peor) del sector privado | *t* |
| Proporción de cartera en situación 2 del sector privado | *t* |
| Variación de la morosidad en 3 meses | *t* |
| Variación de la situación 2 en 3 meses | *t* |
| Tasa de interés de préstamos de consumo de corto plazo | *t* |
| Tasa BADLAR de bancos privados | *t* |
| Diferencial entre tasa de consumo y BADLAR | *t* |
| Variación del tipo de cambio en 3 meses | *t* |
| Variación del crédito privado real (deflactado por CER) en 3 meses | *t−1* |
| Participación de los préstamos personales en la cartera | *t* |

Para evitar fuga de información, cada variable usa **el último dato publicado al momento del scoring** (fines de *t+1*). Se usa el valor de *t* si ya estaba publicado en ese momento y, si no, el de *t−1*. Los rezagos se determinaron comparando dos descargas sucesivas de las series. Los meses que el BCRA no publicó quedan como faltantes.

Las variables macroeconómicas toman el mismo valor para todos los clientes de un mes, por lo que no pueden cambiar el orden entre clientes dentro de un mismo mes salvo a través de interacciones con las variables individuales. Por eso se entrenaron modelos **con y sin ellas** y se compararon tanto en la validación por CUIT como fuera de tiempo. Como su aporte fuera de tiempo resultó nulo, el modelo principal no las incluye (sección 5.6) [2.13d].

---

## 4.7 Esquemas de validación

Se usan dos esquemas de validación, que responden preguntas distintas [2.9].

### Validación por CUIT

Los clientes se dividen al azar en un 80% para entrenamiento y un 20% para test, **a nivel de CUIT y no de fila**: todas las filas de un mismo cliente quedan del mismo lado. Si la división se hiciera por fila, el modelo vería en entrenamiento otros meses del mismo cliente que luego evalúa, con características casi idénticas, y las métricas serían optimistas. La división se estratificó por haber tenido alguna vez un evento del target C, para que la proporción de clientes con mora sea similar en ambos conjuntos. Resultan 28,3 millones de filas en entrenamiento y 7,1 millones en test (422.009 clientes) [2.10].

Este esquema evalúa la capacidad de generalizar a **clientes nuevos**, pero en los **mismos meses** que vio el modelo durante el entrenamiento. Es el que permite usar todos los meses disponibles y es el esquema de referencia para comparar modelos y variantes.

### Validación fuera de tiempo (OOT)

Para evaluar si el modelo conserva su capacidad predictiva en **meses futuros**, como ocurriría en producción, se divide además el panel en el tiempo en tres tramos:

- **test:** los últimos 3 meses con el target definido;
- **entrenamiento:** los meses cuya ventana del target termina a más tardar en el primer mes de test;
- **hueco:** los meses intermedios, que se descartan porque su variable objetivo se observa en meses que se superponen con el período de test.

El hueco evita que el modelo aprenda de eventos de mora ocurridos durante el período de evaluación. Su largo es igual al horizonte del target: para B, se entrena con los meses *t* de 202407 a 202504 (10 meses), se dejan 6 meses de hueco y se evalúa en 202511–202601. Para A se entrena con 16 meses y se evalúa en 202602–202604.

La validación OOT combina las dos divisiones: se entrena con los clientes de entrenamiento en los meses de entrenamiento y se evalúa con los clientes de test en los meses de test. Es la evaluación más exigente, ya que mide el desempeño sobre otras personas y en meses posteriores. No es posible para el target C: con su ventana de 12 meses, no quedan meses de entrenamiento antes del hueco.

---

## 4.8 Modelos

### Modelos comparados

Se comparan tres modelos [2.11]:

- **XGBoost** (modelo principal): *gradient boosting* sobre árboles de decisión **[CITA: Chen y Guestrin, 2016]**. Se eligió como principal por ser el método de *boosting* más difundido en la literatura de riesgo crediticio, donde los ensambles de árboles se ubican sistemáticamente entre los de mejor desempeño **[CITA: Lessmann et al., 2015]**.
- **LightGBM**: otra implementación de *gradient boosting* **[CITA: Ke et al., 2017]**, que se usa como control para verificar que los resultados no dependen de una implementación en particular.
- **Regresión logística** (modelo base): el estándar de la industria para modelos de *scoring*, interpretable y de referencia habitual en la literatura **[CITA: Siddiqi, 2017]**.

### Desbalance de clases

Con alrededor de 7,5% de positivos, los modelos de *boosting* se entrenaron dando más peso a la clase minoritaria (`scale_pos_weight`, igual al cociente entre negativos y positivos del conjunto de entrenamiento) y la logística con el parámetro equivalente (`class_weight="balanced"`). No se usó remuestreo. Las métricas siempre se calculan con la prevalencia real. La ponderación desplaza los scores hacia arriba sin alterar el orden entre clientes, lo que tiene consecuencias para su interpretación (sección 4.9) [2.15].

### Ajuste de hiperparámetros

Para los modelos de *boosting* se hizo una **búsqueda aleatoria** de 6 configuraciones sobre un espacio que incluye la profundidad de los árboles (o la cantidad de hojas en LightGBM), la tasa de aprendizaje, el mínimo de observaciones por hoja, la proporción de variables y de filas usadas en cada árbol y la regularización L2 **[CITA: Bergstra y Bengio, 2012]**. Cada configuración se evaluó con **validación cruzada de 3 particiones agrupadas por CUIT** (*GroupKFold*), de modo que en cada ronda se valida con clientes no vistos, con *early stopping* (se detiene tras 50 árboles sin mejora) y el **PR-AUC** como criterio de selección, por ser más exigente que el AUC con clases desbalanceadas. Por costo computacional, la búsqueda se hizo sobre una muestra del 20% de los clientes de entrenamiento. El modelo final se entrena con todo el conjunto de entrenamiento, con la mejor configuración y la cantidad promedio de árboles de las tres particiones. El espacio de búsqueda (máximo de 3.000 árboles) y las configuraciones elegidas figuran en el anexo (tablas A.2 y A.3).

La regresión logística no se ajustó (regularización fija C = 1, que con millones de filas tiene un efecto mínimo). Su preprocesamiento incluye el logaritmo de los montos, el recorte de valores extremos en los percentiles 0,5 y 99,5, la imputación con la mediana más un indicador de faltante, la estandarización y la codificación *one-hot* de las variables demográficas. Por limitaciones de memoria se entrenó con el 25% de los clientes de entrenamiento; pruebas con submuestras más chicas y más grandes indican que su desempeño no cambia con más datos (nota en la sección 5.3) [2.13e].

### Prevención de fuga de información

Se siguió una regla general: **todo lo que se aprende de los datos se ajusta solo con el conjunto de entrenamiento** y, durante el ajuste de hiperparámetros, solo con las particiones de entrenamiento de cada ronda [2.8]. El preprocesamiento de la logística está encapsulado en un *pipeline* ajustado solo con entrenamiento. El conjunto de test (por CUIT y OOT) se usa una única vez, al final. Los deciles de montos se calculan con todos los clientes de cada mes, incluidos los de test, porque no usan la variable objetivo y solo usan información de la foto de *t*, que es exactamente la que tiene el banco al momento de puntuar. La deflación por CER es una transformación fija que no aprende de los datos.

---

## 4.9 Evaluación

Las métricas de evaluación y su justificación se presentan en detalle en la sección 5.1. En síntesis [2.14]:

- **Métricas principales:** captura, precisión y lift en el 5%, 10% y 20% de clientes con mayor score, y PR-AUC. Responden la pregunta operativa del sistema: si el banco revisa a los N clientes de mayor riesgo, cuántos de los futuros morosos encuentra.
- **Métricas secundarias:** AUC y Gini, para comparar con la literatura.
- **Diagnóstico de calibración:** puntaje de Brier y cociente entre el score medio y la tasa observada.

Las métricas se calculan **por mes de scoring** (dentro de cada mes hay una sola fila por cliente) y se reporta la media entre meses, el desvío entre meses y un intervalo de confianza del 95% obtenido con un **bootstrap por clusters** que remuestrea clientes con todas sus filas (100 réplicas) **[CITA: Cameron, Gelbach y Miller, 2008]** [2.6]. Las comparaciones entre corridas se hacen solo sobre los meses de test comunes a ambas [2.16].

Por la ponderación de la clase minoritaria, el score **ordena** a los clientes pero no es una probabilidad de default. El sistema se presenta como una herramienta de ordenamiento; obtener una PD calibrada queda como línea de trabajo futuro [2.15].

---

## 4.10 Interpretación del modelo

Para entender qué aprendió el modelo principal se usan dos medidas complementarias:

- la **importancia por ganancia** de XGBoost, que mide cuánto mejora la función de pérdida cada variable al ser usada en los cortes de los árboles;
- los **valores SHAP** **[CITA: Lundberg y Lee, 2017; Lundberg et al., 2020]**, que descomponen el score de cada cliente en la contribución de cada variable. Se calcularon con el algoritmo exacto para árboles (TreeSHAP) sobre una muestra del 2% de los clientes de test (115.893 filas), y se resumen con la media del valor absoluto por variable y el valor medio por tramo de cada variable [2.18].

Ambas medidas describen cómo usa el modelo cada variable, no relaciones causales.

---

## 4.11 Corridas realizadas e implementación

El modelo principal es XGBoost para el target B, con validación por CUIT, montos reales más ratios y deciles, y sin variables macroeconómicas. A partir de él se hicieron corridas que cambian un elemento por vez, para que cada comparación aísle un efecto:

| Dimensión | Variantes |
|---|---|
| Modelo | XGBoost, LightGBM, regresión logística |
| Target | A, B, C |
| Validación | por CUIT, fuera de tiempo (A y B) |
| Ventana del target | *t+2* (principal), *t+1* (sensibilidad, B) |
| Montos | reales + ratios (principal), nominales, reales, solo ratios y deciles |
| Macro | sin (principal), con |
| Demográficas | con (principal), sin |

En total son 18 corridas, listadas en el anexo con sus hiperparámetros y tiempos.

Todo el procesamiento se implementó en Python (pyarrow, pandas, scikit-learn, XGBoost y LightGBM) en una computadora personal de 16 GB de memoria. El volumen del panel (35 millones de filas) obligó a procesar los archivos por bloques y a entrenar los modelos de *boosting* con los datos en disco (memoria externa), sin efecto sobre los resultados [4.1]. El código está disponible en un repositorio público; los datos no se publican porque contienen identificadores de personas reales.
