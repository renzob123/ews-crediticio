"""
Tesis EWS Crediticio - v2 (Tesis_v2)
Script 08: Contexto (capítulo 3)

Arma las tablas y el gráfico del capítulo de contexto con dos fuentes:
  - macro_bcra.csv (01): morosidad del crédito al sector privado, tasas, crédito real
  - dataset_ews.parquet (02): por período, agregados de la población del estudio

Solo se guardan agregados por mes (no hay CUITs en las salidas).

Salidas (resultados/contexto/):
  tabla_contexto_mensual.csv : por período, clientes en sit 1, tasa de positivos de
                               A/B/C, % con deuda en otras entidades, cantidad media
                               de entidades y % con deuda en cada tipo de acreedor
                               (estos últimos sobre los clientes en sit 1 en todo
                               el sistema, la población de los targets A y B)
  tabla_macro_periodo.csv    : series macro de 202401 a 202608
  fig8_contexto.png / .svg   : (a) morosidad del sistema (BCRA) y (b) tasa de
                               positivos de los targets por mes de t
Uso:  python 08_contexto.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import pandas as pd
import pyarrow.parquet as pq

RAIZ = Path(__file__).resolve().parent
SALIDA = RAIZ / "resultados" / "contexto"
TIPOS = ["banco_publico", "banco_privado", "banco_digital", "financiera", "billetera", "prov_nofin"]
COLS = ["periodo", "peor_sit_sistema_t", "target_a", "target_b", "target_c",
        "tiene_deuda_otras", "n_entidades_total_t"] + [f"otras_tiene_{t}" for t in TIPOS]

TINTA, TINTA_2, GRILLA = "#0b0b0b", "#52514e", "#e4e3df"
COLORES = {"A": "#2a78d6", "B": "#eb6834", "C": "#1baf7a"}
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
plt.rcParams.update({
    "font.size": 9, "axes.titlesize": 10, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.edgecolor": TINTA_2, "axes.labelcolor": TINTA_2, "xtick.color": TINTA_2,
    "ytick.color": TINTA_2, "text.color": TINTA, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "grid.color": GRILLA, "grid.linewidth": 0.6,
    "axes.axisbelow": True, "lines.linewidth": 2, "legend.frameon": False,
    "savefig.dpi": 300, "savefig.bbox": "tight", "figure.facecolor": "white",
})


def mes(p: int) -> str:
    return f"{MESES[p % 100 - 1]}-{str(p // 100)[2:]}"


def agregados_panel() -> pd.DataFrame:
    f = pq.ParquetFile(RAIZ / "dataset_ews.parquet")
    partes = []
    for i in range(f.num_row_groups):          # por bloques: el archivo no entra en memoria
        d = f.read_row_group(i, columns=COLS).to_pandas()
        agg = {"a_n": ("target_a", "count"), "a_pos": ("target_a", "sum"),
               "b_n": ("target_b", "count"), "b_pos": ("target_b", "sum"),
               "c_n": ("target_c", "count"), "c_pos": ("target_c", "sum")}
        g = d.groupby("periodo").agg(**agg)
        s1 = d[d["peor_sit_sistema_t"] == 1]
        g1 = s1.groupby("periodo").agg(
            clientes_sit1=("tiene_deuda_otras", "size"), otras=("tiene_deuda_otras", "sum"),
            entidades=("n_entidades_total_t", "sum"),
            **{t: (f"otras_tiene_{t}", "sum") for t in TIPOS})
        partes.append(g.join(g1, how="outer").fillna(0))
    t = pd.concat(partes).groupby(level=0).sum()
    out = pd.DataFrame(index=t.index.astype(int))
    out["clientes_sit1"] = t["clientes_sit1"].astype(int)
    for k in "abc":
        out[f"tasa_{k}"] = (t[f"{k}_pos"] / t[f"{k}_n"]).where(t[f"{k}_n"] > 0)
    out["pct_deuda_otras"] = t["otras"] / t["clientes_sit1"]
    out["entidades_media"] = t["entidades"] / t["clientes_sit1"]
    for tp in TIPOS:
        out[f"pct_{tp}"] = t[tp] / t["clientes_sit1"]
    return out


def grafico(panel: pd.DataFrame, macro: pd.DataFrame) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9, 3.4))
    m = macro[(macro.index >= 202402) & (macro.index <= 202608)]
    x = range(len(m))
    for col, etq, c in [("mora_3plus_privado_pct", "Situación 3 o peor", TINTA),
                        ("sit2_privado_pct", "Situación 2", TINTA_2)]:
        ls = "-" if "3plus" in col else "--"
        ax1.plot(x, m[col] / 100, color=c, ls=ls, label=etq)
    ax1.set_xticks(list(x)[::4], [mes(p) for p in m.index[::4]])
    ax1.yaxis.set_major_formatter(mtick.PercentFormatter(1, decimals=0))
    ax1.set_title("(a) Morosidad del crédito al sector privado")
    ax1.set_ylim(0)
    ax1.legend(loc="upper left")

    p = panel[panel.index <= 202604]
    x2 = range(len(p))
    for k in "ABC":
        ax2.plot(x2, p[f"tasa_{k.lower()}"], color=COLORES[k], label=f"Target {k}",
                 marker="o", markersize=3)
    ax2.set_xticks(list(x2)[::3], [mes(q) for q in p.index[::3]])
    ax2.yaxis.set_major_formatter(mtick.PercentFormatter(1, decimals=0))
    ax2.set_title("(b) Tasa de positivos por mes de t")
    ax2.set_ylim(0)
    ax2.legend(loc="lower right", ncol=3)
    fig.text(0, -0.04, "Fuente: BCRA (series de situación de cartera) y elaboración propia "
             "sobre la Central de Deudores. Los meses sin dato publicado se omiten.",
             fontsize=7, color=TINTA_2)
    fig.tight_layout()
    for ext in ("png", "svg"):
        fig.savefig(SALIDA / f"fig8_contexto.{ext}")
    plt.close(fig)


def main() -> None:
    SALIDA.mkdir(parents=True, exist_ok=True)
    macro = pd.read_csv(RAIZ / "macro_bcra.csv", sep=";").set_index("periodo_aaaamm")
    macro["credito_real_mn"] = macro["credito_privado_mn_miles_pesos"] / macro["cer"]
    cols_macro = ["mora_3plus_privado_pct", "sit2_privado_pct", "tasa_consumo_corto_pct",
                  "badlar_privados_tna_pct", "var_tc_3m_pct", "var_credito_real_3m_pct",
                  "pct_personales", "cer", "credito_real_mn"]
    macro.loc[202401:202608, cols_macro].to_csv(SALIDA / "tabla_macro_periodo.csv")
    panel = agregados_panel()
    panel.to_csv(SALIDA / "tabla_contexto_mensual.csv", float_format="%.4f")
    grafico(panel, macro)
    pd.set_option("display.width", 250)
    print(panel.round(3).to_string())
    print(macro.loc[202401:202608, cols_macro].round(2).to_string())


if __name__ == "__main__":
    main()
