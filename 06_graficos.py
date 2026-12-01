"""
Tesis EWS Crediticio - v2 (Tesis_v2)
Script 06: Gráficos de resultados

Arma los gráficos de la tesis a partir de las métricas agregadas de
04_modelado.py (resultados/<corrida>/metricas_por_mes.csv e importancia.csv) y
de las comparaciones de 05_tablas_resultados.py (resultados/tablas/comparaciones.csv).
No usa CUITs ni scores individuales.

  fig1_modelos_por_mes   : captura top 10%, PR-AUC y tasa de morosos por mes de
                           scoring; XGBoost, LightGBM y logística (target B, CUIT)
  fig2_captura_por_corte : captura en el top 5/10/20% por modelo
  fig3_oot_vs_cuit       : captura top 10% en los meses de OOT, validando por CUIT
                           y fuera de tiempo (targets A y B)
  fig4_sensibilidades    : diferencia de captura top 10% de cada alternativa contra
                           su base, en los meses comunes
  fig5_importancia       : las 15 variables con más ganancia del modelo principal

Salidas: resultados/graficos/*.png (300 dpi, para impresión) y *.svg.
Uso:  python 06_graficos.py   (después de 05_tablas_resultados.py)
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import pandas as pd

RAIZ = Path(__file__).resolve().parent
RES = RAIZ / "resultados"
SALIDA = RES / "graficos"

PRINCIPAL = "xgboost_target_b_cuit_principal_sinmacro"
MODELOS = [  # (corrida, etiqueta, color, marcador): orden fijo de colores
    (PRINCIPAL, "XGBoost", "#2a78d6", "o"),
    ("lightgbm_target_b_cuit_principal_sinmacro", "LightGBM", "#eb6834", "s"),
    ("logistica_target_b_cuit_principal_sinmacro", "Logística", "#1baf7a", "^"),
]
TINTA, TINTA_2, GRILLA = "#0b0b0b", "#52514e", "#e4e3df"
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]

plt.rcParams.update({
    "font.size": 9, "axes.titlesize": 10, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.edgecolor": TINTA_2, "axes.labelcolor": TINTA_2, "xtick.color": TINTA_2,
    "ytick.color": TINTA_2, "text.color": TINTA, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "grid.color": GRILLA, "grid.linewidth": 0.6,
    "axes.axisbelow": True, "lines.linewidth": 2, "legend.frameon": False,
    "savefig.dpi": 300, "savefig.bbox": "tight", "figure.facecolor": "white",
    "axes.formatter.use_locale": False,
})


def mes(p: int) -> str:
    return f"{MESES[p % 100 - 1]}-{str(p // 100)[2:]}"


def signo(v: float, dec=1) -> str:
    v = 0.0 if round(v, dec) == 0 else v
    return (f"{v:+.{dec}f}" if v else f"{0:.{dec}f}").replace(".", ",").replace("-", "−")


def coma(fmt: str):
    return mtick.FuncFormatter(lambda x, _: fmt.format(x).replace(".", ","))


def pct(dec=0):
    return mtick.FuncFormatter(lambda x, _: f"{x * 100:.{dec}f}%".replace(".", ","))


def por_mes(corrida: str) -> pd.DataFrame:
    return pd.read_csv(RES / corrida / "metricas_por_mes.csv")


def guardar(fig, nombre: str):
    for ext in ("png", "svg"):
        fig.savefig(SALIDA / f"{nombre}.{ext}")
    plt.close(fig)
    print(f"  {nombre}")


def etiquetas_meses(ax, periodos, cada=3):
    ax.set_xticks(range(len(periodos)))
    ax.set_xticklabels([mes(p) if i % cada == 0 else "" for i, p in enumerate(periodos)])


def fig1_modelos_por_mes():
    datos = {et: por_mes(c) for c, et, _, _ in MODELOS}
    periodos = datos["XGBoost"]["periodo"].tolist()
    fig, ejes = plt.subplots(3, 1, figsize=(6.3, 6.6), sharex=True,
                             gridspec_kw={"height_ratios": [3, 3, 1.6]})
    for ax, col, titulo, fmt in [
        (ejes[0], "captura_top10", "Captura de morosos en el top 10% del score", pct()),
        (ejes[1], "pr_auc", "PR-AUC", coma("{:.2f}")),
    ]:
        for c, et, color, mk in MODELOS:
            d = datos[et].set_index("periodo").loc[periodos]
            ax.plot(range(len(periodos)), d[col], color=color, marker=mk, markersize=4, label=et)
            if et != "LightGBM":   # XGBoost y LightGBM se superponen: una sola etiqueta
                ax.annotate("XGBoost y" + chr(10) + "LightGBM" if et == "XGBoost" else et,
                            (len(periodos) - 1, d[col].iloc[-1]), xytext=(6, 0),
                            textcoords="offset points", va="center", color=TINTA_2, fontsize=8)
        ax.set_title(titulo)
        ax.yaxis.set_major_formatter(fmt)
    d = datos["XGBoost"].set_index("periodo").loc[periodos]
    ejes[2].plot(range(len(periodos)), d["prevalencia"], color=TINTA_2, linewidth=1.5)
    ejes[2].set_title("Tasa de morosos del mes (referencia del PR-AUC)")
    ejes[2].yaxis.set_major_formatter(pct(0))
    etiquetas_meses(ejes[2], periodos)
    ejes[2].set_xlabel("Mes de scoring (t)")
    ejes[0].legend(loc="lower left", ncol=3)
    fig.suptitle("Target B, validación por CUIT: XGBoost ≈ LightGBM > logística en todos los meses",
                 x=0.01, ha="left", fontsize=10.5, fontweight="bold")
    fig.tight_layout()
    guardar(fig, "fig1_modelos_por_mes")


def fig2_captura_por_corte():
    cortes = [("captura_top5", "Top 5%"), ("captura_top10", "Top 10%"), ("captura_top20", "Top 20%")]
    fig, ax = plt.subplots(figsize=(6.3, 3.4))
    ancho = 0.26
    for i, (c, et, color, _) in enumerate(MODELOS):
        d = por_mes(c)
        valores = [d[k].mean() for k, _ in cortes]
        xs = [j + (i - 1) * (ancho + 0.02) for j in range(len(cortes))]
        barras = ax.bar(xs, valores, width=ancho, color=color, label=et, edgecolor="white", linewidth=1)
        for x, v in zip(xs, valores):
            ax.text(x, v + 0.01, f"{v * 100:.0f}%", ha="center", va="bottom", fontsize=7.5, color=TINTA_2)
    # referencia: un score al azar captura el mismo % que el corte
    for j, (_, et) in enumerate(cortes):
        azar = int(et.split()[1].rstrip("%")) / 100
        ax.hlines(azar, j - 0.45, j + 0.45, colors=TINTA_2, linestyles=(0, (3, 2)), linewidth=1)
    ax.text(2.47, 0.20, "azar", va="center", fontsize=7.5, color=TINTA_2)
    ax.set_xticks(range(len(cortes)))
    ax.set_xticklabels([et for _, et in cortes])
    ax.yaxis.set_major_formatter(pct())
    ax.set_ylim(0, 0.72)
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper left", ncol=3)
    ax.set_title("Morosos capturados en el top X% del score (target B, promedio de 19 meses)")
    guardar(fig, "fig2_captura_por_corte")


def fig3_oot_vs_cuit():
    pares = [("Target A (t+2..t+4)", "xgboost_target_a_cuit_principal_sinmacro",
              "xgboost_target_a_oot_principal_sinmacro"),
             ("Target B (t+2..t+7)", PRINCIPAL, "xgboost_target_b_oot_principal_sinmacro")]
    fig, ejes = plt.subplots(1, 2, figsize=(6.3, 3.0), sharey=True)
    for ax, (titulo, cuit, oot) in zip(ejes, pares):
        x = por_mes(cuit).merge(por_mes(oot), on="periodo", suffixes=("_cuit", "_oot"))
        for i, r in x.iterrows():
            ax.plot([i, i], [r.captura_top10_oot, r.captura_top10_cuit], color=GRILLA, linewidth=3,
                    zorder=1)
        ax.scatter(x.index, x.captura_top10_cuit, s=40, color=MODELOS[0][2], zorder=2,
                   label="Validación por CUIT", edgecolor="white", linewidth=1.5)
        ax.scatter(x.index, x.captura_top10_oot, s=40, color=MODELOS[1][2], marker="s", zorder=2,
                   label="Fuera de tiempo (OOT)", edgecolor="white", linewidth=1.5)
        dif = (x.captura_top10_oot - x.captura_top10_cuit).mean() * 100
        ax.set_title(f"{titulo}: {signo(dif)} pts")
        ax.set_xticks(x.index)
        ax.set_xticklabels([mes(p) for p in x.periodo])
        ax.set_xlim(-0.5, len(x) - 0.5)
        ax.yaxis.set_major_formatter(pct())
    ejes[0].set_ylabel("Captura top 10%")
    ejes[0].set_ylim(0.35, 0.43)
    ejes[0].legend(loc="lower left", fontsize=8)
    fig.suptitle("Mismos meses y clientes: validar en el tiempo cuesta ~1 punto de captura",
                 x=0.01, ha="left", fontsize=10.5, fontweight="bold")
    fig.tight_layout()
    guardar(fig, "fig3_oot_vs_cuit")


def fig4_sensibilidades():
    comp = pd.read_csv(RES / "tablas" / "comparaciones.csv")
    comp = comp.iloc[::-1].reset_index(drop=True)   # la primera comparación arriba
    fig, ax = plt.subplots(figsize=(6.3, 4.6))
    ys = range(len(comp))
    vals = comp["dif_captura_top10"] * 100
    ax.axvline(0, color=TINTA_2, linewidth=1)
    ax.hlines(ys, 0, vals, color=GRILLA, linewidth=3)
    ax.scatter(vals, ys, s=36, color=MODELOS[0][2], zorder=3, edgecolor="white", linewidth=1.5)
    for y, v, r in zip(ys, vals, comp.itertuples()):
        txt = f"{signo(v)}  ({r.meses_alt_gana_captura_top10}/{r.meses_comunes})"
        ax.text(v + (0.15 if v >= 0 else -0.15), y, txt, va="center",
                ha="left" if v >= 0 else "right", fontsize=7.5, color=TINTA_2)
    ax.set_yticks(list(ys))
    ax.set_yticklabels(comp["comparacion"], fontsize=8)
    ax.set_xlim(-6, 2.5)
    ax.xaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: signo(x, 0)))
    ax.set_xlabel("Diferencia de captura top 10% (puntos), alternativa − base; "
                  "entre paréntesis, meses en que gana la alternativa")
    ax.grid(axis="y", visible=False)
    ax.set_title("Pierden en todos los meses solo la logística, los ratios solos y la validación OOT")
    guardar(fig, "fig4_sensibilidades")


def fig5_importancia(n=15):
    imp = pd.read_csv(RES / PRINCIPAL / "importancia.csv")
    imp["pct"] = imp["ganancia"] / imp["ganancia"].sum()
    top = imp.nlargest(n, "pct").iloc[::-1]
    fig, ax = plt.subplots(figsize=(6.3, 4.4))
    ax.barh(top["variable"], top["pct"], color=MODELOS[0][2], height=0.7)
    for y, v in enumerate(top["pct"]):
        ax.text(v + 0.003, y, f"{v * 100:.1f}%".replace(".", ","), va="center", fontsize=7.5,
                color=TINTA_2)
    ax.xaxis.set_major_formatter(pct())
    ax.tick_params(axis="y", labelsize=8)
    ax.grid(axis="y", visible=False)
    resto = 1 - imp.nlargest(n, "pct")["pct"].sum()
    ax.set_xlabel(f"Participación en la ganancia total de los árboles (las otras {len(imp) - n} "
                  f"variables suman {resto * 100:.1f}%)".replace(".", ","))
    ax.set_title(f"Las {n} variables con más peso en el modelo principal (XGBoost, target B)")
    guardar(fig, "fig5_importancia")


def main():
    print("=" * 64 + "\nScript 06 - Gráficos de resultados\n" + "=" * 64)
    SALIDA.mkdir(exist_ok=True)
    fig1_modelos_por_mes()
    fig2_captura_por_corte()
    fig3_oot_vs_cuit()
    fig4_sensibilidades()
    fig5_importancia()
    print(f"  Guardados en {SALIDA} (png 300 dpi y svg)")


if __name__ == "__main__":
    main()
