"""Figuras Plotly do SiPREM. Todas as figuras longas trabalham por janela (start, end)."""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from core.analysis import class_codes, fmt_pos, monte_carlo_order, rank_class_differences, req_labels
from core.i18n import CLASS_SHORT, class_label, criteria_labels, fmt_num, t
from core.promethee import promethee_i_relations

ROW_PX = 26
CLASS_COLORS = {"Key": "#3730a3", "Grupo 1": "#2d9cdb", "Grupo 2": "#7ac943", "Grupo 3": "#fff200"}


def _loc(fig, lang):
    """Separador decimal do idioma nos eixos e legendas."""
    fig.update_layout(separators=".," if lang == "en" else ",.")
    return fig


def _height(n_rows, extra=190, minimum=420):
    return max(minimum, ROW_PX * n_rows + extra)


def _order(result):
    """Índices dos requisitos do melhor para o pior no ranking SIPREM (desempate pelo Φ)."""
    return np.lexsort((-np.asarray(result["phi_net"]), np.asarray(result["rank_siprem"])))


def plot_weights(fahp, lang="pt"):
    crit = criteria_labels(lang)
    names = fahp.get("sheets") or [f"E{i + 1}" for i in range(fahp["w_crisp_individual"].shape[1])]
    fig = go.Figure()
    fig.add_trace(go.Bar(x=crit, y=fahp["w_crisp_group"], name=t("group_weight", lang)))
    for e, name in enumerate(names):
        fig.add_trace(go.Scatter(x=crit, y=fahp["w_crisp_individual"][:, e],
                                 mode="markers", marker=dict(size=10), name=name))
    fig.update_layout(title=t("weights_title", lang), xaxis_title=t("criterion", lang),
                      yaxis_title=t("weight", lang), legend_title=t("source_axis", lang), height=460)
    return _loc(fig, lang)


def plot_rank_heatmap(data, result, start, end, lang="pt"):
    order = _order(result)[start:end]
    labels = np.array(req_labels(data["ids"]))[order]
    ranks = np.column_stack([result["rank_experts"], result["rank_siprem"]])[order]
    cols = list(result["expert_names"]) + ["SIPREM"]
    ylab = [f"{l} (#{fmt_pos(r, lang)})" for l, r in zip(labels, result["rank_siprem"][order])]
    n = len(result["rank_siprem"])

    fig = go.Figure(go.Heatmap(
        z=ranks, x=cols, y=ylab,
        text=np.vectorize(lambda v: fmt_pos(v, lang), otypes=[object])(ranks), texttemplate="%{text}",
        colorscale="Blues_r", zmin=1, zmax=n, xgap=1, ygap=1,
        colorbar=dict(title=t("position", lang)),
        hovertemplate="%{y}<br>%{x}: %{text}<extra></extra>",
    ))
    fig.update_yaxes(autorange="reversed", type="category")
    fig.update_layout(
        title=t("rank_title", lang, a=start + 1, b=end),
        xaxis_title=t("source_axis", lang), yaxis_title=t("req_axis", lang),
        height=_height(len(order)), margin=dict(l=90, r=40, t=70, b=60))
    return fig


def plot_class_heatmap(data, result, start, end, lang="pt"):
    order = _order(result)[start:end]
    labels = np.array(req_labels(data["ids"]))[order]
    cats = np.column_stack([result["categories_experts"], result["categories"]])[order]
    cols = list(result["expert_names"]) + ["SIPREM"]
    z = class_codes(cats)
    text = np.vectorize(lambda c: CLASS_SHORT.get(str(c), str(c)))(cats)
    ylab = [f"{l} (#{fmt_pos(r, lang)})" for l, r in zip(labels, result["rank_siprem"][order])]

    fig = go.Figure(go.Heatmap(
        z=z, x=cols, y=ylab, text=text, texttemplate="%{text}",
        colorscale=[[0.00, "#3730a3"], [0.249, "#3730a3"], [0.250, "#2d9cdb"], [0.499, "#2d9cdb"],
                    [0.500, "#7ac943"], [0.749, "#7ac943"], [0.750, "#fff200"], [1.00, "#fff200"]],
        zmin=0, zmax=3, xgap=1, ygap=1,
        colorbar=dict(tickvals=[0, 1, 2, 3], ticktext=list(CLASS_SHORT.values()), title=t("class", lang)),
        hovertemplate="%{y}<br>%{x}: %{text}<extra></extra>",
    ))
    fig.update_yaxes(autorange="reversed", type="category")
    fig.update_layout(
        title=t("class_title", lang, a=start + 1, b=end),
        xaxis_title=t("source_axis", lang), yaxis_title=t("req_axis", lang),
        height=_height(len(order)), margin=dict(l=90, r=40, t=70, b=60))
    return fig


def plot_relation_window(data, result, start, end, lang="pt"):
    """Bloco da matriz do PROMETHEE I (requisitos start..end contra eles mesmos)."""
    order = _order(result)[start:end]
    rel_full = promethee_i_relations(result["phi_plus"], result["phi_minus"])
    rel = rel_full[np.ix_(order, order)]
    labels = np.array(req_labels(data["ids"]))[order]
    mapping = {"P-": 0, "I": 1, "P": 2, "R": 3}
    z = np.vectorize(mapping.get)(rel)

    fig = go.Figure(go.Heatmap(
        z=z, x=labels, y=labels, text=rel, texttemplate="%{text}",
        textfont=dict(size=9 if len(order) <= 40 else 7),
        colorscale=[[0.00, "#3333cc"], [0.249, "#3333cc"], [0.250, "#aaaaaa"], [0.499, "#aaaaaa"],
                    [0.500, "#22aa22"], [0.749, "#22aa22"], [0.750, "#e8cc28"], [1.00, "#e8cc28"]],
        zmin=0, zmax=3, xgap=1, ygap=1,
        colorbar=dict(tickvals=[0, 1, 2, 3],
                      ticktext=[t("dominated", lang), t("ind_s", lang), t("dominates", lang), t("inc_s", lang)],
                      title=t("rel", lang)),
        hovertemplate="i=%{y}<br>j=%{x}<br>%{text}<extra></extra>",
    ))
    fig.update_yaxes(autorange="reversed", type="category")
    fig.update_xaxes(type="category", tickangle=90)
    fig.update_layout(
        title=t("rel_title", lang, a=start + 1, b=end),
        xaxis_title=t("req_j", lang), yaxis_title=t("req_i", lang),
        height=_height(len(order), extra=230, minimum=520), margin=dict(l=80, r=60, t=70, b=90))
    return fig


def relation_counts(result):
    rel = promethee_i_relations(result["phi_plus"], result["phi_minus"])
    iu = np.triu_indices(rel.shape[0], k=1)
    vals = rel[iu]
    n = max(len(vals), 1)
    return {
        "comparable": 100 * np.mean((vals == "P") | (vals == "P-")),
        "indifferent": 100 * np.mean(vals == "I"),
        "incomparable": 100 * np.mean(vals == "R"),
    }


def plot_gaia(data, result, lang="pt"):
    X = np.asarray(result["unicriterion_net"], dtype=float)
    Xc = X - X.mean(axis=0, keepdims=True)
    _, S, Vt = np.linalg.svd(Xc, full_matrices=False)
    coords = Xc @ Vt[:2].T
    total = np.sum(S ** 2)
    explained = (S[:2] ** 2) / total * 100 if total > 0 else np.zeros(2)
    load = Vt[:2, :].T

    span = max(np.ptp(coords[:, 0]), np.ptp(coords[:, 1]), 1e-9)
    arrow = span * 0.22
    labels = req_labels(data["ids"])

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=coords[:, 0], y=coords[:, 1], mode="markers", text=labels,
        customdata=np.column_stack([np.asarray(result["phi_net"], dtype=float),
                                    np.asarray(result["rank_siprem"], dtype=float)]),
        marker=dict(size=8, color=result["phi_net"], colorscale="Turbo", showscale=True,
                    colorbar=dict(title="Φ"), line=dict(width=0.4, color="#444")),
        hovertemplate="<b>%{text}</b><br>Φ: %{customdata[0]:.4f}<br>#%{customdata[1]}<extra></extra>",
        name=t("requirements", lang)))

    colors = ["#1f77b4", "#d62728", "#2ca02c", "#9467bd", "#ff7f0e"]
    for k, name in enumerate(criteria_labels(lang)):
        vx, vy = float(load[k, 0] * arrow), float(load[k, 1] * arrow)
        fig.add_trace(go.Scatter(x=[0, vx], y=[0, vy], mode="lines", name=name,
                                 line=dict(color=colors[k % 5], width=3)))
        fig.add_annotation(x=vx, y=vy, ax=0, ay=0, xref="x", yref="y", axref="x", ayref="y",
                           showarrow=True, arrowhead=3, arrowwidth=2.6, arrowcolor=colors[k % 5], text="")

    fig.add_hline(y=0, line_width=0.5, line_color="#cccccc")
    fig.add_vline(x=0, line_width=0.5, line_color="#cccccc")
    fig.update_layout(
        title=t("gaia_title", lang, v=fmt_num(explained.sum(), lang, ".1f")),
        xaxis_title=t("axis_n", lang, n=1, v=fmt_num(explained[0], lang, ".1f")),
        yaxis_title=t("axis_n", lang, n=2, v=fmt_num(explained[1], lang, ".1f")),
        height=680, hovermode="closest", legend_title=t("criteria", lang),
        legend=dict(orientation="h", yanchor="top", y=-0.12, x=0))
    return _loc(fig, lang)


def plot_delta_histograms(result, lang="pt"):
    exp, d_rank, d_class = t("expert", lang), t("d_rank", lang), t("d_class", lang)
    diff = rank_class_differences(result)
    names = result["expert_names"]
    rows_r, rows_c = [], []
    for e, name in enumerate(names):
        for v in diff["abs_delta_rank"][:, e]:
            rows_r.append({exp: name, d_rank: v})
        for v in diff["abs_delta_class"][:, e]:
            rows_c.append({exp: name, d_class: str(int(v))})
    df_r, df_c = pd.DataFrame(rows_r), pd.DataFrame(rows_c)

    n = len(result["rank_siprem"])
    fig_r = px.histogram(df_r, x=d_rank, facet_col=exp, facet_col_wrap=3,
                         nbins=min(40, max(10, n // 5)),
                         title=t("diff_rank", lang))
    fig_r.update_layout(height=340 * int(np.ceil(len(names) / 3)), showlegend=False,
                        yaxis_title=t("requirements", lang))

    fig_c = px.histogram(df_c, x=d_class, facet_col=exp, facet_col_wrap=3,
                         category_orders={d_class: ["0", "1", "2", "3"]},
                         title=t("diff_class", lang))
    fig_c.update_layout(height=340 * int(np.ceil(len(names) / 3)), showlegend=False,
                        yaxis_title=t("requirements", lang))
    return _loc(fig_r, lang), _loc(fig_c, lang)


def plot_agreement_heatmap(matrix, title, zmin, zmax, colorscale="RdBu", lang="pt"):
    z = matrix.values.astype(float)
    fig = go.Figure(go.Heatmap(
        z=z, x=list(matrix.columns), y=list(matrix.index),
        text=np.vectorize(lambda v: fmt_num(v, lang, ".2f"), otypes=[object])(z), texttemplate="%{text}",
        zmin=zmin, zmax=zmax, colorscale=colorscale, xgap=2, ygap=2))
    fig.update_yaxes(autorange="reversed")
    fig.update_layout(title=title, height=430)
    return _loc(fig, lang)


def plot_contribution(contrib_row, lang="pt"):
    vals = np.asarray(contrib_row, dtype=float)
    colors = ["#2ca02c" if v >= 0 else "#d62728" for v in vals]
    fig = go.Figure(go.Bar(x=vals, y=criteria_labels(lang), orientation="h", marker_color=colors,
                           hovertemplate="%{y}: %{x:.4f}<extra></extra>"))
    fig.update_yaxes(autorange="reversed")
    fig.update_layout(title=t("contrib_title", lang), xaxis_title=t("contrib_axis", lang),
                      height=330, margin=dict(l=40, r=20, t=60, b=40))
    return _loc(fig, lang)


# ---------------------------------------------------------------- robustez
def plot_class_probabilities(data, mc, start, end, lang="pt"):
    order = monte_carlo_order(mc)[start:end]
    labels = np.array(req_labels(data["ids"]))[order]
    fig = go.Figure()
    for c, name in enumerate(CLASS_COLORS):
        p = 100 * mc["class_prob"][order, c]
        fig.add_trace(go.Bar(
            x=p, y=labels, orientation="h", name=class_label(name, lang), marker_color=CLASS_COLORS[name],
            text=[f"{v:.0f}%" if v >= 4 else "" for v in p], textposition="inside", insidetextanchor="middle",
            textangle=0, textfont=dict(color="white" if name in ("Key",) else "#1f2937"),
            hovertemplate="%{y}: %{x:.1f}%<extra>" + class_label(name, lang) + "</extra>"))
    fig.update_yaxes(autorange="reversed", type="category", dtick=1)
    fig.update_xaxes(range=[0, 100])
    fig.update_layout(barmode="stack", bargap=0.12, title=t("mc_title", lang, n=mc["n_iter"]),
                      xaxis_title=t("prob_axis", lang), height=_height(len(order), extra=170),
                      margin=dict(l=70, r=30, t=90, b=60),
                      legend=dict(orientation="h", yanchor="bottom", y=1.0, x=0, traceorder="normal"))
    return _loc(fig, lang)


def plot_convergence(mc, j, lang="pt"):
    n = mc["n_iter"]
    x = np.arange(1, n + 1)
    show = np.unique(np.linspace(0, n - 1, min(n, 400)).astype(int))
    fig = go.Figure()
    for c, name in enumerate(CLASS_COLORS):
        y = 100 * np.cumsum(mc["codes"][:, j] == c) / x
        color = "#d4b106" if name == "Grupo 3" else CLASS_COLORS[name]     # amarelo legível em linha fina
        fig.add_trace(go.Scatter(x=x[show], y=y[show], mode="lines", name=class_label(name, lang),
                                 line=dict(color=color, width=2)))
    fig.update_yaxes(range=[0, 100])
    fig.update_layout(xaxis_title=t("mc_conv_x", lang), yaxis_title=t("prob_axis", lang), height=360,
                      margin=dict(l=60, r=30, t=30, b=50))
    return _loc(fig, lang)


def plot_key_threshold(curve, current_pct, current_n, lang="pt"):
    pct, counts = curve
    fig = go.Figure(go.Scatter(x=pct, y=counts, mode="lines+markers", line=dict(color="#2d9cdb", width=2),
                               hovertemplate="%{x}%: %{y}<extra></extra>", showlegend=False))
    fig.add_trace(go.Scatter(x=[current_pct], y=[current_n], mode="markers+text", text=[str(current_n)],
                             textposition="top right", marker=dict(size=14, color="#3730a3"),
                             name=t("thr_cur", lang), showlegend=False, hovertemplate="%{x}%: %{y}<extra></extra>"))
    fig.update_yaxes(rangemode="tozero")
    fig.update_layout(title=t("thr_title", lang), xaxis_title=t("thr_x", lang), yaxis_title=t("thr_y", lang), height=380)
    return _loc(fig, lang)


def plot_expert_influence(loo, lang="pt"):
    y = [x["spearman"] for x in loo]
    fig = go.Figure(go.Bar(x=[x["expert"] for x in loo], y=y, marker_color="#2d9cdb",
                           text=[fmt_num(v, lang, ".3f") for v in y], textposition="outside",
                           hovertemplate="%{x}: %{text}<extra></extra>"))
    fig.update_yaxes(range=[min(0, min(y)), 1.12])
    fig.update_xaxes(type="category")
    fig.update_layout(title=t("loo_title", lang), xaxis_title=t("loo_x", lang), yaxis_title="Spearman", height=380)
    return _loc(fig, lang)
