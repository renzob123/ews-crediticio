# Resumen del trabajo: qué hicimos, qué problemas aparecieron y qué decidimos

Resumen personal del proyecto hasta el 2026-12-09. Para el detalle técnico de cada punto, ver `decisiones_metodologicas.md` (las referencias entre corchetes, como [2.14], apuntan a sus secciones). Los textos para la tesis están en `capitulo5_resultados.md` y `capitulo5_anexo.md`.

---

## 1. El objetivo en una frase

Construir un **sistema de alerta temprana (EWS)** que, cada vez que el BCRA publica la Central de Deudores, ordene a los clientes de Santander que están al día según su riesgo de caer en mora en los meses siguientes, para que el banco pueda actuar antes.

La idea central: el banco ya conoce los atrasos con su propia cartera. Lo que aporta la Central de Deudores es **la deuda del cliente en todo el sistema financiero**, algo que el banco no ve desde adentro [1].

---

## 2. Las etapas, en orden

| Etapa | Script | Qué hace | Fecha |
|---|---|---|---|
| Datos macro | `01_descargar_macro_bcra.py` | Baja series del BCRA (mora del sistema, tasas, tipo de cambio, CER) | oct–nov 2026 |
| Dataset | `02_construir_dataset.py` | Lee los archivos 24DSF, arma una fila por cliente y mes, con variables y targets | oct–nov 2026 |
| Split | `03_split.py` | Une la macro, deflacta montos, calcula deciles, separa train/test por CUIT y fuera de tiempo | oct–nov 2026 |
| Modelado | `04_modelado.py` | Entrena XGBoost, LightGBM y logística; ajusta hiperparámetros; calcula métricas | 19 nov – 2 dic |
| Tablas | `05_tablas_resultados.py` | Junta las 18 corridas y arma las comparaciones | 1 dic |
| Gráficos | `06_graficos.py` | Figuras del capítulo | 1 dic |
| Interpretación | `07_shap.py` | Valores SHAP del modelo principal | 1 dic |
| Redacción | `docs/` | Capítulo 5 completo en borrador y anexo | 2–9 dic |

Todo el código está en el repo público `ews-crediticio`. **Los datos nunca se suben**, porque tienen CUITs reales; tampoco se guardan scores por cliente.

---

## 3. Los datos

- **Fuente:** Central de Deudores del BCRA (archivos 24DSF). Se combinaron **dos archivos** que se superponen, para tener más historia: 31 meses en total. Se verificó que coinciden al 100% en los meses compartidos.
- **Población:** personas humanas argentinas, mayores de edad, con deuda en Santander (entidad 72). Quedan afuera empresas, extranjeros y clientes sin financiamiento.
- **Panel:** una fila por cliente y por mes. Unas **35 millones de filas** de **2,1 millones de clientes**.
- **Variables:** 41 en el modelo principal. Historial de situación en Santander y en el sistema, cantidad y tipo de entidades con deuda (bancos, billeteras, proveedores no financieros, etc.), montos (en pesos constantes, como ratios y como deciles), y edad y sexo inferidos del CUIT.

---

## 4. Las decisiones, una por una, con su justificación

### 4.1 Qué es "caer en mora": los tres targets [2.2]

| Target | Definición | Rol |
|---|---|---|
| A | Situación 2 o peor en 3 meses | Secundario |
| **B** | **Situación 2 o peor dos meses seguidos en 6 meses (~60 días)** | **Principal** |
| C | Situación 3 o peor en 12 meses | Secundario |

**Por qué B:** es el mejor equilibrio entre anticipación (6 meses para actuar), severidad (exige un deterioro que persiste, no un atraso puntual) y posibilidad de validarlo fuera de tiempo. A da menos tiempo para actuar; C no se puede validar fuera de tiempo.

### 4.2 La ventana empieza en t+2, no en t+1 [2.3]

**Problema:** la Central del mes *t* se publica a fines de *t+1*. Si un cliente aparece en situación 2 al cierre de *t+1*, ya tenía una cuota vencida antes de que el banco pudiera puntuarlo: el sistema no lo puede anticipar.

**Decisión:** la ventana del target arranca en *t+2*. Como control, se probó con *t+1*: ordena apenas mejor (+0,9 puntos), pero porque incluye casos más fáciles que ya no son prevenibles. **El costo de ser honesto con el rezago es menos de un punto.**

### 4.3 Inflación: deflactar con CER más ratios y deciles [2.4]

**Problema:** con inflación alta, $1.000 de deuda en 2024 no es lo mismo que en 2026.

**Decisión:** montos deflactados por CER (se eligió CER sobre IPC), más variables que no dependen de la inflación: participación de Santander en la deuda total y deciles de deuda dentro de cada mes.

**Qué mostraron los resultados:** nominal, real y principal dan lo mismo, incluso fuera de tiempo. Se mantuvo la versión real + ratios porque es la conceptualmente correcta y más robusta si hubiera más inflación. Los ratios solos pierden ~1,2 puntos: el tamaño de la deuda en pesos importa.

### 4.4 Target C como secundario [2.5]

**Problema:** con una ventana de 12 meses y 31 meses de datos, C solo se puede etiquetar para 13 meses, y no quedan meses para validarlo fuera de tiempo.

**Decisión:** C queda como secundario, solo con validación por CUIT. Más tarde (9 dic) vimos además que **C usa otra población** (admite clientes que ya están en situación 2) y que se entrenó con menos meses y en una sola fase del ciclo. Conclusión: C es una **cota optimista** y solo permite afirmar que alargar el horizonte no empeora el ordenamiento.

### 4.5 Filas del mismo cliente no son independientes [2.6]

**Problema:** un cliente aparece en muchos meses con datos muy parecidos. Si se las trata como independientes, las métricas parecen más precisas de lo que son.

**Decisión:**
- Entrenar con todas las filas (cada mes es una situación distinta del cliente).
- Ajustar hiperparámetros con validación cruzada **agrupada por CUIT**.
- Calcular las métricas **por mes de scoring** (como se usaría en la realidad) y promediarlas.
- Intervalos de confianza con **bootstrap por clientes**.

### 4.6 Variables macroeconómicas: primero sí, después no [2.7]

**Problema inicial:** el archivo macro tenía errores (datos faltantes como 0, series vacías, códigos equivocados). Se corrigió la descarga y se redujo a 10 series no redundantes, tomando siempre el último dato publicado al momento de puntuar.

**Qué mostraron los resultados:** la macro suma +0,6 puntos en la validación por CUIT, pero solo +0,2 fuera de tiempo. Interpretación: cuando el modelo ve los mismos meses en train y test, la macro funciona como "identificador del mes". Además vale lo mismo para todos los clientes de un mes, así que no puede cambiar el orden dentro de la lista.

**Decisión (25 nov):** **modelo principal sin macro.** Mismo desempeño real, más simple, no depende de series externas. Aclaración importante: no es que la macro no importe, sino que **con 31 meses no hay ciclo suficiente para aprovecharla**.

### 4.7 Evitar fuga de información [2.8]

**Regla:** todo lo que se aprende de los datos se ajusta solo con train; el test se usa una sola vez, al final. Los deciles por mes se calculan con todo el mes porque no usan el target y es la misma información que tiene el banco al puntuar.

### 4.8 Dos formas de validar [2.9]

- **Por CUIT:** los clientes de test nunca aparecen en train. Da 19 meses de evaluación, pero el modelo "conoce" esos meses.
- **Fuera de tiempo (OOT):** se entrena con los primeros meses y se evalúa en los últimos, dejando un **hueco** igual al tiempo que tarda en conocerse la etiqueta (6 meses en B). Replica el uso real.

**Resultado:** fuera de tiempo se pierde ~1 punto de captura. La validación por CUIT es algo optimista, pero el modelo es estable.

### 4.9 Qué modelo [2.11]

- **XGBoost como principal:** el más difundido en la literatura de riesgo.
- **LightGBM como control:** para mostrar que el resultado no depende de la implementación. Dio igual.
- **Regresión logística como base:** el estándar de la industria. Pierde 4,3 puntos en todos los meses.

### 4.10 Qué métricas usar [2.14]

**Problema:** con 7,6% de morosos, el AUC puede verse bien aunque la lista de alertas tenga muchos falsos positivos.

**Decisión:**
- **Principales:** captura, precisión y lift en el top 5/10/20%, y PR-AUC. Responden la pregunta del EWS: "si reviso a los N peores, cuántos morosos encuentro".
- **Secundarias:** AUC y Gini, solo para comparar con la literatura.
- **Diagnóstico:** Brier y score medio / tasa.

**Ajuste posterior (9 dic):** vos notaste que en las tablas el AUC seguía apareciendo primero. Se reordenó todo: métricas principales primero, AUC al final, y se aclaró que el AUC nunca se usó para elegir. El AUC sí es útil en un caso: comparar poblaciones con distinta tasa de morosos, porque no depende de ella.

### 4.11 El score es un ranking, no una probabilidad [2.15]

**Problema:** para que el modelo aprenda bien la clase minoritaria se le dio más peso (`scale_pos_weight`). Eso infla los scores: el score medio es ~5 veces la tasa real. El orden no cambia.

**Decisión (1 dic, tuya):** presentarlo como herramienta para **ordenar**, no como PD. La recalibración (isotónica o Platt) queda como línea futura. Es válido en una tesis decir "el análisis llega hasta acá, y esto se podría hacer después".

### 4.12 Edad y sexo [limitación 9]

**Problema:** son inferidos del CUIT, no declarados, y su uso en crédito plantea cuestiones de trato equitativo (Ley 23.592, Ley 24.240 art. 8 bis, normas del BCRA de protección de usuarios; ninguna regula el scoring en forma específica).

**Decisión:** se probó el modelo sin ellas: pierde 1,0 punto. Se mantienen en el modelo principal y se reporta la versión sin ellas como alternativa viable.

---

## 5. Las dificultades técnicas y cómo se resolvieron [4]

| Problema | Solución |
|---|---|
| **Memoria (16 GB)** al construir el dataset y al unir la macro | Procesar por bloques; todos los cambios de 02 en una sola pasada |
| **XGBoost se quedaba sin memoria** con todo train (23 M filas) | Memoria externa: los datos discretizados van a disco. Más lento (~3 h), mismos resultados |
| **LightGBM se quedaba sin memoria** | Lectura por tramos y construcción del dataset antes de entrenar |
| **Logística sin memoria** al entrenar y predecir | Entrenar con 25% de los clientes; predecir de a 500 mil filas. Se comprobó que con más datos no mejora |
| **Corridas largas** (5 a 7 h cada una) | Tuning con 6 configuraciones sobre el 20% de clientes; se comprobó que las configuraciones dan casi lo mismo |
| **Errores en las series macro** (faltantes como 0, series vacías) | Corregido en la descarga; faltantes quedan vacíos |
| **Huecos en series del BCRA** (202601, 202609) | Quedan vacíos; se documentan |
| **La PC se cortaba** (hibernación, otros programas usando memoria) | `--reusar-tuning` y `--solo-evaluar` para no repetir pasos ya hechos |

---

## 6. Errores propios que detectamos y corregimos

Conviene tenerlos presentes, porque muestran que el proceso fue revisado:

1. **Sensibilidad de montos con la validación equivocada (26 nov):** se corrió primero con validación por CUIT, cuando la decisión decía OOT (que es donde la inflación importa). Se repitió con OOT; la conclusión no cambió.
2. **Población de C mal descripta (9 dic):** el documento decía que todos los targets parten de situación 1, pero C admite situación 2. Se corrigió en el documento y en el capítulo.
3. **C comparado como si estuviera en igualdad de condiciones (9 dic, lo marcaste vos):** se agregó que C se entrenó con menos meses y en una sola fase del ciclo.
4. **AUC presentado como métrica principal en las tablas (9 dic, lo marcaste vos):** se reordenó.
5. **Una frase sobre SHAP que no coincidía con los datos:** decía que el efecto de la cantidad de entidades "se estabiliza", y es casi lineal. Corregida.

---

## 7. Los resultados principales

| Pregunta | Respuesta |
|---|---|
| ¿Qué tan bien ordena? | El top 10% del score concentra el **42%** de los futuros morosos (4,2× el azar). De cada 100 alertas, ~32 son morosos reales, contra 7,6 al azar |
| ¿Es estable? | Captura entre 40% y 43% en los 19 meses, aunque la tasa de morosos se duplicó. Fuera de tiempo pierde ~1 punto |
| ¿Mejor que lo tradicional? | XGBoost le gana a la logística por **4,3 puntos** en los 19 meses. LightGBM da igual que XGBoost |
| ¿Dependen los resultados de las decisiones de diseño? | No: macro, montos, ventana y edad/sexo mueven la captura **1,3 puntos o menos** |
| ¿Qué variables pesan? | La **mitad** de la señal viene del resto del sistema financiero. La variable más importante es la cantidad de entidades fuera de Santander (5 o más contra ninguna multiplica las chances de mora por 4,5); después, meses en situación normal en Santander (efecto umbral), deuda con billeteras/fintech (×1,9) y edad |

**El argumento central de la tesis:** un EWS armado solo con datos internos perdería la variable más importante y la mitad de la información. Eso justifica usar la Central de Deudores.

---

## 8. Limitaciones (para tener a mano)

1. **Historia corta:** 31 meses, no alcanza un ciclo completo.
2. **C sin validación fuera de tiempo:** solo es una cota optimista.
3. **Granularidad mensual:** la mora se infiere de la situación, sin días exactos.
4. **Rezago de publicación:** obliga a perder *t+1*.
5. **Inflación:** el CER es una aproximación.
6. **Macro:** valores revisados, no los que veía el banco en su momento; con huecos.
7. **Población acotada:** solo personas humanas argentinas con deuda en Santander.
8. **Score no calibrado:** sirve para ordenar, no como PD.
9. **Edad y sexo inferidos:** plantean cuestiones de trato equitativo.
10. **SHAP no es causal.**
11. **No se mide el efecto de actuar:** la historia ya incluye las gestiones del banco.
12. **Recortes por cómputo:** se comprobó que no cambian las conclusiones.
13. **Código de entidad 150 clasificado como banco digital por error:** es HSBC Bank Argentina (confirmado: absorbido por Galicia el 23/06/2025, Com. "C" 100461); afecta a dos variables de peso muy bajo. Se decidió dejarlo como limitación, sin recorrer el pipeline.

---

## 9. Preguntas probables del jurado y cómo responderlas

- **"¿Por qué no usaron AUC como métrica principal?"** → Con 7,6% de positivos no refleja la calidad de la lista de alertas; se usó captura y PR-AUC. El AUC se reporta para comparar con la literatura.
- **"¿La validación por CUIT no es optimista?"** → Sí, y por eso se hizo validación fuera de tiempo: la diferencia es de ~1 punto.
- **"¿La logística perdió porque entrenó con menos datos?"** → No: XGBoost con 20% de los clientes y la logística con 5% dan lo mismo que con más datos.
- **"¿Por qué sacaron la macro?"** → Porque fuera de tiempo no aporta; con 31 meses no hay variación suficiente. No significa que la macro no importe.
- **"¿Se puede usar el score como probabilidad de default?"** → No sin recalibrar; queda como línea futura.
- **"¿No es discriminatorio usar edad y sexo?"** → Se probó sin ellas: pierde 1 punto. Si el banco no puede usarlas, la alternativa es viable.
- **"¿Por qué C da mejor?"** → Más positivos (infla PR-AUC), población que incluye clientes ya atrasados, y sin validación fuera de tiempo. No es comparable en igualdad de condiciones.
- **"¿Probaron otros hiperparámetros?"** → 6 configuraciones por corrida; todas quedan a menos de 0,01 de PR-AUC entre sí.

---

## 10. Dónde estamos y qué falta

**Hecho:**
- Pipeline completo, 18 corridas, tablas, gráficos y SHAP.
- Capítulo 5 completo en borrador (5.1 a 5.9) y anexo.
- PR #6 mergeado; PR #7 abierto con el capítulo 5.

**Pendiente tuyo:**
- Completar las **[CITA]** con bibliografía verificada (Lessmann et al. 2015, Lundberg y Lee 2017, Saito y Rehmsmeier 2015, Siddiqi, normativa).
- Revisar el tono del capítulo de corrido y quitar las referencias internas entre corchetes.
- Mergear el PR #7 cuando esté revisado.

**Posibles próximos pasos:**
- ~~Redactar el capítulo de metodología~~ → borrador en `capitulo4_metodologia.md` (2026-12-12). Pendiente tuyo: completar sus [CITA], el motivo de elegir CER sobre IPC y confirmar la numeración del capítulo.
- ~~Conclusiones~~ → borrador en `capitulo6_conclusiones.md` (2026-12-12). 6.1 ya alineada con la pregunta de 1.3. Pendiente tuyo: completar sus [CITA]. Las líneas futuras 4 (sumar datos internos del banco) y 5 (supervivencia) son propuestas nuevas, no decididas.
- ~~Introducción~~ → borrador en `capitulo1_introduccion.md` (2026-12-12): pregunta de investigación (1.3) y objetivo general + 6 específicos (1.4) **propuestos por Claude, a confirmar**; supone cap. 2 marco teórico y cap. 3 contexto (sin escribir).
- ~~Contexto~~ → borrador en `capitulo3_contexto.md` (2026-12-12) con `08_contexto.py` (tabla mensual + fig8). Hallazgo: el código 150 está mal clasificado como banco digital (limitación 13); se decidió dejarlo como limitación (2026-12-13).
- ~~Marco teórico~~ → borrador en `capitulo2_marco_teorico.md` (2026-12-13): 2.1 riesgo de crédito y definición de default (Basilea 90 días / NIIF 9 30 días, ubicando A, B y C entre ambos), 2.2 EWS, 2.3 scoring e información compartida, 2.4 logística y *boosting*, 2.5 métricas con desbalance, 2.6 validación, fuga y cambios en el tiempo, 2.7 interpretación y equidad, 2.8 aporte. **Todas las citas son sugeridas y sin verificar.** Con esto están los seis capítulos en borrador.
- ~~Pasar los textos a Word~~ → `python 11_exportar_word.py` genera `docs/word/tesis_borrador.docx` (2026-12-13). Pendiente tuyo: título, portada y formato de la facultad.
- ~~Resumen/abstract~~ → `resumen_abstract.md` (2026-12-13).
- Citas: `python 10_citas.py` genera `citas_pendientes.md` con todas las marcas. Las obras académicas ya están buscadas y citadas en APA (`bibliografia.md`, 2026-12-13); la normativa del BCRA, NIIF 9, INDEC y la literatura faltante se agregaron el 2026-12-15 (63 referencias en total). Quedan 7 [CITA] sin fuente y 4 [verificar]; lo más importante: leer Soules (2020, UTDT), el antecedente más cercano, para completar la comparación del cap. 2.8.
- ~~Agregar al repo la generación automática del anexo~~ → `09_anexo.py` (2026-12-13).
