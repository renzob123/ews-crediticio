# Capítulo 3. Contexto (borrador)

> Borrador de redacción. Los lugares marcados con **[CITA]** necesitan una referencia bibliográfica o normativa; los marcados con **[verificar]** son datos institucionales que hay que confirmar en la fuente. Las cifras del sistema salen de las series del BCRA descargadas por `01_descargar_macro_bcra.py`; las de la población del estudio, de `08_contexto.py` (`resultados/contexto/`). La tabla de situaciones de deudores está hoy en la sección 4.2; en la versión final podría pasar a 3.2.

---

## 3.1 El crédito a las familias en el sistema financiero argentino

El sistema financiero argentino es chico en relación con el tamaño de la economía: el crédito al sector privado representa una proporción del producto muy inferior a la de otros países de la región **[CITA: BCRA, Informe de Estabilidad Financiera / Banco Mundial, crédito doméstico al sector privado en % del PIB]**. Dentro de ese crédito, las financiaciones a las familias se concentran en **préstamos personales y tarjetas de crédito**, de plazos cortos y tasas altas, mientras que el crédito hipotecario tuvo durante muchos años un peso reducido **[CITA]**. En las series del BCRA usadas en este trabajo, los préstamos personales y con tarjeta representaron entre el 28% y el 33% del crédito en pesos al sector privado entre 2024 y 2026.

Del lado de la oferta conviven entidades de naturaleza muy distinta:

- **bancos públicos**, nacionales, provinciales y municipales;
- **bancos privados** de capital nacional y extranjero, entre ellos Banco Santander Argentina, uno de los principales bancos privados del país **[CITA: ranking de entidades por préstamos o depósitos, BCRA]**;
- **bancos digitales**, entidades autorizadas como bancos que operan sin sucursales;
- **compañías financieras**, entidades reguladas que no captan depósitos a la vista y suelen especializarse en crédito al consumo;
- **proveedores no financieros de crédito**: empresas que otorgan financiamiento sin ser entidades financieras (cadenas comerciales, mutuales, cooperativas, emisoras de tarjetas no bancarias, empresas de crédito al consumo), que deben inscribirse en un registro del BCRA e informar a la Central de Deudores **[CITA: BCRA, Registro de Otros Proveedores No Financieros de Crédito]**;
- dentro de este último grupo, las **billeteras virtuales y empresas *fintech*** que otorgan crédito, de crecimiento muy rápido en los últimos años **[CITA]**.

Esta diversidad es la razón por la que el trabajo distingue el tipo de entidad acreedora (sección 4.5): un cliente con deuda solo en bancos no tiene el mismo perfil que uno que además se financia con una billetera virtual o un proveedor no financiero.

---

## 3.2 La Central de Deudores del Sistema Financiero

La Central de Deudores es una base de datos que el BCRA arma con la información que, por régimen informativo, le envían mensualmente las entidades financieras y los proveedores no financieros de crédito inscriptos **[CITA: BCRA, Régimen Informativo "Deudores del Sistema Financiero"]**. Para cada deudor y cada entidad informa el monto adeudado al cierre del mes y la **situación** en que la entidad clasificó al deudor, además de marcas como la gestión judicial o la refinanciación. **[verificar: umbral mínimo de deuda informada y qué marcas trae el archivo 24DSF.]**

La clasificación de deudores es una norma prudencial: obliga a cada entidad a encuadrar a sus clientes en seis situaciones según su capacidad de pago y a constituir **previsiones** crecientes según la situación **[CITA: BCRA, Clasificación de deudores; Previsiones mínimas por riesgo de incobrabilidad]**. Para la cartera de consumo y vivienda, la clasificación sigue casi exclusivamente los días de atraso (la tabla de equivalencias está en la sección 4.2). Las entidades pueden ser más estrictas que el mínimo, pero no menos, y hay reglas de **discrepancia** que limitan la distancia entre la clasificación que una entidad asigna a un cliente y la que le asignan las demás **[verificar]**.

La información se usa con varios fines:

- **supervisión**: permite al BCRA seguir la calidad de la cartera del sistema; las series de morosidad que se presentan en la sección 3.3 se construyen con ella;
- **otorgamiento de crédito**: cualquier entidad puede consultar la situación de un solicitante en todo el sistema, y la consulta individual por CUIT es pública en el sitio del BCRA **[CITA]**;
- **burós de crédito privados**, que la incorporan a sus informes y *scores* **[CITA]**.

Para este trabajo interesan tres características de la fuente. Primero, cubre **todo el sistema**: permite ver la deuda del cliente en todas las entidades y no solo en el banco, que es justamente lo que el banco no observa con sus datos internos (sección 4.1). Segundo, se publica con **rezago**: la información del mes *t* está disponible a fines de *t+1*, lo que determina el inicio de la ventana del target (sección 4.4). Tercero, es **mensual y por situación**: no informa los días exactos de atraso ni la fecha del incumplimiento, lo que obliga a definir la mora a partir de las situaciones (sección 4.4). Además del archivo de 24 meses usado aquí (24DSF), el BCRA publica la base completa del último mes; el archivo histórico es el que permite reconstruir la trayectoria de cada deudor.

---

## 3.3 El período analizado: expansión del crédito y suba de la morosidad

El panel cubre de febrero de 2024 a agosto de 2026 (31 meses), y los meses de *t* con filas van de julio de 2024 a mayo de 2026. Es un período de cambios macroeconómicos fuertes, que se resumen en el cuadro con datos del BCRA.

| Indicador | 2024 | 2025 | 2026 |
|---|---|---|---|
| Tasa de préstamos personales (TNA) | 127% (mar) → 88% (jul) | ~85% todo el año; 96% (dic) | 79% (ago) |
| BADLAR bancos privados (TNA) | 109% (ene) → 36% (may) | 26%–34%; 48% (ago–sep) | 21%–31% |
| Crédito real en pesos al sector privado (índice, abr-24 = 100) | 100 (abr) → 159 (dic) | 196 (dic) | 190 (ago) |
| Mora: cartera privada en situación 3 o peor | 1,9% (feb) → 1,5% (mínimo, oct) | 1,6% (ene) → 5,6% (dic) | 6,4% (feb) → 7,7% (ago) |
| Cartera privada en situación 2 | 1,1%–1,6% | 1,4% (ene) → 3,5% (nov) | 3,2% (mar) → 2,7% (ago) |

*Fuente: BCRA. El crédito real es el crédito en pesos al sector privado deflactado por el CER. Las series de situación de cartera no tienen dato publicado para enero de 2026.*

Se distinguen tres fases:

1. **Desinflación y expansión del crédito (2024).** Tras la devaluación de diciembre de 2023, la inflación bajó a lo largo de 2024 y las tasas de interés cayeron con fuerza **[CITA: INDEC, IPC; BCRA, Informe de Política Monetaria]**. El crédito en pesos al sector privado, en términos reales, pasó de su mínimo en abril de 2024 a crecer a ritmos de hasta 24% real en tres meses, y a fines de 2024 ya era un 59% mayor; los préstamos personales y con tarjeta ganaron participación. La morosidad del sistema siguió bajando y tocó su mínimo en octubre de 2024 (1,5% de la cartera privada en situación 3 o peor).
2. **Deterioro (2025).** Con un rezago de pocos meses respecto de la expansión, la morosidad empezó a subir a comienzos de 2025 y se aceleró a lo largo del año. La cartera en situación 2, que capta los atrasos recientes, pasó de 1,4% en enero a 3,5% en noviembre; la cartera en situación 3 o peor, de 1,6% a 5,6% en diciembre. En el medio hubo un cambio de régimen cambiario en abril (el tipo de cambio de referencia subió 11% en tres meses) y una suba transitoria de tasas entre agosto y octubre, con la BADLAR cerca de 48% **[CITA: BCRA, comunicaciones de abril de 2025; contexto preelectoral de octubre de 2025]**. El crecimiento real del crédito se fue frenando hasta casi detenerse.
3. **Estabilización de las nuevas caídas (2026).** La cartera en situación 2 empezó a bajar desde fines de 2025 (2,7% en agosto de 2026), mientras que la cartera en situación 3 o peor siguió subiendo hasta 7,7%. No son señales contradictorias: la situación 2 se renueva con los atrasos nuevos, mientras que la situación 3 o peor es un **stock** que acumula a los deudores que no se recuperan hasta que las entidades los dan de baja. El crédito real dejó de crecer y las tasas volvieron a bajar.

---

## 3.4 La población del estudio en ese contexto

La Figura 3.1 compara la morosidad del sistema con la tasa de positivos de los tres targets en la población del estudio, por mes de *t*.

![Figura 3.1](../resultados/contexto/fig8_contexto.png)

*Figura 3.1. (a) Porcentaje de la cartera al sector privado en situación 2 y en situación 3 o peor, según el BCRA. (b) Tasa de positivos de los targets A, B y C por mes de t, en la población del estudio. El evento de cada target ocurre entre t+2 y t+H+1, por lo que cada punto de (b) mira hacia adelante: el de abril de 2025 del target B describe caídas entre junio y noviembre de 2025.*

Los targets miden **caídas nuevas** de clientes que estaban al día, por lo que se parecen más a la situación 2 del sistema que al stock en situación 3 o peor. La tasa de positivos del target B se duplicó, de 4,5% para *t* = julio de 2024 a 9,2% para agosto de 2025, y después bajó hasta 7,0% para enero de 2026. Como la ventana de B mira de dos a siete meses hacia adelante, el máximo corresponde a caídas ocurridas entre octubre de 2025 y marzo de 2026, coincidente con el máximo de la situación 2 del sistema. El target A (más corto) sigue el mismo perfil, de 4,1% a 8,2% y de vuelta a 5,4% para abril de 2026; el target C, de 9,0% a 15,9%, solo puede etiquetarse hasta julio de 2025 y por lo tanto solo observa la fase de suba.

El cuadro siguiente describe a los clientes en situación 1 en todo el sistema (la población de los targets A y B) al principio, en el medio y al final del panel.

| | jul-24 | jul-25 | may-26 |
|---|---|---|---|
| Clientes en situación 1 | 1.477.269 | 1.557.785 | 1.381.879 |
| Con deuda en otras entidades | 53,4% | 58,4% | 62,1% |
| Cantidad media de entidades acreedoras | 1,93 | 2,08 | 2,13 |
| Con deuda en un banco público | 17,0% | 19,5% | 20,0% |
| Con deuda en otro banco privado | 28,4% | 30,5% | 29,8% |
| Con deuda en una compañía financiera | 3,2% | 4,9% | 4,8% |
| Con deuda en una billetera virtual | 9,5% | 16,3% | 25,8% |
| Con deuda en un proveedor no financiero | 18,4% | 19,6% | 17,4% |

*Fuente: elaboración propia sobre la Central de Deudores (`resultados/contexto/tabla_contexto_mensual.csv`). Los bancos digitales se omiten por el problema de clasificación descripto más abajo.*

Dos cambios se destacan. El primero es que los clientes del banco se endeudan cada vez en más lugares: la proporción con deuda fuera de Santander subió casi nueve puntos en menos de dos años. El segundo es el **crecimiento de las billeteras virtuales**: la proporción de clientes con deuda en una billetera casi se triplicó, de 9,5% a 25,8%, y no se detuvo durante la suba de la morosidad. Las dos variables están entre las más importantes del modelo (sección 5.7), lo que tiene una consecuencia para su uso: si el crédito de billeteras se vuelve masivo, tener deuda con una billetera podría dejar de distinguir a los clientes más riesgosos, y la relación que aprendió el modelo debería revisarse periódicamente.

**Un problema de clasificación de entidades.** La proporción de clientes con deuda en un banco digital cae de 3,8% a 1,6% entre mayo y junio de 2025, y en el mismo mes la de bancos privados sube de 29,3% a 30,4%. La caída se explica por una sola entidad, el código 150, que tenía unos 370.000 deudores en todo el sistema y deja de informar en junio de 2025. Por su tamaño no corresponde a un banco digital: según el listado del BCRA sería HSBC Bank Argentina, que fue adquirido por el Grupo Galicia y absorbido por el Banco de Galicia **[verificar código y fecha de la fusión; CITA]**. La lista de bancos digitales de `02_construir_dataset.py` lo incluye por error, de modo que hasta mayo de 2025 la variable `otras_tiene_banco_digital` mezcla clientes de bancos digitales con clientes de ese banco, y desde junio de 2025 esos clientes pasan a contar como deudores de un banco privado. El efecto sobre los resultados es acotado: `otras_tiene_banco_digital` es la variable 34 de 41 por ganancia (0,05% del total) y `otras_tiene_banco_privado` la 19 (0,7%) [limitación 13].

---

## 3.5 Implicancias para el trabajo

El contexto descripto condiciona la lectura de los resultados en cinco aspectos:

1. **El panel cubre una fase particular del ciclo.** Los 31 meses disponibles abarcan una expansión del crédito seguida de un deterioro, pero no un ciclo completo. Lo que el modelo aprende sobre la relación entre las variables y la mora corresponde a ese período; con una recesión prolongada o una crisis cambiaria la relación podría ser otra.
2. **La validación fuera de tiempo es exigente.** En el target B, el modelo fuera de tiempo se entrena con meses de *t* en los que la tasa de caídas venía subiendo y se evalúa en *t* = noviembre de 2025 a enero de 2026, cuando las caídas nuevas ya estaban bajando. Que el desempeño se mantenga (sección 5.4) es una prueba más fuerte que si el período de evaluación fuera parecido al de entrenamiento.
3. **La tasa de positivos varía mucho entre meses.** Va de 4,5% a 9,2% en el target B. Las métricas que dependen de la prevalencia, como el PR-AUC y la precisión, varían en consecuencia aunque la capacidad de ordenar sea similar, y por eso las comparaciones se hacen mes a mes y con métricas como la captura (sección 4.9).
4. **El target C solo observa la fase de suba.** Sus 13 meses de *t* etiquetados (julio de 2024 a julio de 2025) son todos de morosidad creciente, lo que se suma a la falta de validación fuera de tiempo para tratarlo como un target secundario (sección 4.4).
5. **La composición de los acreedores cambia.** El crecimiento de las billeteras y la reorganización de entidades (como la absorción del código 150) modifican el significado de las variables de tipo de entidad a lo largo del panel. Un modelo en producción tendría que revisar la clasificación de entidades y monitorear la distribución de estas variables.
