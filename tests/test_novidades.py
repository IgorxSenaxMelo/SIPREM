"""Monte Carlo, limiar KEY, influência dos especialistas, idiomas e sessões na tela."""
import io
import sys
from pathlib import Path

import numpy as np
import openpyxl
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from helpers import make_fahp, make_requirements
from core import sessions as db
from core.data_loader import InputValidationError, align_fahp_to_data, read_expert_workbook, read_fahp_workbook
from core.export import build_excel, build_html_report
from core.i18n import T, render
from core.robustness import (
    group_codes_1d, key_threshold_curve, leave_one_out, monte_carlo, net_flow_from_levels, preference_tables,
)
from core.siprem_core import default_thresholds, run_siprem


@pytest.fixture()
def loaded(tmp_path):
    data = read_expert_workbook(make_requirements(tmp_path / "r.xlsx", n_req=20))
    fahp, _ = align_fahp_to_data(data, read_fahp_workbook(make_fahp(tmp_path / "f.xlsx")))
    return data, fahp, run_siprem(data["evaluations"], fahp["w_fuzzy_individual"])


@pytest.fixture()
def store(tmp_path, monkeypatch):
    monkeypatch.setenv("SIPREM_DATA_DIR", str(tmp_path / "db"))


def test_level_flows_match_pairwise(loaded):
    data, fahp, _ = loaded
    w = fahp["w_fuzzy_individual"][:, :, 0]
    same = run_siprem(data["evaluations"], np.repeat(w[:, :, None], 3, axis=2))
    levels = np.stack(list(data["evaluations"].values())).astype(int) - 1
    phi = net_flow_from_levels(levels[None], w[None], preference_tables(*default_thresholds()))[0]
    assert np.allclose(phi, same["phi_net"], atol=1e-9)


def test_exact_kmeans_is_never_worse_than_sklearn():
    from sklearn.cluster import KMeans
    rng = np.random.default_rng(3)
    for n in (3, 5, 17, 60):
        x = rng.normal(size=n)
        codes = group_codes_1d(x)
        sse = sum(((x[codes == g] - x[codes == g].mean()) ** 2).sum() for g in (1, 2, 3))
        assert sse <= KMeans(3, n_init=20, random_state=0).fit(x[:, None]).inertia_ + 1e-9
        assert x[codes == 1].min() >= x[codes == 2].max() >= x[codes == 2].min() >= x[codes == 3].max()


def test_monte_carlo(loaded):
    data, fahp, r = loaded
    mc = monte_carlo(data["evaluations"], fahp["reference_values"], r["rank_siprem"], n_iter=1500, seed=1)
    assert np.allclose(mc["class_prob"].sum(axis=1), 1)
    share = (r["impact_matrix"] == 7).mean(axis=1)
    assert np.abs(mc["class_prob"][:, 0] - share).max() < 0.06
    again = monte_carlo(data["evaluations"], fahp["reference_values"], r["rank_siprem"], n_iter=1500, seed=1)
    assert np.array_equal(mc["codes"], again["codes"])


def test_key_threshold(loaded):
    data, fahp, r = loaded
    pct, counts = key_threshold_curve(r["impact_matrix"])
    assert np.all(np.diff(counts) <= 0)
    for t in (30, 50, 70, 100):
        other = run_siprem(data["evaluations"], fahp["w_fuzzy_individual"], key_threshold=t / 100)
        assert (other["categories"] == "Key").sum() == counts[list(pct).index(t)]


def test_leave_one_out_equals_full_rerun(loaded):
    data, fahp, r = loaded
    for e, item in enumerate(leave_one_out(r)):
        keep = [i for i in range(3) if i != e]
        ev = {n: v for i, (n, v) in enumerate(data["evaluations"].items()) if i != e}
        full = run_siprem(ev, fahp["w_fuzzy_individual"][:, :, keep])
        assert np.array_equal(item["rank"], full["rank_siprem"])
        assert list(item["categories"]) == list(full["categories"])


def test_translations_have_the_same_fields():
    import string
    fields = lambda s: {f[1] for f in string.Formatter().parse(s) if f[1]}
    assert [k for k, (pt, en) in T.items() if fields(pt) != fields(en)] == []


def test_errors_and_exports_in_english(loaded, tmp_path):
    with pytest.raises(InputValidationError) as exc:
        read_expert_workbook(make_requirements(tmp_path / "bad.xlsx", bad=("E2", 5, 4, "Altto")))
    assert "row 5" in render(exc.value.messages[0], "en") and "unknown linguistic value" in render(exc.value.messages[0], "en")
    data, fahp, r = loaded
    mc = monte_carlo(data["evaluations"], fahp["reference_values"], r["rank_siprem"], n_iter=50)
    curve, loo = key_threshold_curve(r["impact_matrix"]), leave_one_out(r)
    names = openpyxl.load_workbook(io.BytesIO(build_excel(data, r, fahp, lang="en", mc=mc, curve=curve, loo=loo))).sheetnames
    assert {"Monte_Carlo", "KEY_Threshold", "Expert_Influence", "FAHP_Weights"} <= set(names)
    html = build_html_report(data, r, fahp, lang="en", mc=mc)
    assert "Group 1" in html and "Grupo" not in html


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_session_round_trip(store, tmp_path, lang):
    reqs = db.parse_requirements("R1; =SOMA(1;2)\nR2; Segundo\nTerceiro")
    assert reqs[2] == ["R3", "Terceiro"]
    code, key = db.create_session("Teste", reqs)
    assert db.check_coordinator(db.pretty(code).lower(), db.pretty(key)) and not db.check_coordinator(code, "errada")
    rng = np.random.default_rng(0)
    for who in ("Ana", "Beto"):
        _, k = db.join(code, who)
        ev = [[int(v) for v in row] for row in rng.integers(1, 8, (3, 5))]
        with pytest.raises(ValueError):
            db.save_response(code, k, [1, None, 2, 3, 4], ev, submit=True)
        assert db.save_response(code, k, [1, 9, 2, 3, 4], ev, submit=True)
    with pytest.raises(db.NameTaken):
        db.join(code, "  ANA ")
    resp = db.list_responses(code)
    a, f = db.build_workbooks(reqs, resp, lang)
    (tmp_path / "a.xlsx").write_bytes(a)
    (tmp_path / "f.xlsx").write_bytes(f)
    data = read_expert_workbook(tmp_path / "a.xlsx")
    fahp, warn = align_fahp_to_data(data, read_fahp_workbook(tmp_path / "f.xlsx"))
    assert data["sheets"] == ["E1", "E2"] and not warn and data["descriptions"][0] == "=SOMA(1;2)"
    assert data["evaluations"]["E2"].astype(int).tolist() == resp[1]["evaluations"]
    assert fahp["reference_values"][0].tolist() == [1, 9, 2, 3, 4]
    db.delete_response(code, 1)
    assert db.join(code, "Caio")[0] == 3          # número não é reaproveitado
    db.delete_session(code)
    assert db.get_session(code) is None and db.list_responses(code) == []


def test_app_runs_in_both_languages(store):
    pytest.importorskip("streamlit.testing.v1")
    from streamlit.testing.v1 import AppTest
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=120).run()
    app.radio(key="mode_pt").set_value("example").run()
    next(b for b in app.button if "Executar" in b.label).click().run()
    assert not app.exception and len(app.metric) > 10
    app.slider(key="key_pct").set_value(100).run()
    assert not app.exception
    app.radio(key="lang").set_value("en").run()
    assert app.radio(key="mode_en").value == "example"
    assert not app.exception and any("Robustness" in tab.label for tab in app.tabs)
