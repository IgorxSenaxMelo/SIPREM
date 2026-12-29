"""Análises de robustez do SiPREM: Monte Carlo, limiar KEY e influência dos especialistas.

O Monte Carlo segue o procedimento da dissertação (Seção 3.3.3):
1. para cada critério, sorteia um julgamento de referência do FAHP-Express entre os
   observados e calcula um único vetor de pesos fuzzy por iteração;
2. para cada especialista simulado, requisito e critério, sorteia uma avaliação entre as
   observadas para aquele requisito e critério;
3. KEY é um sorteio de Bernoulli com a proporção observada de impacto máximo;
4. os requisitos que não resultam KEY são agrupados por k-means (3 grupos) sobre o Φ líquido.

Como as avaliações têm só 7 níveis, os fluxos são obtidos por contagem de níveis. O
resultado é idêntico ao da comparação par a par, porém muito mais rápido.
"""

from __future__ import annotations

import numpy as np
from scipy.stats import rankdata, spearmanr

from .classification import classify_requirements_kmeans, key_by_majority
from .data_loader import CRIT_DIR, PREF_TYPES, SCALE_MAX, TFN_EVAL_7
from .fahp import weights_from_reference_row
from .promethee import defuzz_coa_array, mul_geldermann_array, pref_array, rank_from_net_flow
from .siprem_core import default_thresholds, round_flow

CLASS_NAMES = ["Key", "Grupo 1", "Grupo 2", "Grupo 3"]
N_LEVELS = len(TFN_EVAL_7)


# ---------------------------------------------------------------- fluxos por níveis
def preference_tables(q_vals, p_vals):
    """P_k(a, b): preferência trapezoidal do nível a sobre o nível b. Forma (critério, 7, 7, 4)."""
    A, B = TFN_EVAL_7[:, None, :], TFN_EVAL_7[None, :, :]
    out = []
    for k in range(len(CRIT_DIR)):
        X, Y = (A, B) if CRIT_DIR[k] == 1 else (B, A)
        D = np.stack([X[..., 0] - Y[..., 3], X[..., 1] - Y[..., 2],
                      X[..., 2] - Y[..., 1], X[..., 3] - Y[..., 0]], axis=-1)
        out.append(np.sort(pref_array(D, PREF_TYPES[k], q_vals[k], p_vals[k]), axis=-1))
    return np.stack(out)


def net_flow_from_levels(levels, w_fuzzy, pref):
    """Φ líquido do grupo (defuzzificado) para um lote de simulações.

    levels: (S, R, n, K) com níveis 0..6; w_fuzzy: (S, K, 4); pref: (K, 7, 7, 4).
    """
    S, R, n, K = levels.shape
    M = mul_geldermann_array(w_fuzzy[:, :, None, None, :], pref[None])      # (S, K, 7, 7, 4)
    diag = M[:, :, np.arange(N_LEVELS), np.arange(N_LEVELS), :]             # (S, K, 7, 4)
    plus = np.zeros((S, n, 4))
    minus = np.zeros((S, n, 4))
    s_idx = np.arange(S)[:, None]
    for r in range(R):
        for k in range(K):
            lv = levels[:, r, :, k]
            cnt = np.stack([(lv == a).sum(axis=1) for a in range(N_LEVELS)], axis=1).astype(float)
            up = np.einsum("sb,sabv->sav", cnt, M[:, k]) - diag[:, k]       # exclui o próprio requisito
            um = np.einsum("sb,sbav->sav", cnt, M[:, k]) - diag[:, k]
            plus += up[s_idx, lv]
            minus += um[s_idx, lv]
    plus /= R * (n - 1)
    minus /= R * (n - 1)
    net = np.stack([plus[..., 0] - minus[..., 3], plus[..., 1] - minus[..., 2],
                    plus[..., 2] - minus[..., 1], plus[..., 3] - minus[..., 0]], axis=-1)
    return round_flow(defuzz_coa_array(net))


# ---------------------------------------------------------------- k-means 1D exato
def group_codes_1d(values):
    """k-means exato em 1D com até 3 grupos. Devolve 1 (maior fluxo) a 3 (menor fluxo)."""
    x = np.asarray(values, dtype=float)
    n = len(x)
    if n <= 2:
        return rankdata(-x, method="ordinal").astype(int)
    order = np.argsort(-x, kind="stable")
    s = x[order]
    c1 = np.concatenate([[0.0], np.cumsum(s)])
    c2 = np.concatenate([[0.0], np.cumsum(s * s)])

    def sse(i, j):                       # soma dos quadrados do trecho s[i:j]
        return c2[j] - c2[i] - (c1[j] - c1[i]) ** 2 / (j - i)

    a, b = np.triu_indices(n - 1, k=1)   # cortes 1 <= a < b <= n-1
    a, b = a + 1, b + 1
    best = np.argmin(sse(0, a) + sse(a, b) + sse(b, n))
    codes = np.empty(n, dtype=int)
    codes[order[:a[best]]] = 1
    codes[order[a[best]:b[best]]] = 2
    codes[order[b[best]:]] = 3
    return codes


# ---------------------------------------------------------------- Monte Carlo
def _sample_weights(reference, n_iter, rng):
    n_exp, K = reference.shape
    pick = rng.integers(0, n_exp, size=(n_iter, K))
    rows = reference[pick, np.arange(K)]
    unique, inverse = np.unique(rows, axis=0, return_inverse=True)
    crisp, fuzzy = [], []
    for row in unique:
        wc, wf, _, _ = weights_from_reference_row(row)
        crisp.append(wc)
        fuzzy.append(wf)
    inverse = np.asarray(inverse).reshape(-1)
    return np.stack(crisp)[inverse], np.stack(fuzzy)[inverse]


def monte_carlo(evaluations, reference_values, rank_reference, n_iter=2000, seed=42,
                q_vals=None, p_vals=None):
    """Propaga a incerteza dos pesos e das avaliações até o ranking e as classes."""
    d_q, d_p = default_thresholds()
    q_vals = list(d_q if q_vals is None else q_vals)
    p_vals = list(d_p if p_vals is None else p_vals)
    n_iter = int(n_iter)

    levels = np.stack([np.rint(np.asarray(v, dtype=float)).astype(int) - 1
                       for v in evaluations.values()])                       # (R, n, K)
    R, n, K = levels.shape
    reference = np.asarray(reference_values, dtype=float)
    rng = np.random.default_rng(int(seed))

    w_crisp, w_fuzzy = _sample_weights(reference, n_iter, rng)
    pref = preference_tables(q_vals, p_vals)
    p_key = (levels[:, :, 0] == SCALE_MAX[0] - 1).mean(axis=0)
    is_key = rng.random((n_iter, n)) < p_key

    chunk = max(1, min(n_iter, 400_000 // max(1, R * n)))
    ii, kk = np.arange(n)[None, None, :, None], np.arange(K)[None, None, None, :]
    phi = np.empty((n_iter, n))
    for start in range(0, n_iter, chunk):
        end = min(start + chunk, n_iter)
        pick = rng.integers(0, R, size=(end - start, R, n, K))
        phi[start:end] = net_flow_from_levels(levels[pick, ii, kk], w_fuzzy[start:end], pref)

    codes = np.zeros((n_iter, n), dtype=np.int8)
    for s in range(n_iter):
        rest = np.flatnonzero(~is_key[s])
        if rest.size:
            codes[s, rest] = group_codes_1d(phi[s, rest])

    ranks = rankdata(-phi, method="average", axis=1)
    mean_rank = ranks.mean(axis=0)
    rank_reference = np.asarray(rank_reference, dtype=float)
    top = min(10, n)
    return {
        "n_iter": n_iter,
        "seed": int(seed),
        "class_prob": np.stack([(codes == c).mean(axis=0) for c in range(4)], axis=1),
        "codes": codes,
        "phi_mean": phi.mean(axis=0),
        "phi_std": phi.std(axis=0, ddof=1) if n_iter > 1 else np.zeros(n),
        "rank_mean": mean_rank,
        "rank_p05": np.percentile(ranks, 5, axis=0),
        "rank_p95": np.percentile(ranks, 95, axis=0),
        "spearman": float(spearmanr(rank_reference, mean_rank).statistic),
        "top_n": top,
        "top_kept": int(len(set(np.argsort(rank_reference, kind="stable")[:top])
                            & set(np.argsort(mean_rank, kind="stable")[:top]))),
        "weights": w_crisp,
    }


# ---------------------------------------------------------------- limiar da regra KEY
def key_threshold_curve(impact_matrix, thresholds=None):
    """Número de requisitos KEY para cada limiar (padrão: 10% a 100%, de 5 em 5)."""
    pct = np.arange(10, 101, 5) if thresholds is None else np.asarray(thresholds)
    counts = np.array([len(key_by_majority(impact_matrix, SCALE_MAX[0], t / 100)) for t in pct])
    return pct, counts


# ---------------------------------------------------------------- influência dos especialistas
def leave_one_out(result, random_state=0):
    """Refaz ranking e classes do grupo sem cada especialista. Lista vazia se houver só um."""
    names = list(result["expert_names"])
    if len(names) < 2:
        return []
    base_rank = np.asarray(result["rank_siprem"], dtype=float)
    base_cat = np.asarray(result["categories"])
    top = min(10, len(base_rank))
    base_top = set(np.argsort(base_rank, kind="stable")[:top])
    out = []
    for e, name in enumerate(names):
        keep = [i for i in range(len(names)) if i != e]
        phi = round_flow(defuzz_coa_array(result["phi_net_fuzzy_experts"][:, :, keep].mean(axis=2)))
        rank = rank_from_net_flow(phi)
        key_idx = key_by_majority(result["impact_matrix"][:, keep], SCALE_MAX[0], result["key_threshold"])
        cat, _, _, _ = classify_requirements_kmeans(phi, key_idx, random_state=random_state)
        shift = np.abs(rank - base_rank)
        out.append({
            "expert": name,
            "spearman": float(spearmanr(base_rank, rank).statistic),
            "mean_shift": float(shift.mean()),
            "max_shift": float(shift.max()),
            "top_n": top,
            "top_kept": len(base_top & set(np.argsort(rank, kind="stable")[:top])),
            "n_key": int((cat == "Key").sum()),
            "class_changes": int((cat != base_cat).sum()),
            "phi_net": phi,
            "rank": rank,
            "categories": cat,
        })
    return out
