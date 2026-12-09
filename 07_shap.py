"""
Tesis EWS Crediticio - v2 (Tesis_v2)
Script 07: Interpretación del modelo principal con SHAP

Calcula los valores SHAP del modelo principal (XGBoost, target B, validación por
CUIT, sin macro) sobre una muestra de CUITs de test, con el TreeSHAP propio de
XGBoost (predict(pred_contribs=True); no hace falta el paquete shap).

Qué es SHAP: para cada fila, reparte el score (en log-odds, la escala interna
del modelo) entre las variables: score = valor base + suma de los SHAP. Un SHAP
positivo indica que esa variable, con el valor que tiene ese cliente, empuja el
score hacia "moroso"; uno negativo, hacia "no moroso".

Salidas (solo agregados; no se guardan CUITs, filas ni scores individuales):
  resultados/shap/shap_importancia.csv  : media de |SHAP| por variable y el
                                          sentido del efecto
  resultados/shap/shap_dependencia.csv  : SHAP medio (y percentiles 10/90) por
                                          tramo de valores de cada variable
  resultados/graficos/fig6_shap_importancia.{png,svg}
  resultados/graficos/fig7_shap_dependencia.{png,svg}

Uso:  python 07_shap.py [--frac 0.02]
"""
import argparse
import importlib.util
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import xgboost as xgb

RAIZ = Path(__file__).resolve().parent


def modulo(nombre: str):
    spec = importlib.util.spec_from_file_location(nombre.replace(".py", ""), RAIZ / nombre)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


m04 = modulo("04_modelado.py")      # carga de datos y listas de variables
g06 = modulo("06_graficos.py")      # estilo de los gráficos

CORRIDA = RAIZ / "resultados" / "xgboost_target_b_cuit_principal_sinmacro"
SALIDA = RAIZ / "resultados" / "shap"
TARGET = "target_b"
N_DEPENDENCIA = 9         # variables en la figura de dependencia
TRAMOS = 10               # cuantiles para las variables continuas
MAX_DISCRETOS = 12        # hasta esta cantidad de valores distintos, un tramo por valor
AZUL, NARANJA, TINTA_2, GRILLA = g06.MODELOS[0][2], g06.MODELOS[1][2], g06.TINTA_2, g06.GRILLA


def tramos(x: pd.Series) -> pd.Series:
    """Etiqueta de tramo para cada fila (NaN = faltante)."""
    if isinstance(x.dtype, pd.CategoricalDtype) or x.nunique() <= MAX_DISCRETOS:
        return x.astype("object")
    v = x.dropna()
    if (v == v.round()).all() and v.quantile(0.99) <= MAX_DISCRETOS:
        # conteos (por ejemplo, cantidad de entidades): un tramo por valor y la
        # cola superior (último 1%) junta en el último
        tope = v.quantile(0.99)
        return x.clip(upper=tope).astype("object")
    return pd.qcut(x, TRAMOS, duplicates="drop")


def dependencia(X: pd.DataFrame, shap: pd.DataFrame, variables: list) -> pd.DataFrame:
    filas = []
    for v in variables:
        t = tramos(X[v])
        falt = X[v].isna()
        grupos = [("faltante", falt)] if falt.any() else []
        orden = t.cat.categories if hasattr(t, "cat") else \
            (X[v].cat.categories if isinstance(X[v].dtype, pd.CategoricalDtype) else sorted(t.dropna().unique()))
        grupos += [(k, (t == k) & ~falt) for k in orden]
        recortado = (pd.api.types.is_numeric_dtype(X[v]) and not hasattr(t, "cat")
                     and X[v].notna().any() and t.max() < X[v].max())
        for k, mask in grupos:
            if not mask.any():
                continue
            s = shap.loc[mask, v]
            xv = X.loc[mask, v]
            etiqueta = (f"{k:g}+" if recortado and k == t.max() else f"{k:g}")                 if isinstance(k, (int, float, np.number)) else str(k)
            filas.append({"variable": v, "tramo": etiqueta,
                          "x_mediana": np.nan if k == "faltante" or isinstance(X[v].dtype, pd.CategoricalDtype)
                          else float(xv.median()),
                          "filas_pct": mask.mean(), "shap_medio": s.mean(),
                          "shap_p10": s.quantile(0.10), "shap_p90": s.quantile(0.90)})
    return pd.DataFrame(filas)


def sentido(X: pd.DataFrame, shap: pd.DataFrame, v: str) -> str:
    if isinstance(X[v].dtype, pd.CategoricalDtype):
        return "categórica"
    ok = X[v].notna()
    if X.loc[ok, v].nunique() < 2 or shap.loc[ok, v].nunique() < 2:
        return "sin efecto"
    r = np.corrcoef(X.loc[ok, v].rank(), shap.loc[ok, v].rank())[0, 1]   # Spearman
    if abs(r) < 0.3:
        return f"no monótono (ρ={r:+.2f})"
    return f"{'más valor → más riesgo' if r > 0 else 'más valor → menos riesgo'} (ρ={r:+.2f})"


def fig_importancia(imp: pd.DataFrame, n=15):
    top = imp.head(n).iloc[::-1]
    fig, ax = plt.subplots(figsize=(6.3, 4.4))
    colores = [AZUL if "más riesgo" in s else NARANJA if "menos riesgo" in s else TINTA_2
               for s in top["sentido"]]
    ax.barh(top["variable"], top["shap_abs_medio"], color=colores, height=0.7)
    for y, (val, s) in enumerate(zip(top["shap_abs_medio"], top["sentido"])):
        flecha = "↑ riesgo" if "más riesgo" in s else "↓ riesgo" if "menos riesgo" in s else "mixto"
        ax.text(val + 0.005, y, f"{val:.2f}  {flecha}".replace(".", ","), va="center", fontsize=7.5,
                color=TINTA_2)
    ax.tick_params(axis="y", labelsize=8)
    ax.grid(axis="y", visible=False)
    ax.xaxis.set_major_formatter(g06.coma("{:.1f}"))
    ax.set_xlim(0, top["shap_abs_medio"].max() * 1.3)
    ax.set_xlabel("Media de |SHAP| (log-odds). Azul: a más valor, más riesgo; naranja: a más valor, "
                  "menos riesgo; gris: efecto no monótono o categórica", fontsize=7.5)
    ax.set_title(f"Peso de cada variable en el score según SHAP (las {n} principales)")
    g06.SALIDA.mkdir(exist_ok=True)
    g06.guardar(fig, "fig6_shap_importancia")


def fig_dependencia(dep: pd.DataFrame, variables: list):
    filas_g = int(np.ceil(len(variables) / 3))
    fig, ejes = plt.subplots(filas_g, 3, figsize=(6.3, 2.0 * filas_g + 0.6), sharey=True)
    for ax, v in zip(ejes.flat, variables):
        d = dep[dep.variable == v]
        falt = d[d.tramo == "faltante"]
        d = d[d.tramo != "faltante"].reset_index(drop=True)
        xs = range(len(d))
        ax.axhline(0, color=TINTA_2, linewidth=0.8)
        ax.fill_between(xs, d.shap_p10, d.shap_p90, color=AZUL, alpha=0.15, linewidth=0)
        ax.plot(xs, d.shap_medio, color=AZUL, marker="o", markersize=3.5)
        # etiquetas del eje x: el valor (o la mediana del tramo), algunas nada más
        if d.tramo.str.startswith("(").all():   # tramos por cuantiles: la mediana de cada uno
            etiq = [f"{x:,.0f}".replace(",", ".") if abs(x) >= 10 else f"{x:.2g}".replace(".", ",")
                    for x in d.x_mediana]
        else:
            etiq = d.tramo.str.replace("_", "-").tolist()
        paso = 1 if len(d) <= 7 else int(np.ceil(len(d) / 5))
        ax.set_xticks(list(xs)[::paso])
        ax.set_xticklabels(etiq[::paso], fontsize=6.5)
        titulo = v if len(v) <= 26 else v[:25] + "…"
        ax.set_title(titulo, fontsize=7.5)
        if len(falt) and falt.filas_pct.iloc[0] >= 0.01:
            ax.text(0.02, 0.95, f"faltante ({falt.filas_pct.iloc[0] * 100:.0f}% filas): "
                    f"{falt.shap_medio.iloc[0]:+.2f}".replace(".", ",").replace("-", "−"),
                    transform=ax.transAxes, fontsize=6, color=TINTA_2, va="top")
        ax.tick_params(axis="y", labelsize=7)
        ax.yaxis.set_major_formatter(g06.coma("{:.1f}"))
    for ax in list(ejes.flat)[len(variables):]:
        ax.set_visible(False)
    for ax in ejes[:, 0]:
        ax.set_ylabel("SHAP (log-odds)", fontsize=7)
    fig.suptitle("Cómo cambia el aporte al riesgo según el valor de cada variable\n"
                 "(línea: SHAP medio por tramo; banda: percentiles 10 a 90)",
                 x=0.01, ha="left", fontsize=9.5, fontweight="bold")
    fig.tight_layout()
    g06.guardar(fig, "fig7_shap_dependencia")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frac", type=float, default=0.02, help="fracción de CUITs de test")
    args = ap.parse_args()
    print("=" * 64 + "\nScript 07 - SHAP del modelo principal\n" + "=" * 64)
    info = json.loads((CORRIDA / "metricas.json").read_text(encoding="utf-8"))
    features = info["features"]
    print(f"\n[1] Cargando {args.frac:g} de los CUITs de test...")
    df = m04.cargar(m04.TEST, features, TARGET, None, None, args.frac)
    print(f"  {len(df):,} filas, {df['cuit'].nunique():,} CUITs, positivos {df[TARGET].mean() * 100:.2f}%")
    X = df[features]
    del df

    print("\n[2] Calculando SHAP (TreeSHAP de XGBoost)...")
    modelo = xgb.Booster(model_file=str(CORRIDA / "modelo.json"))
    contrib = modelo.predict(xgb.DMatrix(X, enable_categorical=True), pred_contribs=True)
    shap = pd.DataFrame(contrib[:, :-1], columns=features, index=X.index)
    base = float(contrib[0, -1])
    # control: base + suma de SHAP = score del modelo en log-odds
    margen = modelo.predict(xgb.DMatrix(X, enable_categorical=True), output_margin=True)
    err = np.abs(base + shap.sum(axis=1).to_numpy() - margen).max()
    print(f"  valor base {base:+.3f} log-odds; error máximo de la suma {err:.1e}")
    del contrib, margen

    print("\n[3] Agregando...")
    imp = pd.DataFrame({"variable": features,
                        "shap_abs_medio": shap.abs().mean().to_numpy(),
                        "shap_medio": shap.mean().to_numpy()})
    imp["shap_abs_pct"] = imp.shap_abs_medio / imp.shap_abs_medio.sum()
    imp["sentido"] = [sentido(X, shap, v) for v in features]
    imp = imp.sort_values("shap_abs_medio", ascending=False).reset_index(drop=True)
    dep = dependencia(X, shap, imp.variable.tolist())
    SALIDA.mkdir(parents=True, exist_ok=True)
    imp.to_csv(SALIDA / "shap_importancia.csv", index=False)
    dep.to_csv(SALIDA / "shap_dependencia.csv", index=False)
    print(imp.head(15).to_string(index=False, float_format=lambda x: f"{x:.3f}"))

    print("\n[4] Gráficos...")
    fig_importancia(imp)
    fig_dependencia(dep, imp.variable.head(N_DEPENDENCIA).tolist())
    print(f"\n  Resultados en {SALIDA} y {g06.SALIDA}")


if __name__ == "__main__":
    main()
