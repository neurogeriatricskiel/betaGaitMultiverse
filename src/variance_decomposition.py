"""Variance decomposition of the multiverse headline over the decision nodes (balanced design).

The method of the earlier verification check (D2), unchanged: sums of squares by the
balanced-ANOVA projection (Moebius inversion of the marginal means; exact for a balanced full
factorial). Share of a term = SS_term / SS_total. With one value per cell, the highest-order
interaction is the residual.

Used by scripts/17_spca_multiverse_tables.py with four factors (high-pass, ASR, IC rule,
spectral PCA; 3 x 3 x 3 x 2 = 54 universes) and, as a control, with the three preprocessing
factors on the sPCA-off half (27 universes), which must reproduce the earlier shares.
"""

from itertools import combinations

import numpy as np
import pandas as pd

ABBR = {
    "subject": "subject",
    "highpass_hz": "HP",
    "asr_mode": "ASR",
    "iclabel_rule": "IC",
    "spca": "sPCA",
}


def decompose(y: np.ndarray, names: list[str]) -> tuple[dict[str, float], float]:
    """Return {term: SS} for every non-empty subset of factors, and the total SS.

    Parameters
    ----------
    y : numpy.ndarray
        Full balanced array, one value per cell; axis i is factor ``names[i]``.
    names : list of str
        Factor key per axis (keys of ``ABBR``).

    Returns
    -------
    ss : dict
        Term label ("HP", "HP x ASR", ...) -> sum of squares.
    total : float
        Total sum of squares around the grand mean; equals the sum of all terms.
    """
    gm = y.mean()
    axes = range(y.ndim)
    marg = {}
    for k in range(y.ndim + 1):
        for term in combinations(axes, k):
            other = tuple(a for a in axes if a not in term)
            marg[term] = y.mean(axis=other, keepdims=True) if other else y
    out = {}
    for k in range(1, y.ndim + 1):
        for term in combinations(axes, k):
            eff = np.zeros_like(y)
            for j in range(k + 1):
                for sub in combinations(term, j):
                    eff = eff + (-1) ** (k - j) * np.broadcast_to(marg[sub], y.shape)
            out[" x ".join(ABBR[names[a]] for a in term)] = float((eff**2).sum())
    tot = float(((y - gm) ** 2).sum())
    assert abs(sum(out.values()) - tot) < 1e-8 * max(tot, 1), "SS do not add up"
    return out, tot


def cube(df: pd.DataFrame, col: str, levels: dict[str, list]) -> tuple[np.ndarray, list[str]]:
    """Arrange one value per universe into the full factorial array.

    Parameters
    ----------
    df : pandas.DataFrame
        One row per universe with a column per factor and the response ``col``.
    col : str
        Response column.
    levels : dict
        Factor -> ordered levels (defines the axes).

    Returns
    -------
    y : numpy.ndarray
        Array of shape (len(levels[f]) for f in levels).
    dims : list of str
        Factor per axis.
    """
    dims = list(levels)
    y = np.full([len(levels[d]) for d in dims], np.nan)
    for _, r in df.iterrows():
        y[tuple(levels[d].index(r[d]) for d in dims)] = r[col]
    assert not np.isnan(y).any(), "unbalanced design"
    return y, dims


def shares(df: pd.DataFrame, col: str, levels: dict[str, list]) -> tuple[pd.DataFrame, float]:
    """Return a table term / ss / share (highest-order term labelled residual) and the total SS."""
    y, dims = cube(df, col, levels)
    ss, tot = decompose(y, dims)
    top = " x ".join(ABBR[d] for d in dims)
    rows = [
        {"term": f"residual ({top})" if t == top else t, "ss": v, "share": v / tot}
        for t, v in ss.items()
    ]
    return pd.DataFrame(rows), tot
