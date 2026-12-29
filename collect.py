"""Preenchimento na tela: o coordenador cria a sessão e cada especialista responde pelo site."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from core import sessions as db
from core.i18n import LEVEL_LABELS, SAATY_LABELS, col, criteria_labels, t

LINK_PARAM = "sessao"


def choice(widget, label, options, name, default, lang, **kw):
    """Widget com opções traduzidas que mantém a escolha quando o idioma muda."""
    key = f"{name}_{lang}"
    kept = st.session_state.get(f"_{name}")       # (idioma, valor) da última exibição
    if kept is None or kept[0] != lang or key not in st.session_state:
        st.session_state[key] = default if kept is None else kept[1]
    value = widget(label, options, key=key, **kw)
    st.session_state[f"_{name}"] = (lang, value)
    return value


def render(lang, params, stretch):
    """Desenha a tela. Devolve True se os resultados podem aparecer (só para o coordenador)."""
    st.header(t("fill_head", lang))
    st.write(t("fill_intro", lang))
    st.warning(t("privacy", lang))
    role = choice(st.radio, t("role", lang), ["expert", "coord"], "fill_role",
                  "expert" if st.query_params.get(LINK_PARAM) else "coord", lang, horizontal=True,
                  format_func=lambda r: t(f"role_{r}", lang))
    if role == "expert":
        _expert(lang, stretch)
        return False
    return _coordinator(lang, params, stretch)


# ================================================================ especialista
def _expert(lang, stretch):
    me = st.session_state.get("expert")
    if me is None:
        _expert_login(lang)
        return

    session = db.get_session(me["code"])
    saved = db.open_response(me["code"], me["key"]) if session else None
    if saved is None:
        st.error(t("save_failed", lang))
        if st.button(t("leave", lang)):
            _forget_expert()
        return

    st.subheader(session["title"])
    st.info(t("your_key_is", lang, label=saved["label"], key=db.pretty(me["key"])))
    flash = st.session_state.pop("expert_flash", None)
    if flash:
        st.success(t(flash, lang))

    uid = f"{me['code']}_{saved['no']}"
    answers = st.session_state.setdefault(f"answers_{uid}", {
        "judgments": saved["judgments"], "evaluations": saved["evaluations"]})
    criteria = criteria_labels(lang)

    # ---- pesos
    st.markdown(f"#### {t('step_weights', lang)}")
    st.caption(t("step_weights_help", lang))
    judgments = [1]
    columns = st.columns(2)
    for k in range(1, len(criteria)):
        current = answers["judgments"][k]
        judgments.append(columns[(k - 1) % 2].selectbox(
            t("how_much", lang, c=criteria[k]), list(range(1, 10)),
            index=None if current is None else current - 1, placeholder=t("choose", lang),
            format_func=lambda v: f"{v} – {SAATY_LABELS[lang][v - 1]}", key=f"j_{uid}_{k}_{lang}"))

    # ---- avaliações
    st.markdown(f"#### {t('step_eval', lang)}")
    st.caption(t("step_eval_help", lang))
    levels = LEVEL_LABELS[lang]
    base_key = f"base_{uid}_{lang}"
    if base_key not in st.session_state:          # a base fica fixa: o editor guarda só as mudanças
        base = pd.DataFrame(session["requirements"], columns=["ID", col("Descricao", lang)])
        for k, name in enumerate(criteria):
            base[name] = pd.Series([None if r[k] is None else levels[r[k] - 1] for r in answers["evaluations"]], dtype=object)
        st.session_state[base_key] = base
    config = {"ID": st.column_config.TextColumn(disabled=True, width=60),
              col("Descricao", lang): st.column_config.TextColumn(disabled=True, width=230)}
    for name in criteria:
        config[name] = st.column_config.SelectboxColumn(options=levels, width=130, help=name)
    n = len(session["requirements"])
    edited = st.data_editor(st.session_state[base_key], hide_index=True, num_rows="fixed", column_config=config,
                            height=min(640, 38 * (n + 1) + 4), key=f"ed_{uid}_{lang}", **stretch)
    position = {name: i + 1 for i, name in enumerate(levels)}
    evaluations = [[position.get(v) for v in row] for row in edited[criteria].itertuples(index=False, name=None)]

    st.session_state[f"answers_{uid}"] = {"judgments": judgments, "evaluations": evaluations}
    for other in LEVEL_LABELS:                    # ao trocar de idioma, recria a tabela com o que já foi respondido
        if other != lang:
            st.session_state.pop(f"base_{uid}_{other}", None)

    # ---- salvar
    total = n * len(criteria) + len(criteria) - 1
    missing = db.count_missing(judgments, evaluations)
    st.progress((total - missing) / total, text=t("progress", lang, a=total - missing, b=total))
    c1, c2, c3 = st.columns(3)
    draft = c1.button(t("save_draft", lang), **stretch)
    send = c2.button(t("submit", lang), type="primary", **stretch)
    if c3.button(t("leave", lang), **stretch):
        _forget_expert()
    if send and missing:
        st.error(t("incomplete", lang, n=missing))
    elif draft or send:
        if db.save_response(me["code"], me["key"], judgments, evaluations, submit=send):
            st.session_state["expert_flash"] = "submitted_ok" if send else "draft_saved"
            st.rerun()
        st.error(t("save_failed", lang))


def _expert_login(lang):
    code0 = st.query_params.get(LINK_PARAM, "")
    first, back = st.tabs([t("first_time", lang), t("come_back", lang)])
    with first, st.form("join"):
        code = st.text_input(t("code", lang), value=code0)
        name = st.text_input(t("your_name", lang), max_chars=80)
        if st.form_submit_button(t("enter", lang), type="primary"):
            if db.get_session(code) is None:
                st.error(t("bad_code", lang))
            elif not name.strip():
                st.error(t("need_name", lang))
            else:
                try:
                    _, key = db.join(code, name)
                except db.NameTaken:
                    st.error(t("name_taken", lang))
                except db.SessionFull:
                    st.error(t("too_many", lang, n=db.MAX_EXPERTS))
                else:
                    st.session_state["expert"] = {"code": code, "key": key}
                    st.rerun()
    with back, st.form("resume"):
        code = st.text_input(t("code", lang), value=code0)
        key = st.text_input(t("personal_key", lang))
        if st.form_submit_button(t("enter", lang), type="primary"):
            if db.open_response(code, key) is None:
                st.error(t("bad_key", lang))
            else:
                st.session_state["expert"] = {"code": code, "key": key}
                st.rerun()


def _forget_expert():
    for k in list(st.session_state):
        if str(k).startswith(("answers_", "base_", "ed_", "j_")) or k == "expert":
            del st.session_state[k]
    st.rerun()


# ================================================================ coordenador
def _coordinator(lang, params, stretch):
    me = st.session_state.get("coord")
    if me is None:
        _coordinator_login(lang)
        return False
    session = db.get_session(me["code"])
    if session is None:
        st.session_state.pop("coord")
        st.rerun()

    code = session["code"]
    st.subheader(session["title"])
    if me.get("new"):
        st.success(t("created", lang))
    c1, c2 = st.columns(2)
    c1.markdown(f"**{t('code', lang)}**")
    c1.code(db.pretty(code), language=None)
    if me.get("new"):
        c2.markdown(f"**{t('coord_key', lang)}**")
        c2.code(db.pretty(me["key"]), language=None)
    st.caption(t("share", lang))

    responses = db.list_responses(code)
    sent = [r for r in responses if r["submitted"]]
    st.markdown(f"#### {t('responses', lang)}")
    if responses:
        total = len(session["requirements"]) * db.N_CRIT + db.N_CRIT - 1
        st.dataframe(pd.DataFrame({
            col("Codigo", lang): [r["label"] for r in responses],
            col("Nome", lang): [r["name"] for r in responses],
            col("Situacao", lang): [t("st_sent" if r["submitted"] else "st_draft", lang) for r in responses],
            col("Preenchido", lang): [f"{100 * (1 - db.count_missing(r['judgments'], r['evaluations']) / total):.0f}%"
                                      for r in responses],
        }), hide_index=True, **stretch)
    else:
        st.info(t("no_responses", lang))

    b1, b2, b3 = st.columns(3)
    b1.button(t("refresh", lang), **stretch)
    run = b2.button(t("run_session", lang, n=len(sent)), type="primary", disabled=not sent, **stretch)
    if b3.button(t("leave", lang), **stretch):
        st.session_state.pop("coord")
        _drop_results()
        st.rerun()

    stamp = [(r["no"], r["updated"]) for r in sent]
    if sent:
        req, fahp = db.build_workbooks(session["requirements"], sent, lang)
        d1, d2 = st.columns(2)
        mime = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        d1.download_button(t("dl_req", lang), req, file_name=t("f_req", lang, code=code), mime=mime, **stretch)
        d2.download_button(t("dl_fahp", lang), fahp, file_name=t("f_fahp", lang, code=code), mime=mime, **stretch)
        st.caption(t("backup", lang))
        if run:
            st.session_state["inputs"] = dict(req=req, fahp=fahp, params=params, mode="fill", code=code, stamp=stamp,
                                              source=("source_session", dict(code=db.pretty(code), n=len(sent))))

    with st.expander(t("manage", lang)):
        if responses:
            who = st.selectbox(t("remove_which", lang), responses, format_func=lambda r: f"{r['label']} – {r['name']}")
            if st.button(t("remove", lang)):
                db.delete_response(code, who["no"])
                st.rerun()
        sure = st.checkbox(t("confirm_delete", lang))
        if st.button(t("delete", lang), disabled=not sure):
            db.delete_session(code)
            st.session_state.pop("coord")
            _drop_results()
            st.rerun()

    inputs = st.session_state.get("inputs")
    shown = inputs is not None and inputs.get("code") == code
    if shown and inputs["stamp"] != stamp:
        st.warning(t("stale", lang))
    return shown


def _drop_results():
    if st.session_state.get("inputs", {}).get("mode") == "fill":
        st.session_state.pop("inputs")


def _coordinator_login(lang):
    new, old = st.tabs([t("new_session", lang), t("open_session", lang)])
    with new, st.form("create"):
        title = st.text_input(t("session_title", lang), value=t("session_default", lang), max_chars=120)
        text = st.text_area(t("reqs_text", lang), height=200, placeholder=t("reqs_ph", lang), help=t("reqs_help", lang))
        file = st.file_uploader(t("reqs_file", lang), type=["xlsx"])
        if st.form_submit_button(t("new_session", lang), type="primary"):
            reqs = db.parse_requirements(text)
            if file is not None:
                try:
                    reqs = db.read_requirements_file(file.getvalue())
                except Exception:
                    st.error(t("reqs_badfile", lang))
                    return
            ids = [r[0] for r in reqs]
            repeated = sorted({i for i in ids if ids.count(i) > 1})
            if len(reqs) < 2:
                st.error(t("reqs_few", lang))
            elif len(reqs) > db.MAX_REQUIREMENTS:
                st.error(t("reqs_many", lang, n=db.MAX_REQUIREMENTS))
            elif repeated:
                st.error(t("reqs_dup", lang, ids=", ".join(repeated[:5])))
            else:
                code, key = db.create_session(title or t("session_default", lang), reqs)
                st.session_state["coord"] = {"code": code, "key": key, "new": True}
                st.rerun()
    with old, st.form("open"):
        code = st.text_input(t("code", lang))
        key = st.text_input(t("coord_key", lang), type="password")
        if st.form_submit_button(t("open_session", lang), type="primary"):
            if db.check_coordinator(code, key):
                st.session_state["coord"] = {"code": code, "key": key}
                st.rerun()
            st.error(t("bad_key", lang))
