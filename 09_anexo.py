"""
Tesis EWS Crediticio - v2 (Tesis_v2)
Script 09: Anexo del capítulo 5

Genera docs/capitulo5_anexo.md a partir de resultados agregados (no usa CUITs):
  resultados/tablas/tabla_corridas.csv     (05_tablas_resultados.py) -> Tablas A.1 y A.2
  resultados/<corrida>/tuning.csv + metricas.json                     -> Tabla A.4
  resultados/<corrida>/metricas_por_mes.csv                           -> Tabla A.5
  resultados/<principal>/importancia.csv + resultados/shap/shap_importancia.csv -> Tabla A.6
Los textos del anexo están en este script; las cifras salen de los archivos.

Uso:  python 09_anexo.py [--salida RUTA]   (después de 05 y 07)
"""
import argparse
import json
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent
RES = RAIZ / "resultados"
PRINCIPAL = "xgboost_target_b_cuit_principal_sinmacro"
LGBM = "lightgbm_target_b_cuit_principal_sinmacro"
LOGIT = "logistica_target_b_cuit_principal_sinmacro"
HP_XGB = ["max_depth", "learning_rate", "min_child_weight", "colsample_bytree", "subsample", "reg_lambda"]
HP_LGBM = ["num_leaves", "learning_rate", "min_child_samples", "feature_fraction", "bagging_fraction", "lambda_l2"]


def num(v: float, dec: int) -> str:
    """Número con coma decimal y punto de miles."""
    s = f"{v:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def pct(v: float, dec: int = 1) -> str:
    return num(100 * v, dec) + "%"


def ic(r, col: str, dec: int, escala: float = 1) -> str:
    return f"[{num(escala * r[col + '_ic_inf'], dec)}; {num(escala * r[col + '_ic_sup'], dec)}]"


def filas(n: int) -> str:
    return f"{num(n / 1e6, 1)} M" if n >= 1e6 else f"{n / 1e3:.0f} mil"


def hp(v: float) -> str:
    return num(v, 0) if float(v).is_integer() else num(v, 2).rstrip("0")


def tabla(encabezado: list[str], filas_: list[list[str]]) -> str:
    out = ["| " + " | ".join(encabezado) + " |", "|" + "---|" * len(encabezado)]
    out += ["|" + "|".join(f" {c} " if c else " " for c in f) + "|" for f in filas_]
    return "\n".join(out)


INTRO = """# Anexo del capítulo 5 (borrador)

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
"""

A2_INTRO = """## A.2 Hiperparámetros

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

"""

A2_CIERRE = """
La última columna muestra que **el resultado es poco sensible a los hiperparámetros**: en todas las corridas, las 6 configuraciones probadas quedan a menos de 0,01 de PR-AUC entre sí. Dos configuraciones se repiten como las mejores (profundidad 6 con tasa 0,05, y profundidad 4 con tasa 0,1 y más regularización), y en varias corridas quedaron prácticamente empatadas. Por eso, que la búsqueda se haya limitado a 6 configuraciones no debería cambiar las conclusiones (sección 5.8). Los valores de PR-AUC de esta tabla provienen de la validación cruzada sobre el 20% de los clientes de entrenamiento y no son comparables con los de test.

---

## A.3 Métricas por mes de scoring

La Tabla A.5 muestra el desempeño del modelo principal mes a mes, que es la base de las medias del capítulo, junto con la captura de los dos modelos alternativos de la sección 5.3. Es la versión en tabla de la Figura 5.2.

"""

A3_CIERRE = """
La tabla permite ver los patrones discutidos en las secciones 5.2 y 5.3: la captura se mueve en una franja de 3 puntos mientras la tasa de positivos se duplica; el PR-AUC y la precisión siguen a la tasa de positivos; LightGBM coincide con XGBoost mes a mes; y la brecha con la logística se amplía en los últimos meses.

---

## A.4 Importancia de las variables por ganancia

Además de SHAP (sección 5.7), XGBoost informa la **importancia por ganancia**: cuánto mejora el ajuste, en total, cada vez que un árbol usa una variable para dividir los datos. Es una medida más simple que SHAP y tiene dos limitaciones conocidas: no indica el sentido del efecto y tiende a favorecer a las variables que el modelo usa en las primeras divisiones **[CITA: Lundberg et al., 2020]**. Se incluye como control de los resultados de SHAP.

**Figura A.1.** Las 15 variables con mayor importancia por ganancia del modelo principal (`fig5_importancia`).

"""

A4_CIERRE = """
Las cuatro primeras variables coinciden en ambas medidas. La ganancia concentra más peso en la cantidad de entidades fuera de Santander (30,6% contra 13,9% en SHAP), un sesgo esperable de esta medida hacia la variable que el modelo usa en las primeras divisiones de cada árbol. La principal diferencia en el resto del orden es la cantidad total de entidades (`n_entidades_total_t`), que la ganancia ubica 7.ª y SHAP 14.ª: como es casi la misma información que la cantidad de entidades fuera de Santander, el modelo la usa en divisiones que mejoran el ajuste pero que, una vez considerada la otra variable, mueven poco el score.
"""


def tablas_corridas(tc: pd.DataFrame) -> str:
    a1, a2 = [], []
    for i, r in enumerate(tc.itertuples(index=False), 1):
        r = r._asdict()
        a1.append([str(i), r["modelo"], r["target"], r["validacion"], r["montos"], r["macro"],
                   r["demograficas"], filas(r["filas_train"]), filas(r["filas_test"]),
                   f"{r['meses_test']} ({r['periodo_test']})", pct(r["prevalencia"]), num(r["horas"], 1)])
        a2.append([str(i), pct(r["captura_top5"]),
                   f"{pct(r['captura_top10'])} {ic(r, 'captura_top10', 1, 100)}",
                   pct(r["captura_top20"]), pct(r["precision_top10"]), num(r["lift_top10"], 2) + "×",
                   f"{num(r['pr_auc'], 3)} {ic(r, 'pr_auc', 3)}", f"{num(r['auc'], 3)} {ic(r, 'auc', 3)}",
                   num(r["gini"], 3), num(r["brier"], 3), num(r["p_media_sobre_tasa"], 1)])
    t1 = tabla(["#", "Modelo", "Target", "Valid.", "Montos", "Macro", "Edad/sexo", "Train (filas)",
                "Test (filas)", "Meses de test", "% positivos", "Horas"], a1)
    t2 = tabla(["#", "Captura top 5%", "Captura top 10% [IC 95%]", "Captura top 20%", "Precisión top 10%",
                "Lift top 10%", "PR-AUC [IC 95%]", "AUC [IC 95%]", "Gini", "Brier", "Score medio / tasa"], a2)
    return ("**Tabla A.1.** Corridas: configuración y datos.\n\n" + t1 +
            "\n\n**Tabla A.2.** Corridas: métricas de test (media por mes de scoring; IC 95% bootstrap por CUIT).\n\n"
            + t2 + "\n\n---\n\n")


def tabla_tuning(tc: pd.DataFrame) -> str:
    out = []
    for i, corrida in enumerate(tc["corrida"], 1):
        if corrida.startswith("logistica"):
            out.append([str(i), "Regresión logística, C = 1 (sin tuning)", "—", "—", "—"])
            continue
        tu = pd.read_csv(RES / corrida / "tuning.csv")
        mejor = tu.loc[tu["pr_auc_cv"].idxmax()]
        nombres = HP_LGBM if corrida.startswith("lightgbm") else HP_XGB
        arboles = json.loads((RES / corrida / "metricas.json").read_text(encoding="utf-8"))["hiperparametros"]["arboles"]
        out.append([str(i), ", ".join(f"{n} {hp(mejor[n])}" for n in nombres), str(arboles),
                    num(mejor["pr_auc_cv"], 4),
                    f"{num(tu['pr_auc_cv'].min(), 4)}–{num(tu['pr_auc_cv'].max(), 4)}"])
    return ("\n**Tabla A.4.** Configuración elegida y dispersión del tuning (PR-AUC de validación cruzada de las "
            "6 configuraciones probadas).\n\n" +
            tabla(["#", "Configuración elegida", "Árboles", "PR-AUC CV elegida",
                   "PR-AUC CV mín.–máx. (6 config.)"], out) + "\n")


def tabla_meses() -> str:
    p = pd.read_csv(RES / PRINCIPAL / "metricas_por_mes.csv")
    lg = pd.read_csv(RES / LGBM / "metricas_por_mes.csv").set_index("periodo")["captura_top10"]
    lo = pd.read_csv(RES / LOGIT / "metricas_por_mes.csv").set_index("periodo")["captura_top10"]
    out = [[str(r.periodo), num(r.n, 0), pct(r.prevalencia), pct(r.captura_top10), pct(r.precision_top10),
            num(r.lift_top10, 2) + "×", num(r.pr_auc, 3), num(r.auc, 3), pct(lg[r.periodo]), pct(lo[r.periodo])]
           for r in p.itertuples()]
    m, s = p.mean(), p.std()
    out.append(["**Media**", num(m.n, 0), pct(m.prevalencia), pct(m.captura_top10), pct(m.precision_top10),
                num(m.lift_top10, 2) + "×", num(m.pr_auc, 3), num(m.auc, 3), pct(lg.mean()), pct(lo.mean())])
    out.append(["**Desvío**", "", "", num(100 * s.captura_top10, 1) + " pts", num(100 * s.precision_top10, 1) + " pts",
                num(s.lift_top10, 2), num(s.pr_auc, 3), num(s.auc, 3), "", ""])
    return ("\n**Tabla A.5.** Métricas por mes de scoring del modelo principal (XGBoost, target B, validación por "
            "CUIT, sin macro) y captura del top 10% de los modelos alternativos.\n\n" +
            tabla(["Mes *t*", "Clientes", "% positivos", "Captura top 10%", "Precisión top 10%", "Lift top 10%",
                   "PR-AUC", "AUC", "Captura top 10% LightGBM", "Captura top 10% logística"], out) + "\n")


def tabla_importancia() -> str:
    imp = pd.read_csv(RES / PRINCIPAL / "importancia.csv").sort_values("ganancia", ascending=False)
    sh = pd.read_csv(RES / "shap" / "shap_importancia.csv").sort_values("shap_abs_medio", ascending=False)
    sh["puesto"] = range(1, len(sh) + 1)
    sh = sh.set_index("variable")
    out = [[str(i), f"`{r.variable}`", num(r.ganancia_pct, 1) + "%", str(sh.loc[r.variable, "puesto"]),
            pct(sh.loc[r.variable, "shap_abs_pct"])]
           for i, r in enumerate(imp.head(15).itertuples(), 1)]
    return ("\n**Tabla A.6.** Las 15 variables con mayor importancia por ganancia (XGBoost, modelo principal), "
            "comparadas con SHAP.\n\n" +
            tabla(["Puesto (ganancia)", "Variable", "Ganancia (% del total)", "Puesto SHAP", "SHAP (% del total)"],
                  out) + "\n\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--salida", default=str(RAIZ / "docs" / "capitulo5_anexo.md"))
    args = ap.parse_args()
    tc = pd.read_csv(RES / "tablas" / "tabla_corridas.csv")
    texto = (INTRO + "\n" + tablas_corridas(tc) + A2_INTRO + tabla_tuning(tc) + A2_CIERRE + tabla_meses()
             + A3_CIERRE + tabla_importancia() + A4_CIERRE)
    Path(args.salida).write_text(texto, encoding="utf-8")
    print(f"Anexo escrito en {args.salida}")


if __name__ == "__main__":
    main()
