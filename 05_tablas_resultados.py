"""
Tesis EWS Crediticio - v2 (Tesis_v2)
Script 05: Tablas finales de resultados

Junta las corridas de 04_modelado.py (resultados/<corrida>/metricas.json y
metricas_por_mes.csv) en dos tablas para la tesis:

  1. tabla_corridas : una fila por corrida, con las métricas promedio por mes de
                      scoring y su IC 95% (bootstrap por CUIT).
  2. comparaciones  : diferencias entre pares de corridas calculadas SOLO sobre
                      los meses de test que tienen en común (por ejemplo, OOT vs
                      CUIT en los 3 meses de OOT), con la cantidad de meses en que
                      gana cada una.

Se ignoran las corridas de prueba (sufijo _prueba<frac>). Solo lee métricas
agregadas: no hay CUITs ni scores individuales.

Salidas en resultados/tablas/ (CSV para seguir trabajando y Markdown para pegar
en la tesis, con coma decimal).

Uso:  python 05_tablas_resultados.py
"""
import json
import re
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent
RES = RAIZ / "resultados"
SALIDA = RES / "tablas"

PATRON = re.compile(r"^(?P<modelo>xgboost|lightgbm|logistica)_(?P<target>target_[abc](?:_t1)?)_"
                    r"(?P<validacion>cuit|oot)_(?P<montos>principal|nominal|real|ratios)_"
                    r"(?P<macro>macro|sinmacro)(?P<demo>_sindemo)?$")

NOMBRE_TARGET = {"target_a": "A (t+2..t+4)", "target_b": "B (t+2..t+7)", "target_c": "C (t+2..t+13)",
                 "target_a_t1": "A_t1 (t+1..t+3)", "target_b_t1": "B_t1 (t+1..t+6)",
                 "target_c_t1": "C_t1 (t+1..t+12)"}
NOMBRE_MODELO = {"xgboost": "XGBoost", "lightgbm": "LightGBM", "logistica": "Logística"}

# métricas de la tabla, en el orden de 2.14: principales, secundarias, calibración
METRICAS = ["pr_auc", "captura_top5", "captura_top10", "captura_top20", "precision_top10",
            "lift_top10", "auc", "gini", "brier", "p_media_sobre_tasa"]
PORCENTAJES = {"captura_top5", "captura_top10", "captura_top20", "precision_top10", "prevalencia"}

# pares a comparar en los meses comunes: (descripción, corrida base, corrida alternativa)
PRINCIPAL = "xgboost_target_b_cuit_principal_sinmacro"
PARES = [
    ("Modelo: LightGBM vs XGBoost (B, CUIT)", PRINCIPAL, "lightgbm_target_b_cuit_principal_sinmacro"),
    ("Modelo: Logística vs XGBoost (B, CUIT)", PRINCIPAL, "logistica_target_b_cuit_principal_sinmacro"),
    ("Macro: con vs sin (B, CUIT)", PRINCIPAL, "xgboost_target_b_cuit_principal_macro"),
    ("Macro: con vs sin (B, OOT)", "xgboost_target_b_oot_principal_sinmacro",
     "xgboost_target_b_oot_principal_macro"),
    ("Macro en la logística: con vs sin (B, CUIT)", "logistica_target_b_cuit_principal_sinmacro",
     "logistica_target_b_cuit_principal_macro"),
    ("Montos: nominal vs principal (B, CUIT)", PRINCIPAL, "xgboost_target_b_cuit_nominal_sinmacro"),
    ("Montos: real vs principal (B, CUIT)", PRINCIPAL, "xgboost_target_b_cuit_real_sinmacro"),
    ("Montos: ratios vs principal (B, CUIT)", PRINCIPAL, "xgboost_target_b_cuit_ratios_sinmacro"),
    ("Montos: nominal vs principal (B, OOT)", "xgboost_target_b_oot_principal_sinmacro",
     "xgboost_target_b_oot_nominal_sinmacro"),
    ("Montos: real vs principal (B, OOT)", "xgboost_target_b_oot_principal_sinmacro",
     "xgboost_target_b_oot_real_sinmacro"),
    ("Montos: ratios vs principal (B, OOT)", "xgboost_target_b_oot_principal_sinmacro",
     "xgboost_target_b_oot_ratios_sinmacro"),
    ("Validación: OOT vs CUIT (B)", PRINCIPAL, "xgboost_target_b_oot_principal_sinmacro"),
    ("Validación: OOT vs CUIT (A)", "xgboost_target_a_cuit_principal_sinmacro",
     "xgboost_target_a_oot_principal_sinmacro"),
    ("Ventana: t+1 vs t+2 (B, CUIT)", PRINCIPAL, "xgboost_target_b_t1_cuit_principal_sinmacro"),
    ("Sin edad ni sexo vs con (B, CUIT)", PRINCIPAL, "xgboost_target_b_cuit_principal_sinmacro_sindemo"),
]
METRICAS_COMP = ["captura_top10", "lift_top10", "pr_auc", "auc"]   # principales primero (2.14)
# Con distinta tasa de positivos, el PR-AUC y la precisión no son comparables entre
# corridas (el PR-AUC de un modelo al azar es la tasa de positivos).
PREVALENCIA_DISTINTA = 0.002


def leer_corridas() -> dict:
    corridas = {}
    for carpeta in sorted(RES.iterdir()):
        m = PATRON.match(carpeta.name)
        if not m or not (carpeta / "metricas.json").exists():
            continue   # corridas de prueba u otras carpetas
        info = json.loads((carpeta / "metricas.json").read_text(encoding="utf-8"))
        por_mes = pd.read_csv(carpeta / "metricas_por_mes.csv")
        corridas[carpeta.name] = {**m.groupdict(), "info": info, "por_mes": por_mes}
    return corridas


def tabla_corridas(corridas: dict) -> pd.DataFrame:
    filas = []
    for nombre, c in corridas.items():
        info, test = c["info"], c["info"]["test"]
        media, ic = test["por_mes_media"], test["por_mes_ic95_bootstrap_cuit"]
        meses = test["meses"]
        fila = {"corrida": nombre,
                "modelo": NOMBRE_MODELO[c["modelo"]],
                "target": NOMBRE_TARGET[c["target"]],
                "validacion": c["validacion"].upper(),
                "montos": c["montos"],
                "macro": "sí" if c["macro"] == "macro" else "no",
                "demograficas": "no" if c["demo"] else "sí",
                "filas_train": info["train"]["filas"],
                "filas_test": test["filas"],
                "meses_test": len(meses),
                "periodo_test": f"{min(meses)}-{max(meses)}",
                "prevalencia": test["prevalencia"]}
        for k in METRICAS:
            fila[k] = media[k]
            fila[k + "_ic_inf"], fila[k + "_ic_sup"] = ic[k]
        fila["horas"] = info.get("minutos", float("nan")) / 60
        filas.append(fila)
    df = pd.DataFrame(filas)
    # orden: target, validación, modelo, macro, montos (el principal primero en cada grupo)
    orden = {"target": list(NOMBRE_TARGET.values()), "validacion": ["CUIT", "OOT"],
             "modelo": list(NOMBRE_MODELO.values()), "macro": ["no", "sí"],
             "montos": ["principal", "real", "nominal", "ratios"], "demograficas": ["sí", "no"]}
    df = df.sort_values(by=list(orden), key=lambda s: s.map({v: i for i, v in enumerate(orden[s.name])}))
    return df.reset_index(drop=True)


def comparaciones(corridas: dict) -> pd.DataFrame:
    filas = []
    for desc, base, alt in PARES:
        if base not in corridas or alt not in corridas:
            print(f"  (falta {base if base not in corridas else alt}: se omite «{desc}»)")
            continue
        x = corridas[base]["por_mes"].merge(corridas[alt]["por_mes"], on="periodo",
                                            suffixes=("_base", "_alt"))
        fila = {"comparacion": desc, "base": base, "alternativa": alt, "meses_comunes": len(x),
                "prevalencia_base": x["prevalencia_base"].mean(),
                "prevalencia_alt": x["prevalencia_alt"].mean()}
        for k in METRICAS_COMP:
            d = x[f"{k}_alt"] - x[f"{k}_base"]
            fila[f"{k}_base"] = x[f"{k}_base"].mean()
            fila[f"{k}_alt"] = x[f"{k}_alt"].mean()
            fila[f"dif_{k}"] = d.mean()
            fila[f"meses_alt_gana_{k}"] = int((d > 0).sum())
        fila["pr_auc_comparable"] = abs(fila["prevalencia_alt"] - fila["prevalencia_base"]) < PREVALENCIA_DISTINTA
        filas.append(fila)
    return pd.DataFrame(filas)


# ── formato para la tesis (coma decimal) ──
def num(x, dec=3):
    return f"{x:.{dec}f}".replace(".", ",")


def pct(x, dec=1):
    return f"{x * 100:.{dec}f}%".replace(".", ",")


def con_signo(x, dec=3, es_pct=False):
    v = x * 100 if es_pct else x
    if round(v, dec) == 0:
        v = 0.0   # evita "−0,000"
    s = f"{v:+.{dec}f}" if v else f"{0:.{dec}f}"
    return s.replace(".", ",").replace("-", "−") + (" pts" if es_pct else "")


def millones(n):
    return f"{n / 1e6:.1f}M".replace(".", ",") if n >= 1e6 else f"{n / 1e3:.0f} mil"


def md_corridas(df: pd.DataFrame) -> str:
    cab = ["Modelo", "Target", "Valid.", "Montos", "Macro", "Edad/sexo", "Train", "Test (meses)", "% pos.",
           "PR-AUC [IC 95%]", "Captura top 5/10/20%", "Precisión top 10%", "Lift top 10%",
           "AUC [IC 95%]", "Gini", "Brier", "p media / tasa"]
    lineas = ["| " + " | ".join(cab) + " |", "|" + "---|" * len(cab)]
    for _, r in df.iterrows():
        lineas.append("| " + " | ".join([
            r.modelo, r.target, r.validacion, r.montos, r.macro, r.demograficas, millones(r.filas_train),
            f"{millones(r.filas_test)} ({r.meses_test})", pct(r.prevalencia),
            f"{num(r.pr_auc)} [{num(r.pr_auc_ic_inf)}; {num(r.pr_auc_ic_sup)}]",
            f"{pct(r.captura_top5)} / {pct(r.captura_top10)} / {pct(r.captura_top20)}",
            pct(r.precision_top10), num(r.lift_top10, 2) + "×",
            f"{num(r.auc)} [{num(r.auc_ic_inf)}; {num(r.auc_ic_sup)}]", num(r.gini),
            num(r.brier), num(r.p_media_sobre_tasa, 1)]) + " |")
    return "\n".join(lineas)


def md_comparaciones(df: pd.DataFrame) -> str:
    cab = ["Comparación (alternativa vs base)", "Meses", "Δ captura top 10% (gana)",
           "Δ lift top 10%", "Δ PR-AUC (gana)", "Δ AUC (gana)"]
    lineas = ["| " + " | ".join(cab) + " |", "|" + "---|" * len(cab)]
    for _, r in df.iterrows():
        n = r.meses_comunes
        pr = f"{con_signo(r.dif_pr_auc)} ({r.meses_alt_gana_pr_auc}/{n})"
        if not r.pr_auc_comparable:
            pr += " ¹"
        lineas.append("| " + " | ".join([
            r.comparacion, str(n),
            f"{con_signo(r.dif_captura_top10, 1, True)} ({r.meses_alt_gana_captura_top10}/{n})",
            con_signo(r.dif_lift_top10, 2), pr,
            f"{con_signo(r.dif_auc, 4)} ({r.meses_alt_gana_auc}/{n})"]) + " |")
    lineas.append("")
    lineas.append("Diferencias promedio por mes, calculadas solo en los meses de test comunes a las dos "
                  "corridas; entre paréntesis, en cuántos meses la alternativa supera a la base.  ")
    lineas.append("¹ Distinta tasa de positivos: el PR-AUC no es comparable entre las dos corridas.")
    return "\n".join(lineas)


def main():
    print("=" * 64 + "\nScript 05 - Tablas finales de resultados\n" + "=" * 64)
    corridas = leer_corridas()
    print(f"  {len(corridas)} corridas encontradas en {RES}")
    t1 = tabla_corridas(corridas)
    t2 = comparaciones(corridas)
    SALIDA.mkdir(exist_ok=True)
    t1.to_csv(SALIDA / "tabla_corridas.csv", index=False)
    t2.to_csv(SALIDA / "comparaciones.csv", index=False)
    md = ("# Resultados de las corridas\n\nMétricas promedio por mes de scoring; IC 95% bootstrap "
          "por CUIT (100 réplicas). Orden de las métricas según 2.14: principales (PR-AUC, "
          "captura, precisión, lift), secundarias (AUC, Gini) y calibración (Brier, p media / tasa).\n\n"
          + md_corridas(t1) + "\n\n# Comparaciones en los meses comunes\n\n" + md_comparaciones(t2) + "\n")
    (SALIDA / "tablas.md").write_text(md, encoding="utf-8")
    print(f"  Guardado en {SALIDA}: tabla_corridas.csv, comparaciones.csv, tablas.md")


if __name__ == "__main__":
    main()
