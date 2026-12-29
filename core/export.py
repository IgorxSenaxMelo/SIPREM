"""Exportações do SiPREM: Excel completo e relatório HTML (sem Streamlit/Plotly)."""

from __future__ import annotations

import io
from datetime import datetime
from html import escape

import numpy as np
import pandas as pd

from .analysis import (
    agreement_matrices, agreement_summary, build_ranking_table, criterion_contributions,
    leave_one_out_table, monte_carlo_table, relations_dataframe,
)
from .data_loader import CRIT_DIR, PREF_TYPES
from .i18n import class_label, col, criteria_labels, localize, t

PREF_NAMES = {1: "Usual", 2: "U-shape", 3: "V-shape", 4: "Level", 5: "Linear", 6: "Gaussian"}


def config_table(result, lang="pt"):
    return pd.DataFrame({
        "Criterio": criteria_labels(lang),
        "Direcao": [t("maximize", lang) if d == 1 else t("minimize", lang) for d in CRIT_DIR],
        "Tipo_Preferencia": [PREF_NAMES[int(p)] for p in PREF_TYPES],
        "q": result["q_vals"],
        "p": result["p_vals"],
    })


def weights_table(fahp, lang="pt"):
    wf = np.asarray(fahp["w_fuzzy_group"], dtype=float)
    df = pd.DataFrame({
        "Criterio": criteria_labels(lang),
        "l": wf[:, 0], "m": wf[:, 1], "n": wf[:, 2], "u": wf[:, 3],
        "Peso_defuzzificado_grupo": np.asarray(fahp["w_crisp_group"], dtype=float),
    })
    names = fahp.get("sheets") or [f"E{i + 1}" for i in range(fahp["w_crisp_individual"].shape[1])]
    for e, name in enumerate(names):
        df[f"{t('weight', lang)} {name}"] = fahp["w_crisp_individual"][:, e]
    return df


def threshold_table(curve):
    return pd.DataFrame({"Limiar_pct": curve[0], "N_KEY": curve[1]})


def _force_text(ws):
    """Descrições que começam com '=' continuam texto, e não fórmula."""
    for row in ws.iter_rows():
        for cell in row:
            if cell.data_type == "f":
                cell.data_type = "s"


def build_excel(data, result, fahp, margin_pct=0.10, lang="pt", mc=None, curve=None, loo=None):
    names = list(result["expert_names"])
    first = pd.DataFrame({"Requisito": data["ids"]})

    por_esp = pd.concat([
        first,
        pd.DataFrame(result["phi_net_experts"], columns=[f"Phi_{n}" for n in names]),
        pd.DataFrame(result["rank_experts"], columns=[f"Rank_{n}" for n in names]),
    ], axis=1)
    impact = pd.concat([first, pd.DataFrame(result["impact_matrix"].astype(int), columns=names)], axis=1)
    classes = pd.concat([first, pd.DataFrame(result["categories_experts"], columns=names)], axis=1)
    classes["SIPREM"] = result["categories"]
    contrib = pd.concat([first, criterion_contributions(result, fahp["w_crisp_group"], lang)], axis=1)
    mats = agreement_matrices(result)

    sheets = [
        ("s_rank", build_ranking_table(data, result, margin_pct), False),
        ("s_phi", por_esp, False), ("s_imp", impact, False), ("s_cls", classes, False),
        ("s_con", contrib, False), ("s_w", weights_table(fahp, lang), False),
        ("s_adh", agreement_summary(result), False),
        ("s_kap", mats["kappa"], True), ("s_spe", mats["spearman"], True),
        ("s_rel", relations_dataframe(data, result), True), ("s_cfg", config_table(result, lang), False),
    ]
    if mc is not None:
        sheets.append(("s_mc", monte_carlo_table(data, mc), False))
    if curve is not None:
        sheets.append(("s_thr", threshold_table(curve), False))
    if loo:
        sheets.append(("s_loo", leave_one_out_table(loo), False))

    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        for key, df, index in sheets:
            (df if index else localize(df, lang)).to_excel(writer, sheet_name=t(key, lang), index=index)
        for ws in writer.book.worksheets:
            ws.freeze_panes = "A2"
            _force_text(ws)
    return output.getvalue()


def build_html_report(data, result, fahp, margin_pct=0.10, top_n=20, lang="pt", mc=None):
    ranking = build_ranking_table(data, result, margin_pct)
    order = ["Key", "Grupo 1", "Grupo 2", "Grupo 3"]
    counts = ranking["Categoria"].value_counts().reindex(order).fillna(0).astype(int)
    dist = pd.DataFrame({col("Classe", lang): [class_label(c, lang) for c in order],
                         t("requirements", lang): counts.values})
    dec = "." if lang == "en" else ","

    def fmt(df):
        return localize(df, lang).to_html(index=False, border=0, classes="t",
                                          float_format=lambda x: f"{x:.4f}".replace(".", dec))

    cols = ["Rank", "Requisito", "Descricao", "Categoria", "Phi_Liquido"]
    none = f"<p>{t('r_none', lang)}</p>"
    unc = ranking[ranking["Classe_incerta"]].sort_values("Rank").head(top_n)[cols]
    div = ranking[ranking["Divergencia_Impacto"]].head(top_n)[cols + ["Impacto_por_especialista"]]
    pct = f"{100 * result['key_threshold']:.0f}"

    css = ("body{font-family:Segoe UI,Arial,sans-serif;margin:32px;color:#222;max-width:1100px}"
           "h1{margin-bottom:0}h2{border-bottom:2px solid #ddd;padding-bottom:4px;margin-top:32px}"
           ".t{border-collapse:collapse;width:100%;font-size:13px}.t th{background:#f0f2f6;text-align:left}"
           ".t td,.t th{padding:5px 8px;border-bottom:1px solid #e6e6e6}.small{color:#666;font-size:12px}")
    h2 = lambda key, **kw: f"<h2>{escape(t(key, lang, **kw))}</h2>"
    when = f"{datetime.now():%Y-%m-%d %H:%M}" if lang == "en" else f"{datetime.now():%d/%m/%Y %H:%M}"

    parts = [
        f"<html lang='{lang}'><head><meta charset='utf-8'><title>{t('report', lang)}</title><style>{css}</style></head><body>",
        f"<h1>{t('report', lang)}</h1>",
        f"<p class='small'>{escape(t('report_meta', lang, when=when, r=data['n_requirements'], e=data['n_experts'], names=', '.join(data['sheets']), t=pct))}</p>",
        h2("r_dist"), fmt(dist),
        h2("r_top", n=top_n), fmt(ranking.head(top_n)[cols]),
        h2("r_unc", m=f"{margin_pct:.0%}"), fmt(unc) if len(unc) else none,
        h2("r_div", n=result["alert_threshold"]), fmt(div) if len(div) else none,
    ]
    if mc is not None:
        prob = monte_carlo_table(data, mc)[["Requisito", "Prob_Key", "Prob_G1", "Prob_G2", "Prob_G3"]]
        parts += [h2("r_mc", n=mc["n_iter"]), fmt(prob), f"<p class='small'>{escape(t('mc_note', lang))}</p>"]
    parts += [
        h2("weights_title"), fmt(weights_table(fahp, lang)[["Criterio", "l", "m", "n", "u", "Peso_defuzzificado_grupo"]]),
        h2("adh_head"), fmt(agreement_summary(result)),
        f"<h2>{escape(t('config_md', lang).strip('*'))}</h2>", fmt(config_table(result, lang)),
        f"<p class='small'>{escape(t('r_foot', lang, t=pct))}</p></body></html>",
    ]
    return "\n".join(parts)
