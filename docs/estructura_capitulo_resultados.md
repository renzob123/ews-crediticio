# Estructura del capítulo de resultados

Borrador del orden del capítulo, con la tabla o figura que sostiene cada sección y el mensaje que tiene que quedar. Las tablas salen de `05_tablas_resultados.py` (`resultados/tablas/`) y las figuras de `06_graficos.py` y `07_shap.py` (`resultados/graficos/`). Las cifras son del modelo principal (XGBoost, target B, validación por CUIT, sin macro) salvo que se indique otra cosa. El detalle de cada decisión está en `decisiones_metodologicas.md` (secciones entre corchetes).

La idea del orden: primero **qué tan bien funciona** el modelo (5.1-5.3), después **si el resultado es robusto** (5.4-5.6) y al final **qué aprendió** (5.7), con los límites en 5.8.

---

## 5.1 Cómo leer las métricas
- Por qué no alcanza con el AUC cuando hay 7,5% de morosos: PR-AUC, captura, precisión y lift en el top X% como métricas principales; AUC y Gini como secundarias para comparar con la literatura [2.14].
- Las métricas se calculan **por mes de scoring** y se promedian, con IC 95% por bootstrap por CUIT (100 réplicas) [2.11].
- El score es un **ranking, no una PD**: Brier y probabilidad media / tasa se reportan solo como diagnóstico [2.15].
- *Sin tabla ni figura: es una sección corta de definiciones.*

## 5.2 Desempeño del modelo principal
- **Tabla 5.1:** la fila del modelo principal de `tabla_corridas` (o una tabla chica con las métricas de 5.1).
- **Figura 5.1:** `fig2_captura_por_corte`.
- Mensaje: el 10% de clientes con score más alto concentra el **42,0%** de los morosos (lift **4,2×**; al azar sería 10%). Top 5%: 26,6%; top 20%: 61,3%. PR-AUC 0,308 [0,306; 0,311], AUC 0,805.
- Traducción operativa: de cada 100 alertas del top 10%, ~32 terminan en mora (precisión), contra 7,5 si se eligiera al azar.

## 5.3 Comparación de modelos
- **Tabla 5.2:** XGBoost, LightGBM y logística (filas de `tabla_corridas`) + las dos primeras filas de `comparaciones`.
- **Figura 5.2:** `fig1_modelos_por_mes`.
- Mensaje: XGBoost y LightGBM son **equivalentes** (+0,1 pts de captura, diferencia sin relevancia práctica); el boosting le gana a la logística en **los 19 meses** (−4,3 pts de captura, −0,027 de AUC). El resultado no depende de la implementación del boosting [2.11, 2.13e].
- Nota al pie: la logística se entrenó con el 25% de los CUITs por memoria [2.11].
- Comentar la forma de la figura: el PR-AUC sube y baja con la tasa de morosos del mes (panel inferior) y la captura es mucho más estable; por eso la captura es la métrica para comparar en el tiempo.

## 5.4 Estabilidad en el tiempo (validación fuera de tiempo)
- **Tabla 5.3:** filas OOT y CUIT de A y B + pares "Validación: OOT vs CUIT" de `comparaciones`.
- **Figura 5.3:** `fig3_oot_vs_cuit`.
- Mensaje: entrenando solo con el pasado y evaluando 6 meses después, el modelo pierde **~1 punto de captura** (A: −0,9; B: −1,3) en los mismos meses y clientes. La validación por CUIT es un poco optimista, pero el modelo es estable [2.13d, 2.13h].
- Explicar qué es OOT y el hueco entre train y test (para que la ventana del target no se superponga).

## 5.5 Horizonte de predicción (targets A, B y C)
- **Tabla 5.4:** una fila por target (CUIT; A y B también OOT).
- Mensaje: A (3 meses) ordena casi igual que B; C (12 meses) da métricas más altas, pero en parte por la tasa de positivos (13,4%) y **sin validación OOT**, así que es una cota optimista. B queda como target principal por equilibrio entre anticipación y validación [2.13h, 2.13i].
- Advertir que el PR-AUC **no es comparable** entre targets con distinta tasa de positivos; comparar con lift.

## 5.6 Sensibilidades
- **Figura 5.4:** `fig4_sensibilidades` (resume todo en un gráfico).
- **Tabla 5.5:** `comparaciones` completa (en el cuerpo o en el anexo).
- Una subsección corta por cada una:
  - **Variables macro:** suman +0,6 pts validando por CUIT, pero casi nada fuera de tiempo (+0,2); con 31 meses de historia no hay variación macro suficiente para aprender. Decisión: modelo sin macro [2.7, 2.13d].
  - **Montos:** nominal, real (CER) y principal dan lo mismo, también OOT; los ratios solos pierden ~1,2 pts en todos los meses. Se mantienen reales + ratios por coherencia conceptual [2.13f, 2.13g].
  - **Ventana t+1 vs t+2:** empezar en t+1 ordena apenas mejor (+0,9 pts) pero incluye caídas que el banco ya no puede prevenir por el rezago de publicación. Se mantiene t+2 [2.2, 2.13i].
  - **Sin edad ni sexo:** −1,0 pts en todos los meses; el modelo no depende de atributos demográficos [limitación 9].

## 5.7 Qué variables explican el riesgo
- **Figura 5.5:** `fig6_shap_importancia` (peso y sentido de cada variable).
- **Figura 5.6:** `fig7_shap_dependencia` (cómo cambia el efecto según el valor).
- `fig5_importancia` (ganancia) puede ir al anexo como control: coincide en las primeras variables.
- Mensaje, en orden de peso [2.18]:
  1. Cantidad de entidades fuera de Santander: el efecto más fuerte y casi lineal (0 → −0,55; 5+ → +0,94).
  2. Meses seguidos en situación normal: efecto umbral; cualquier mes fuera de situación 1 en el semestre sube el riesgo, sin importar cuántos.
  3. Deuda con billeteras / fintech y con proveedores no financieros: suben el riesgo.
  4. Edad: los más jóvenes, más riesgo.
  5. Montos: deudas altas y deuda creciente en otras entidades suben el riesgo; bajar mucho la deuda lo reduce.
- Lectura de negocio: las señales tempranas están **fuera** del banco (endeudamiento en el sistema, fintech), lo que justifica usar la Central de Deudores completa y no solo la relación con Santander.
- Recordar que SHAP describe al modelo, no relaciones causales.

## 5.8 Limitaciones de los resultados
- Resumir las limitaciones de `decisiones_metodologicas.md` §3 que afectan la lectura de los resultados: historia corta (2), C sin OOT (1), granularidad mensual (4), rezago de publicación (5), macro sin ciclo completo (8), variables demográficas inferidas (9), scores no calibrados [2.15].

## 5.9 Síntesis
- Un párrafo con las 4-5 conclusiones: el modelo captura 42% de los morosos en el top 10%; es estable en el tiempo; el boosting supera a la logística siempre; las decisiones de diseño (macro, montos, ventana, demográficas) mueven ±1 punto; las señales principales vienen del endeudamiento fuera del banco.
- Puente a líneas futuras (§6 del documento de decisiones): recalibración a PD, panel más largo para la macro, OOT para C.

---

## Anexo sugerido
- Tabla completa de las 18 corridas (`tabla_corridas`).
- Hiperparámetros elegidos y resultados del tuning de cada corrida (`tuning.csv`).
- Métricas por mes de cada modelo (`metricas_por_mes.csv`).
- `fig5_importancia` (importancia por ganancia).
