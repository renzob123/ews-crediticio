# Anexo del capítulo 5 (borrador)

> Tablas generadas a partir de `resultados/` (métricas agregadas; no contienen datos de clientes). Las cifras coinciden con las de `resultados/tablas/tablas.md`. Coma decimal.

---

## A.1 Detalle de todas las corridas

Se realizaron 18 corridas finales, cada una con su propio ajuste de hiperparámetros salvo donde se indica. La Tabla A.1 describe la configuración y los datos de cada corrida, y la Tabla A.2 sus métricas de test. Ambas comparten la numeración de la primera columna. Las métricas son la media de los meses de scoring, con intervalos de confianza del 95% obtenidos por bootstrap por CUIT (100 réplicas); su definición está en la sección 5.1.

Notas para leer las tablas:

- **Montos:** *principal* = montos deflactados por CER más ratios y deciles; *real* = solo deflactados; *nominal* = solo nominales; *ratios* = solo ratios y deciles (sección 5.6).
- **Train de la regresión logística:** 25% de los clientes de entrenamiento, por limitaciones de memoria (sección 5.3).
- **Horas:** duración total de la corrida (ajuste de hiperparámetros, entrenamiento y evaluación) en una PC con 16 GB de memoria. Las corridas 9 y 13 reutilizaron un ajuste de hiperparámetros ya hecho, por lo que su duración no es comparable con las demás.
- **PR-AUC y precisión** no son comparables entre corridas con distinta tasa de positivos (targets A, C y B_t1; sección 5.1).
- **Score medio / tasa:** diagnóstico de calibración; 1 indicaría un score calibrado (sección 5.1).

**Tabla A.1.** Corridas: configuración y datos.

| # | Modelo | Target | Valid. | Montos | Macro | Edad/sexo | Train (filas) | Test (filas) | Meses de test | % positivos | Horas |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | XGBoost | A (t+2..t+4) | CUIT | principal | no | sí | 26,6 M | 6,7 M | 22 (202407-202604) | 6,5% | 7,2 |
| 2 | XGBoost | A (t+2..t+4) | OOT | principal | no | sí | 19,7 M | 847 mil | 3 (202602-202604) | 5,9% | 4,8 |
| 3 | XGBoost | B (t+2..t+7) | CUIT | principal | no | sí | 23,2 M | 5,8 M | 19 (202407-202601) | 7,6% | 5,7 |
| 4 | XGBoost | B (t+2..t+7) | CUIT | principal | no | no | 23,2 M | 5,8 M | 19 (202407-202601) | 7,6% | 4,9 |
| 5 | XGBoost | B (t+2..t+7) | CUIT | real | no | sí | 23,2 M | 5,8 M | 19 (202407-202601) | 7,6% | 4,9 |
| 6 | XGBoost | B (t+2..t+7) | CUIT | nominal | no | sí | 23,2 M | 5,8 M | 19 (202407-202601) | 7,6% | 4,8 |
| 7 | XGBoost | B (t+2..t+7) | CUIT | ratios | no | sí | 23,2 M | 5,8 M | 19 (202407-202601) | 7,6% | 4,8 |
| 8 | XGBoost | B (t+2..t+7) | CUIT | principal | sí | sí | 23,2 M | 5,8 M | 19 (202407-202601) | 7,6% | 6,7 |
| 9 | LightGBM | B (t+2..t+7) | CUIT | principal | no | sí | 23,2 M | 5,8 M | 19 (202407-202601) | 7,6% | 0,3 |
| 10 | Logística | B (t+2..t+7) | CUIT | principal | no | sí | 5,8 M | 5,8 M | 19 (202407-202601) | 7,6% | 0,1 |
| 11 | Logística | B (t+2..t+7) | CUIT | principal | sí | sí | 5,8 M | 5,8 M | 19 (202407-202601) | 7,6% | 0,2 |
| 12 | XGBoost | B (t+2..t+7) | OOT | principal | no | sí | 12,3 M | 876 mil | 3 (202511-202601) | 7,3% | 2,5 |
| 13 | XGBoost | B (t+2..t+7) | OOT | real | no | sí | 12,3 M | 876 mil | 3 (202511-202601) | 7,3% | 0,8 |
| 14 | XGBoost | B (t+2..t+7) | OOT | nominal | no | sí | 12,3 M | 876 mil | 3 (202511-202601) | 7,3% | 2,0 |
| 15 | XGBoost | B (t+2..t+7) | OOT | ratios | no | sí | 12,3 M | 876 mil | 3 (202511-202601) | 7,3% | 1,8 |
| 16 | XGBoost | B (t+2..t+7) | OOT | principal | sí | sí | 12,3 M | 876 mil | 3 (202511-202601) | 7,3% | 2,9 |
| 17 | XGBoost | C (t+2..t+13) | CUIT | principal | no | sí | 16,6 M | 4,1 M | 13 (202407-202507) | 13,3% | 4,6 |
| 18 | XGBoost | B_t1 (t+1..t+6) | CUIT | principal | no | sí | 24,4 M | 6,1 M | 20 (202407-202602) | 6,5% | 6,5 |

**Tabla A.2.** Corridas: métricas de test (media por mes de scoring; IC 95% bootstrap por CUIT).

| # | Captura top 5% | Captura top 10% [IC 95%] | Captura top 20% | Precisión top 10% | Lift top 10% | PR-AUC [IC 95%] | AUC [IC 95%] | Gini | Brier | Score medio / tasa |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 26,4% | 41,3% [41,0; 41,5] | 60,4% | 26,9% | 4,13× | 0,267 [0,265; 0,269] | 0,800 [0,799; 0,802] | 0,601 | 0,179 | 6,0 |
| 2 | 24,8% | 38,6% [38,1; 39,1] | 57,3% | 22,6% | 3,86× | 0,221 [0,216; 0,225] | 0,783 [0,780; 0,785] | 0,566 | 0,189 | 6,7 |
| 3 | 26,6% | 42,0% [41,7; 42,3] | 61,3% | 31,7% | 4,20× | 0,308 [0,306; 0,311] | 0,805 [0,803; 0,806] | 0,609 | 0,174 | 5,2 |
| 4 | 25,9% | 41,0% [40,7; 41,2] | 59,9% | 30,9% | 4,10× | 0,297 [0,294; 0,299] | 0,796 [0,794; 0,797] | 0,591 | 0,177 | 5,3 |
| 5 | 26,5% | 42,0% [41,7; 42,2] | 61,2% | 31,7% | 4,20× | 0,307 [0,305; 0,310] | 0,804 [0,802; 0,805] | 0,608 | 0,175 | 5,2 |
| 6 | 26,6% | 42,1% [41,8; 42,3] | 61,3% | 31,8% | 4,21× | 0,308 [0,306; 0,311] | 0,805 [0,803; 0,806] | 0,610 | 0,175 | 5,2 |
| 7 | 25,7% | 40,8% [40,6; 41,1] | 60,2% | 30,8% | 4,08× | 0,296 [0,294; 0,299] | 0,798 [0,797; 0,800] | 0,597 | 0,178 | 5,3 |
| 8 | 27,1% | 42,6% [42,4; 42,9] | 61,7% | 32,1% | 4,26× | 0,315 [0,312; 0,317] | 0,807 [0,806; 0,808] | 0,614 | 0,172 | 5,1 |
| 9 | 26,7% | 42,1% [41,8; 42,4] | 61,4% | 31,8% | 4,21× | 0,310 [0,307; 0,312] | 0,805 [0,804; 0,806] | 0,610 | 0,174 | 5,1 |
| 10 | 23,3% | 37,8% [37,5; 38,0] | 56,8% | 28,5% | 3,78× | 0,261 [0,258; 0,263] | 0,778 [0,776; 0,779] | 0,555 | 0,186 | 5,5 |
| 11 | 23,3% | 37,8% [37,5; 38,1] | 56,8% | 28,5% | 3,78× | 0,261 [0,258; 0,264] | 0,778 [0,776; 0,779] | 0,556 | 0,185 | 5,4 |
| 12 | 24,7% | 39,0% [38,7; 39,5] | 57,9% | 28,7% | 3,90× | 0,271 [0,266; 0,276] | 0,787 [0,785; 0,790] | 0,573 | 0,194 | 5,5 |
| 13 | 24,8% | 39,1% [38,7; 39,5] | 57,9% | 28,7% | 3,91× | 0,271 [0,266; 0,276] | 0,787 [0,785; 0,790] | 0,573 | 0,183 | 5,3 |
| 14 | 24,6% | 39,0% [38,6; 39,5] | 57,9% | 28,7% | 3,90× | 0,270 [0,265; 0,275] | 0,787 [0,785; 0,790] | 0,574 | 0,185 | 5,3 |
| 15 | 23,7% | 37,8% [37,3; 38,2] | 56,5% | 27,7% | 3,78× | 0,258 [0,254; 0,263] | 0,780 [0,778; 0,783] | 0,560 | 0,189 | 5,4 |
| 16 | 24,8% | 39,2% [38,8; 39,7] | 57,9% | 28,8% | 3,92× | 0,273 [0,268; 0,278] | 0,787 [0,785; 0,790] | 0,574 | 0,204 | 5,7 |
| 17 | 27,6% | 43,3% [43,1; 43,5] | 62,6% | 57,4% | 4,33× | 0,539 [0,537; 0,543] | 0,828 [0,827; 0,830] | 0,656 | 0,155 | 2,9 |
| 18 | 27,5% | 42,8% [42,6; 43,1] | 62,0% | 28,0% | 4,28× | 0,280 [0,278; 0,282] | 0,806 [0,805; 0,808] | 0,613 | 0,174 | 5,9 |

---

## A.2 Hiperparámetros

Los modelos de *boosting* se ajustaron con una búsqueda aleatoria de 6 configuraciones dentro del espacio de la Tabla A.3, con validación cruzada de 3 particiones agrupadas por CUIT (todas las filas de un cliente caen en la misma partición) sobre el 20% de los clientes de entrenamiento. El criterio de selección fue el PR-AUC. En cada partición, la cantidad de árboles se fijó por *early stopping* (se detiene tras 50 árboles sin mejora, con un máximo de 3.000), y el modelo final se entrenó con todos los datos de entrenamiento usando el promedio de árboles de las particiones [2.11].

**Tabla A.3.** Espacio de búsqueda de hiperparámetros.

| XGBoost | Valores | LightGBM | Valores |
|---|---|---|---|
| `max_depth` (profundidad máxima) | 4, 6, 8, 10 | `num_leaves` (hojas por árbol) | 31, 63, 127, 255 |
| `learning_rate` (tasa de aprendizaje) | 0,05; 0,1 | `learning_rate` | 0,05; 0,1 |
| `min_child_weight` (mínimo por hoja) | 1, 10, 50 | `min_child_samples` (mínimo por hoja) | 100, 500, 2.000 |
| `colsample_bytree` (fracción de variables) | 0,6; 0,8; 1,0 | `feature_fraction` | 0,6; 0,8; 1,0 |
| `subsample` (fracción de filas) | 0,7; 1,0 | `bagging_fraction` | 0,7; 1,0 |
| `reg_lambda` (regularización L2) | 1, 10 | `lambda_l2` | 0, 1, 10 |

Los dos modelos usan `scale_pos_weight` (cociente entre negativos y positivos de entrenamiento) para compensar el desbalance de clases. La regresión logística se ajustó con regularización C = 1, sin búsqueda, porque con millones de filas la regularización casi no cambia el resultado; usa `class_weight="balanced"`, con el mismo efecto sobre la calibración [2.11].


**Tabla A.4.** Configuración elegida y dispersión del tuning (PR-AUC de validación cruzada de las 6 configuraciones probadas).

| # | Configuración elegida | Árboles | PR-AUC CV elegida | PR-AUC CV mín.–máx. (6 config.) |
|---|---|---|---|---|
| 1 | max_depth 6, learning_rate 0,05, min_child_weight 1, colsample_bytree 0,8, subsample 1, reg_lambda 1 | 828 | 0,2710 | 0,2663–0,2710 |
| 2 | max_depth 4, learning_rate 0,1, min_child_weight 1, colsample_bytree 0,6, subsample 1, reg_lambda 10 | 1228 | 0,2778 | 0,2720–0,2778 |
| 3 | max_depth 6, learning_rate 0,05, min_child_weight 1, colsample_bytree 0,8, subsample 1, reg_lambda 1 | 721 | 0,3156 | 0,3108–0,3156 |
| 4 | max_depth 6, learning_rate 0,05, min_child_weight 1, colsample_bytree 0,8, subsample 1, reg_lambda 1 | 723 | 0,3041 | 0,3001–0,3041 |
| 5 | max_depth 4, learning_rate 0,1, min_child_weight 1, colsample_bytree 0,6, subsample 1, reg_lambda 10 | 1074 | 0,3124 | 0,3077–0,3124 |
| 6 | max_depth 6, learning_rate 0,05, min_child_weight 1, colsample_bytree 0,8, subsample 1, reg_lambda 1 | 617 | 0,3129 | 0,3079–0,3129 |
| 7 | max_depth 4, learning_rate 0,1, min_child_weight 10, colsample_bytree 0,8, subsample 0,7, reg_lambda 10 | 1015 | 0,2999 | 0,2944–0,2999 |
| 8 | max_depth 6, learning_rate 0,05, min_child_weight 1, colsample_bytree 0,8, subsample 1, reg_lambda 1 | 783 | 0,3229 | 0,3183–0,3229 |
| 9 | num_leaves 63, learning_rate 0,05, min_child_samples 100, feature_fraction 0,8, bagging_fraction 1, lambda_l2 0 | 716 | 0,3162 | 0,3145–0,3162 |
| 10 | Regresión logística, C = 1 (sin tuning) | — | — | — |
| 11 | Regresión logística, C = 1 (sin tuning) | — | — | — |
| 12 | max_depth 4, learning_rate 0,1, min_child_weight 1, colsample_bytree 0,6, subsample 1, reg_lambda 10 | 816 | 0,2906 | 0,2832–0,2906 |
| 13 | max_depth 4, learning_rate 0,1, min_child_weight 1, colsample_bytree 0,6, subsample 1, reg_lambda 10 | 935 | 0,2889 | 0,2810–0,2889 |
| 14 | max_depth 4, learning_rate 0,1, min_child_weight 1, colsample_bytree 0,6, subsample 1, reg_lambda 10 | 774 | 0,2892 | 0,2812–0,2892 |
| 15 | max_depth 4, learning_rate 0,1, min_child_weight 1, colsample_bytree 0,6, subsample 1, reg_lambda 10 | 742 | 0,2802 | 0,2722–0,2802 |
| 16 | max_depth 6, learning_rate 0,05, min_child_weight 1, colsample_bytree 0,8, subsample 1, reg_lambda 1 | 593 | 0,2956 | 0,2884–0,2956 |
| 17 | max_depth 6, learning_rate 0,05, min_child_weight 1, colsample_bytree 0,8, subsample 1, reg_lambda 1 | 881 | 0,5513 | 0,5482–0,5513 |
| 18 | max_depth 4, learning_rate 0,1, min_child_weight 1, colsample_bytree 0,6, subsample 1, reg_lambda 10 | 1284 | 0,2871 | 0,2819–0,2871 |

La última columna muestra que **el resultado es poco sensible a los hiperparámetros**: en todas las corridas, las 6 configuraciones probadas quedan a menos de 0,01 de PR-AUC entre sí. Dos configuraciones se repiten como las mejores (profundidad 6 con tasa 0,05, y profundidad 4 con tasa 0,1 y más regularización), y en varias corridas quedaron prácticamente empatadas. Por eso, que la búsqueda se haya limitado a 6 configuraciones no debería cambiar las conclusiones (sección 5.8). Los valores de PR-AUC de esta tabla provienen de la validación cruzada sobre el 20% de los clientes de entrenamiento y no son comparables con los de test.

---

## A.3 Métricas por mes de scoring

La Tabla A.5 muestra el desempeño del modelo principal mes a mes, que es la base de las medias del capítulo, junto con la captura de los dos modelos alternativos de la sección 5.3. Es la versión en tabla de la Figura 5.2.


**Tabla A.5.** Métricas por mes de scoring del modelo principal (XGBoost, target B, validación por CUIT, sin macro) y captura del top 10% de los modelos alternativos.

| Mes *t* | Clientes | % positivos | Captura top 10% | Precisión top 10% | Lift top 10% | PR-AUC | AUC | Captura top 10% LightGBM | Captura top 10% logística |
|---|---|---|---|---|---|---|---|---|---|
| 202407 | 295.627 | 4,5% | 40,4% | 18,2% | 4,04× | 0,188 | 0,774 | 40,5% | 36,6% |
| 202408 | 296.335 | 4,8% | 41,3% | 20,0% | 4,13× | 0,206 | 0,783 | 41,6% | 37,2% |
| 202409 | 300.943 | 5,5% | 42,5% | 23,2% | 4,25× | 0,240 | 0,792 | 42,6% | 38,1% |
| 202410 | 305.790 | 6,0% | 42,9% | 25,8% | 4,29× | 0,262 | 0,796 | 42,9% | 38,7% |
| 202411 | 308.308 | 6,6% | 42,7% | 28,2% | 4,27× | 0,287 | 0,803 | 42,8% | 39,2% |
| 202412 | 310.685 | 7,1% | 42,7% | 30,4% | 4,27× | 0,305 | 0,807 | 43,0% | 39,5% |
| 202501 | 313.578 | 7,6% | 42,3% | 31,9% | 4,23× | 0,316 | 0,809 | 42,3% | 38,9% |
| 202502 | 314.213 | 8,0% | 42,4% | 33,8% | 4,24× | 0,332 | 0,814 | 42,6% | 38,7% |
| 202503 | 314.441 | 8,4% | 42,5% | 35,5% | 4,25× | 0,341 | 0,818 | 42,6% | 38,6% |
| 202504 | 315.943 | 8,8% | 42,2% | 37,1% | 4,22× | 0,354 | 0,821 | 42,5% | 38,8% |
| 202505 | 315.779 | 9,2% | 42,4% | 39,0% | 4,24× | 0,371 | 0,819 | 42,5% | 38,8% |
| 202506 | 312.930 | 9,1% | 43,1% | 39,0% | 4,31× | 0,370 | 0,819 | 43,2% | 38,9% |
| 202507 | 311.157 | 9,1% | 43,0% | 39,2% | 4,30× | 0,373 | 0,819 | 43,2% | 38,6% |
| 202508 | 308.392 | 9,2% | 42,7% | 39,2% | 4,27× | 0,372 | 0,817 | 42,8% | 37,9% |
| 202509 | 305.934 | 8,9% | 42,1% | 37,6% | 4,21× | 0,354 | 0,812 | 42,2% | 37,1% |
| 202510 | 300.607 | 8,4% | 41,8% | 35,3% | 4,18× | 0,333 | 0,807 | 41,7% | 36,7% |
| 202511 | 294.092 | 7,6% | 40,5% | 31,0% | 4,05× | 0,295 | 0,797 | 40,6% | 35,4% |
| 202512 | 292.494 | 7,4% | 40,4% | 29,7% | 4,04× | 0,287 | 0,792 | 40,4% | 34,9% |
| 202601 | 289.117 | 7,0% | 40,2% | 28,2% | 4,02× | 0,274 | 0,791 | 40,2% | 34,7% |
| **Media** | 305.598 | 7,5% | 42,0% | 31,7% | 4,20× | 0,308 | 0,805 | 42,1% | 37,8% |
| **Desvío** | | | 1,0 pts | 6,6 pts | 0,10 | 0,056 | 0,014 | | |

La tabla permite ver los patrones discutidos en las secciones 5.2 y 5.3: la captura se mueve en una franja de 3 puntos mientras la tasa de positivos se duplica; el PR-AUC y la precisión siguen a la tasa de positivos; LightGBM coincide con XGBoost mes a mes; y la brecha con la logística se amplía en los últimos meses.

---

## A.4 Importancia de las variables por ganancia

Además de SHAP (sección 5.7), XGBoost informa la **importancia por ganancia**: cuánto mejora el ajuste, en total, cada vez que un árbol usa una variable para dividir los datos. Es una medida más simple que SHAP y tiene dos limitaciones conocidas: no indica el sentido del efecto y tiende a favorecer a las variables que el modelo usa en las primeras divisiones **[CITA: Lundberg et al., 2020]**. Se incluye como control de los resultados de SHAP.

**Figura A.1.** Las 15 variables con mayor importancia por ganancia del modelo principal (`fig5_importancia`).


**Tabla A.6.** Las 15 variables con mayor importancia por ganancia (XGBoost, modelo principal), comparadas con SHAP.

| Puesto (ganancia) | Variable | Ganancia (% del total) | Puesto SHAP | SHAP (% del total) |
|---|---|---|---|---|
| 1 | `n_entidades_otras_t` | 30,6% | 1 | 13,9% |
| 2 | `otras_tiene_billetera` | 13,2% | 3 | 8,1% |
| 3 | `meses_consec_normal_sant_6m` | 10,9% | 2 | 10,5% |
| 4 | `rango_edad_proxy` | 7,4% | 4 | 7,7% |
| 5 | `monto_sant_t_real` | 4,8% | 7 | 5,1% |
| 6 | `otras_tiene_prov_nofin` | 4,6% | 5 | 5,9% |
| 7 | `n_entidades_total_t` | 4,0% | 14 | 2,3% |
| 8 | `var_monto_3m_sant_real` | 4,0% | 6 | 5,1% |
| 9 | `log_monto_sant_real` | 4,0% | 9 | 4,1% |
| 10 | `meses_con_deuda_sant_6m` | 2,4% | 11 | 3,2% |
| 11 | `monto_otras_t_real` | 1,9% | 12 | 3,0% |
| 12 | `share_sant_t3` | 1,8% | 18 | 1,9% |
| 13 | `monto_otras_t3_real` | 1,4% | 15 | 2,3% |
| 14 | `log_monto_otras_real` | 1,0% | 16 | 2,2% |
| 15 | `otras_tiene_financiera` | 0,9% | 25 | 0,9% |


Las cuatro primeras variables coinciden en ambas medidas. La ganancia concentra más peso en la cantidad de entidades fuera de Santander (30,6% contra 13,9% en SHAP), un sesgo esperable de esta medida hacia la variable que el modelo usa en las primeras divisiones de cada árbol. La principal diferencia en el resto del orden es la cantidad total de entidades (`n_entidades_total_t`), que la ganancia ubica 7.ª y SHAP 14.ª: como es casi la misma información que la cantidad de entidades fuera de Santander, el modelo la usa en divisiones que mejoran el ajuste pero que, una vez considerada la otra variable, mueven poco el score.
