from pathlib import Path
import hashlib
import sys
import tempfile

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from core.data_loader import (
    PREF_TYPES, InputValidationError,
    read_expert_workbook, read_fahp_workbook, align_fahp_to_data,
)
from core.siprem_core import run_siprem, default_thresholds
from core.analysis import (
    CLASS_ORDER, agreement_matrices, agreement_summary, build_ranking_table,
    criterion_contributions, fmt_pos, leave_one_out_changes, leave_one_out_table,
    monte_carlo_table, paginate, page_label, req_labels,
)
from core.export import build_excel, build_html_report, config_table, weights_table
from core.i18n import LANGS, class_label, col, criteria_labels, fmt_num, localize, render, t
from core.robustness import key_threshold_curve, leave_one_out, monte_carlo
import collect
import plots

st.set_page_config(page_title="SiPREM", page_icon="🎯", layout="wide")

XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
# Aumente este número sempre que o cálculo em core/ mudar: invalida os resultados em cache.
CALC_VERSION = 3


def _stretch():
    """Compatível com versões novas (width='stretch') e antigas (use_container_width)."""
    try:
        major, minor = (int(x) for x in st.__version__.split(".")[:2])
        if (major, minor) >= (1, 50):
            return {"width": "stretch"}
    except Exception:
        pass
    return {"use_container_width": True}


STRETCH = _stretch()


# ---------------------------------------------------------------- cálculo (com cache)
@st.cache_data(show_spinner=False, max_entries=16)
def run_pipeline(req_bytes, fahp_bytes, q_vals, p_vals, alert_threshold, seed, key_threshold, calc_version):
    with tempfile.TemporaryDirectory() as tmp:
        req_path = Path(tmp) / "avaliacoes.xlsx"
        fahp_path = Path(tmp) / "fahp.xlsx"
        req_path.write_bytes(req_bytes)
        fahp_path.write_bytes(fahp_bytes)
        data = read_expert_workbook(req_path)
        fahp = read_fahp_workbook(fahp_path)

    fahp, warnings = align_fahp_to_data(data, fahp)
    result = run_siprem(
        data["evaluations"], fahp["w_fuzzy_individual"], random_state=int(seed),
        q_vals=list(q_vals), p_vals=list(p_vals), alert_threshold=int(alert_threshold),
        key_threshold=key_threshold,
    )
    return data, fahp, result, warnings


@st.cache_data(show_spinner=False, max_entries=8)
def cached_monte_carlo(_data, _fahp, _result, n_iter, seed, key):
    return monte_carlo(_data["evaluations"], _fahp["reference_values"], _result["rank_siprem"],
                       n_iter=n_iter, seed=seed, q_vals=_result["q_vals"], p_vals=_result["p_vals"])


@st.cache_data(show_spinner=False, max_entries=16)
def cached_leave_one_out(_result, seed, key):
    return leave_one_out(_result, random_state=seed)


@st.cache_data(show_spinner=False, max_entries=8)
def cached_excel(_data, _result, _fahp, margin_pct, lang, _mc, _curve, _loo, key):
    return build_excel(_data, _result, _fahp, margin_pct, lang, _mc, _curve, _loo)


@st.cache_data(show_spinner=False, max_entries=8)
def cached_report(_data, _result, _fahp, margin_pct, lang, _mc, key):
    return build_html_report(_data, _result, _fahp, margin_pct, lang=lang, mc=_mc)


@st.cache_data(show_spinner=False, max_entries=8)
def cached_agreement(_result, key):
    return agreement_matrices(_result), agreement_summary(_result)


# ---------------------------------------------------------------- barra lateral
examples_dir = ROOT / "exemplos"
req_example = examples_dir / "Exemplo_Avaliacoes_Especialistas_SiPREM.xlsx"
fahp_example = examples_dir / "Exemplo_Pesos_FAHP_SiPREM.xlsx"
guide_path = ROOT / "Guia_de_Usuario_SiPREM.pdf"
has_example = req_example.exists() and fahp_example.exists()
d_q, d_p = default_thresholds()

with st.sidebar:
    lang = st.radio("Idioma / Language", list(LANGS), format_func=LANGS.get, horizontal=True, key="lang",
                    index=1 if st.query_params.get("lang") == "en" else 0)

    st.header(t("inputs", lang))
    modes = ["upload", "fill"] + (["example"] if has_example else [])
    mode = collect.choice(st.radio, t("mode", lang), modes, "mode",
                          "fill" if st.query_params.get(collect.LINK_PARAM) else "upload", lang,
                          format_func=lambda m: t(f"mode_{m}", lang))
    requisitos_file = fahp_file = None
    if mode == "upload":
        requisitos_file = st.file_uploader(t("up_req", lang), type=["xlsx"], help=t("up_req_help", lang), key="up_req")
        fahp_file = st.file_uploader(t("up_fahp", lang), type=["xlsx"], help=t("up_fahp_help", lang), key="up_fahp")
    elif mode == "example":
        st.caption(t("example_loaded", lang))
    else:
        st.caption(t("fill_hint", lang))

    with st.expander(t("advanced", lang)):
        st.caption(t("advanced_note", lang))
        q_list, p_list = list(d_q), list(d_p)
        for k, crit in enumerate(criteria_labels(lang)):
            if int(PREF_TYPES[k]) in (4, 5):
                c1, c2 = st.columns(2)
                q_list[k] = c1.number_input(f"q — {crit}", value=float(d_q[k]), step=0.1, min_value=0.0, key=f"q{k}")
                p_list[k] = c2.number_input(f"p — {crit}", value=float(d_p[k]), step=0.1, min_value=0.0, key=f"p{k}")
        alert_threshold = st.slider(t("alert", lang), 1, 6, 3, help=t("alert_help", lang), key="alert")
        seed = st.number_input(t("seed_km", lang), value=0, min_value=0, step=1, key="seed_km")

    executar = False
    if mode != "fill":
        st.header(t("execution", lang))
        executar = st.button(t("run", lang), type="primary", **STRETCH)

    st.header(t("key_rule", lang))
    key_pct = st.slider(t("key_threshold", lang), 10, 100, 50, 5, format="%d%%",
                        help=t("key_threshold_help", lang), key="key_pct")

    st.header(t("display", lang))
    per_page = st.select_slider(t("per_page", lang), options=[20, 30, 40, 50, 60, 100], value=40, key="per_page")
    margin_pct = st.slider(t("margin", lang), 0.02, 0.30, 0.10, 0.01, help=t("margin_help", lang), key="margin")

    st.divider()
    st.header(t("guide_ex", lang))
    if guide_path.exists():
        st.download_button(t("guide", lang), data=guide_path.read_bytes(), file_name=guide_path.name,
                           mime="application/pdf", **STRETCH)
    if has_example:
        st.download_button(t("ex_req", lang), data=req_example.read_bytes(), file_name=req_example.name, mime=XLSX, **STRETCH)
        st.download_button(t("ex_fahp", lang), data=fahp_example.read_bytes(), file_name=fahp_example.name, mime=XLSX, **STRETCH)

st.title("SiPREM")
st.subheader(t("subtitle", lang))
st.caption(t("caption", lang))

# ---------------------------------------------------------------- execução
current_params = (tuple(q_list), tuple(p_list), int(alert_threshold), int(seed))

if mode == "fill":
    if not collect.render(lang, current_params, STRETCH):
        st.stop()
elif executar:
    if mode == "example":
        req_bytes, fahp_bytes = req_example.read_bytes(), fahp_example.read_bytes()
        source = ("source_example", {})
    elif requisitos_file is None or fahp_file is None:
        st.error(t("need_files", lang))
        st.stop()
    else:
        req_bytes, fahp_bytes = requisitos_file.getvalue(), fahp_file.getvalue()
        source = f"{requisitos_file.name} + {fahp_file.name}"
    st.session_state["inputs"] = dict(req=req_bytes, fahp=fahp_bytes, params=current_params, source=source, mode=mode)

inputs = st.session_state.get("inputs")
if inputs is None or inputs["mode"] != mode:
    st.info(t("start_upload" if mode == "upload" else "example_loaded", lang))
    st.stop()

try:
    with st.spinner(t("running", lang)):
        qv, pv, thr, sd = inputs["params"]
        data, fahp, result, warnings = run_pipeline(inputs["req"], inputs["fahp"], qv, pv, thr, sd,
                                                    key_pct / 100, CALC_VERSION)
except InputValidationError as exc:
    st.error(t("input_problems", lang))
    st.markdown("\n".join(f"- {render(m, lang)}" for m in exc.messages))
    st.session_state.pop("inputs", None)
    st.stop()
except Exception as exc:
    st.error(t("run_failed", lang))
    with st.expander(t("tech_details", lang)):
        st.exception(exc)
    st.session_state.pop("inputs", None)
    st.stop()

if inputs["params"] != current_params:
    st.warning(t("params_changed", lang))
for w in warnings:
    st.warning(render(w, lang))
if data.get("used_sheet_fallback") or fahp.get("used_sheet_fallback"):
    st.warning(t("fallback", lang, names=", ".join(data["sheets"])))

# ---------------------------------------------------------------- resultado
ranking = build_ranking_table(data, result, margin_pct)
n_req = data["n_requirements"]
base_key = (hashlib.md5(inputs["req"] + inputs["fahp"]).hexdigest(), inputs["params"], CALC_VERSION)
cache_key = base_key + (key_pct,)

mc = None
if data["n_experts"] > 1:
    mc_n, mc_seed = int(st.session_state.get("mc_n", 2000)), int(st.session_state.get("mc_seed", 42))
    with st.spinner(t("mc_running", lang, n=mc_n)):
        mc = cached_monte_carlo(data, fahp, result, mc_n, mc_seed, base_key)
loo = cached_leave_one_out(result, sd, cache_key)
curve = key_threshold_curve(result["impact_matrix"])
n_key = int((ranking["Categoria"] == "Key").sum())
file_key = cache_key + ((mc["n_iter"], mc["seed"]) if mc else ())

st.divider()
st.header(t("result", lang))
src = inputs["source"]
st.caption(t("source", lang, source=src if isinstance(src, str) else t(src[0], lang, **src[1])))
c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.metric(t("experts", lang), data["n_experts"])
c2.metric(t("requirements", lang), n_req)
c3.metric("KEY", n_key)
c4.metric(class_label("Grupo 1", lang), int((ranking["Categoria"] == "Grupo 1").sum()))
c5.metric(t("uncertain", lang), int(ranking["Classe_incerta"].sum()))
c6.metric(t("divergence", lang), int(ranking["Divergencia_Impacto"].sum()))

tab_rank, tab_graf, tab_rob, tab_exp, tab_in = st.tabs(
    [t(k, lang) for k in ("tab_rank", "tab_charts", "tab_robust", "tab_experts", "tab_inputs")])

# ================================================================ Ranking
with tab_rank:
    f1, f2, f3, f4 = st.columns([2, 2, 1, 1])
    busca = f1.text_input(t("search", lang), key="search")
    cats_sel = collect.choice(f2.multiselect, t("class", lang), CLASS_ORDER, "classes", CLASS_ORDER, lang,
                              format_func=lambda c: class_label(c, lang))
    so_incerta = f3.checkbox(t("only_uncertain", lang), key="only_uncertain")
    so_div = f4.checkbox(t("only_div", lang), key="only_div")

    view = ranking[ranking["Categoria"].isin(cats_sel)]
    if busca.strip():
        b = busca.strip().lower()
        mask = (view["Requisito"].astype(str).str.lower().str.contains(b, regex=False)
                | view["Descricao"].astype(str).str.lower().str.contains(b, regex=False))
        view = view[mask]
    if so_incerta:
        view = view[view["Classe_incerta"]]
    if so_div:
        view = view[view["Divergencia_Impacto"]]

    st.caption(t("count", lang, n=len(view), total=n_req))
    st.dataframe(localize(view, lang), hide_index=True, height=520, column_config={
        col("Descricao", lang): st.column_config.TextColumn(width="large"),
        col("Phi_Liquido", lang): st.column_config.NumberColumn(format="%.4f"),
        col("Phi_Plus", lang): st.column_config.NumberColumn(format="%.4f"),
        col("Phi_Minus", lang): st.column_config.NumberColumn(format="%.4f"),
    }, **STRETCH)

    d1, d2, d3 = st.columns(3)
    d1.download_button(t("dl_excel", lang), file_name=t("f_excel", lang), mime=XLSX,
                       data=cached_excel(data, result, fahp, margin_pct, lang, mc, curve, loo, file_key), **STRETCH)
    d2.download_button(t("dl_html", lang), file_name=t("f_html", lang), mime="text/html",
                       data=cached_report(data, result, fahp, margin_pct, lang, mc, file_key), **STRETCH)
    d3.download_button(t("dl_csv", lang), file_name=t("f_csv", lang), mime="text/csv",
                       data=localize(view, lang).to_csv(index=False).encode("utf-8-sig"), **STRETCH)

    st.subheader(t("why", lang))
    if len(view) == 0:
        st.info(t("none_filtered", lang))
    else:
        def fmt(i):
            return (f"#{fmt_pos(view.loc[i, 'Rank'], lang)} — {req_labels([view.loc[i, 'Requisito']])[0]} — "
                    f"{str(view.loc[i, 'Descricao'])[:70]}")

        sel = st.selectbox(t("choose_req", lang), view.index.tolist(), format_func=fmt)
        row = view.loc[sel]
        j = data["ids"].index(row["Requisito"])

        m1, m2, m3, m4 = st.columns(4)
        m1.metric(t("position", lang), fmt_pos(row["Rank"], lang))
        m2.metric(t("class", lang), class_label(row["Categoria"], lang))
        m3.metric(t("net_flow", lang), fmt_num(row["Phi_Liquido"], lang, ".4f"))
        m4.metric(t("uncertain", lang), t("yes" if row["Classe_incerta"] else "no", lang))
        st.write(str(row["Descricao"]))

        contrib = criterion_contributions(result, fahp["w_crisp_group"], lang)
        left, right = st.columns([3, 2])
        left.plotly_chart(plots.plot_contribution(contrib.iloc[j].values, lang), key="p_contrib", **STRETCH)
        left.caption(t("contrib_note", lang))
        by_exp = pd.DataFrame({
            "Especialista": result["expert_names"],
            "Impacto": result["impact_matrix"][j].astype(int),
            "Posicao": [fmt_pos(v, lang) for v in result["rank_experts"][j]],
            "Classe": result["categories_experts"][j],
            "Phi_Liquido": result["phi_net_experts"][j],
        })
        right.markdown(t("each_view", lang))
        right.dataframe(localize(by_exp, lang), hide_index=True, **STRETCH)

# ================================================================ Gráficos
with tab_graf:
    pages = paginate(n_req, per_page)
    st.subheader(t("weights_head", lang))
    st.plotly_chart(plots.plot_weights(fahp, lang), key="p_weights", **STRETCH)
    st.caption(t("weights_note", lang))

    st.subheader(t("maps_head", lang))
    pg = st.selectbox(t("range", lang), range(len(pages)),
                      format_func=lambda i: page_label(*pages[i], lang), key=f"page_{len(pages)}_{lang}")
    s0, e0 = pages[pg]

    st.markdown(t("ranks_md", lang))
    st.plotly_chart(plots.plot_rank_heatmap(data, result, s0, e0, lang), key="p_ranks", **STRETCH)
    st.markdown(t("classes_md", lang))
    st.plotly_chart(plots.plot_class_heatmap(data, result, s0, e0, lang), key="p_classes", **STRETCH)

    st.markdown("**Fuzzy PROMETHEE I**")
    rc = plots.relation_counts(result)
    for column, (name, val) in zip(st.columns(len(rc)), rc.items()):
        column.metric(t(name, lang), t("pct_pairs", lang, v=fmt_num(val, lang, ".1f")))
    st.plotly_chart(plots.plot_relation_window(data, result, s0, e0, lang), key="p_rel", **STRETCH)
    st.caption(t("rel_note", lang))

    st.subheader(t("gaia_head", lang))
    st.plotly_chart(plots.plot_gaia(data, result, lang), key="p_gaia", **STRETCH)

# ================================================================ Robustez
with tab_rob:
    st.subheader(t("mc_head", lang))
    st.write(t("mc_intro", lang))
    if mc is None:
        st.info(t("mc_one", lang))
    else:
        r1, r2, r3, r4 = st.columns(4)
        r1.selectbox(t("mc_iter", lang), [500, 1000, 2000, 5000], index=2, key="mc_n")
        r2.number_input(t("mc_seed", lang), value=42, min_value=0, step=1, key="mc_seed")
        r3.metric(t("mc_rho", lang), fmt_num(mc["spearman"], lang, ".3f"))
        r4.metric(t("mc_top", lang, n=mc["top_n"]), f"{mc['top_kept']}/{mc['top_n']}")
        mc_pages = paginate(n_req, per_page)
        mpg = 0
        if len(mc_pages) > 1:
            mpg = st.selectbox(t("range", lang), range(len(mc_pages)), key=f"mc_page_{len(mc_pages)}",
                               format_func=lambda i: f"{mc_pages[i][0] + 1}–{mc_pages[i][1]}")
        st.plotly_chart(plots.plot_class_probabilities(data, mc, *mc_pages[mpg], lang), key="p_mc", **STRETCH)
        st.caption(t("mc_note", lang))
        with st.expander(t("mc_table", lang)):
            table, probs = monte_carlo_table(data, mc), ["Prob_Key", "Prob_G1", "Prob_G2", "Prob_G3"]
            table[probs] *= 100
            pct = {col(c, lang): st.column_config.NumberColumn(format="%.1f%%") for c in probs}
            num = {col(c, lang): st.column_config.NumberColumn(format="%.3f") for c in ("Phi_medio", "Phi_dp")}
            num |= {col(c, lang): st.column_config.NumberColumn(format="%.1f") for c in ("Posicao_media", "Posicao_P05", "Posicao_P95")}
            st.dataframe(localize(table, lang), hide_index=True, column_config=pct | num, **STRETCH)
        with st.expander(t("mc_conv", lang)):
            jj = st.selectbox(t("choose_req", lang), range(n_req), format_func=lambda i: req_labels(data["ids"])[i], key="conv_req")
            st.plotly_chart(plots.plot_convergence(mc, jj, lang), key="p_conv", **STRETCH)

    st.divider()
    st.subheader(t("thr_head", lang))
    st.write(t("thr_note", lang, t=key_pct, n=n_key))
    st.plotly_chart(plots.plot_key_threshold(curve, key_pct, n_key, lang), key="p_thr", **STRETCH)

    st.divider()
    st.subheader(t("loo_head", lang))
    if not loo:
        st.info(t("loo_one", lang))
    else:
        st.write(t("loo_intro", lang))
        st.plotly_chart(plots.plot_expert_influence(loo, lang), key="p_loo", **STRETCH)
        st.dataframe(localize(leave_one_out_table(loo), lang), hide_index=True, column_config={
            col("Spearman", lang): st.column_config.NumberColumn(format="%.3f"),
            col("Desloc_medio", lang): st.column_config.NumberColumn(format="%.1f"),
            col("Desloc_max", lang): st.column_config.NumberColumn(format="%.1f"),
        }, **STRETCH)
        who = st.selectbox(t("loo_pick", lang), range(len(loo)), format_func=lambda i: loo[i]["expert"], key="loo_who")
        changes = leave_one_out_changes(data, result, loo[who])
        if len(changes):
            moved = int((changes["Posicao_antes"] != changes["Posicao_depois"]).sum())
            st.markdown(t("loo_changes", lang, n=moved, c=loo[who]["class_changes"], e=loo[who]["expert"]))
            st.dataframe(localize(changes, lang), hide_index=True, **STRETCH)
        else:
            st.info(t("loo_none", lang))

# ================================================================ Especialistas
with tab_exp:
    mats, summary = cached_agreement(result, cache_key)

    st.subheader(t("adh_head", lang))
    st.dataframe(localize(summary, lang), hide_index=True, column_config={
        col("Spearman com o grupo", lang): st.column_config.NumberColumn(format="%.3f"),
        col("Média |Δ posição|", lang): st.column_config.NumberColumn(format="%.1f"),
        col("Mediana |Δ posição|", lang): st.column_config.NumberColumn(format="%.1f"),
        col("Máx |Δ posição|", lang): st.column_config.NumberColumn(format="%.1f"),
        col("% a até 3 posições", lang): st.column_config.NumberColumn(format="%.1f"),
        col("Média |Δ classe|", lang): st.column_config.NumberColumn(format="%.2f"),
        col("% mesma classe", lang): st.column_config.NumberColumn(format="%.1f"),
    }, **STRETCH)

    st.subheader(t("diff_head", lang))
    fig_r, fig_c = plots.plot_delta_histograms(result, lang)
    st.plotly_chart(fig_r, key="p_dr", **STRETCH)
    st.plotly_chart(fig_c, key="p_dc", **STRETCH)

    st.subheader(t("conc_head", lang))
    k1, k2 = st.columns(2)
    k1.plotly_chart(plots.plot_agreement_heatmap(mats["kappa"], t("kappa", lang), -1, 1, lang=lang), key="p_kap", **STRETCH)
    k2.plotly_chart(plots.plot_agreement_heatmap(mats["spearman"], t("spear", lang), -1, 1, lang=lang), key="p_spe", **STRETCH)

    st.subheader(t("data_head", lang))
    labels = req_labels(data["ids"])
    phi_exp = pd.DataFrame(result["phi_net_experts"], index=labels, columns=result["expert_names"])
    phi_exp.index.name = col("Requisito", lang)
    impact = pd.DataFrame(result["impact_matrix"].astype(int), index=labels, columns=result["expert_names"])
    impact.index.name = col("Requisito", lang)
    t1, t2 = st.columns(2)
    t1.markdown(t("phi_ind", lang))
    t1.dataframe(phi_exp, height=380, **STRETCH)
    t2.markdown(t("imp_inf", lang))
    t2.dataframe(impact, height=380, **STRETCH)

# ================================================================ Entradas
with tab_in:
    st.write(t("sheets_req", lang), ", ".join(data["sheets"]))
    if data.get("ignored_sheets"):
        st.write(t("sheets_req_ign", lang), ", ".join(map(str, data["ignored_sheets"])))
    st.write(t("sheets_fahp", lang), ", ".join(fahp["sheets"]))
    if fahp.get("ignored_sheets"):
        st.write(t("sheets_fahp_ign", lang), ", ".join(map(str, fahp["ignored_sheets"])))
    st.markdown(t("weights_md", lang))
    st.dataframe(localize(weights_table(fahp, lang), lang), hide_index=True, **STRETCH)
    st.markdown(t("config_md", lang))
    st.dataframe(localize(config_table(result, lang), lang), hide_index=True, **STRETCH)

st.divider()
st.caption(t("footer", lang))
