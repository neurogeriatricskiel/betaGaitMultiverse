"""Spectral PCA node (src/nodes/spca_node.py).

(i)-(iii) run on synthetic arrays. (iv) reproduces the earlier stored numbers on the stored
reference ERSPs (8-60 Hz grid, as reported then); it needs the local datasets/ and skips on a
fresh clone.
"""

from pathlib import Path

import numpy as np
import pytest
from scipy import stats

from src import config_jacobsen as cj
from src.ersp import load_group_anchors, phase_split_indices
from src.nodes.spca_node import apply_spca_node, fit_spca, project, remove_directions

ROOT = Path(__file__).resolve().parents[1]
FREQS = np.arange(8.0, 61.0)


@pytest.fixture
def ersp():
    rng = np.random.default_rng(7)
    base = rng.normal(size=(64, 53, 1)) + np.linspace(0, 3, 53)[None, :, None] * rng.normal(
        size=(64, 1, 1)
    )
    return base + 0.3 * rng.normal(size=(64, 53, 101))


def test_reject_nothing_returns_input(ersp):
    proj, *_ = fit_spca(ersp, 0)
    assert np.abs(project(ersp, proj) - ersp).max() < 1e-12


def test_projection_idempotent_and_removes_pc1(ersp):
    proj, evals, evecs, m = fit_spca(ersp, 1)
    assert np.abs(proj @ proj - proj).max() < 1e-12
    v1 = evecs[:, 0]
    assert np.abs(proj @ v1).max() < 1e-12  # PC1 removed
    assert np.abs(proj @ evecs[:, 1:] - evecs[:, 1:]).max() < 1e-12  # the rest kept
    out = project(ersp, proj)
    assert np.abs(np.einsum("cfp,f->cp", out, v1)).max() < 1e-10  # no PC1 content left at any point
    assert evals[0] >= evals[1] >= evals[-1]


def test_deterministic_and_sign_invariant(ersp):
    a, *_ = fit_spca(ersp, 1)
    b, _, evecs, _ = fit_spca(ersp.copy(), 1)
    assert np.array_equal(a, b)
    signs = np.where(np.arange(evecs.shape[1]) % 2 == 0, 1.0, -1.0)
    keep = (evecs * signs)[:, 1:]
    assert np.abs(keep @ keep.T - a).max() < 1e-12
    o1, g1, i1 = apply_spca_node(ersp, FREQS, "pc1")
    o2, g2, i2 = apply_spca_node(ersp, FREQS, "pc1")
    assert np.array_equal(o1, o2) and np.array_equal(g1, g2) and i1["pc1_share"] == i2["pc1_share"]
    assert i1["pc1_loading"].sum() >= 0


def test_node_levels_and_grid(ersp):
    off, grid, info = apply_spca_node(ersp, FREQS, "off")
    assert grid[0] == 8 and grid[-1] == 40 and off.shape == (64, 33, 101) and info == {}
    assert np.array_equal(off, ersp[:, :33])
    on, _, info = apply_spca_node(ersp, FREQS, "pc1")
    assert np.abs(remove_directions(off, info["pc1_loading"]) - on).max() < 1e-10
    with pytest.raises(ValueError):
        apply_spca_node(ersp, FREQS, "pc2")
    bad = ersp.copy()
    bad[0, 0, 0] = np.nan
    with pytest.raises(ValueError):
        apply_spca_node(bad, FREQS, "pc1")


# (iv) stored reference ERSPs -------------------------------------------------------------------


def _reference(ds):
    d = ROOT / "datasets" / ds / "d05_ersp"
    if ds == "jacobsen":
        subs, anchors = list(cj.COHORT_PRIMARY), tuple(cj.REFERENCE_WARP_ANCHORS_PCT)
    else:
        subs = sorted(p.name[4:-14] for p in d.glob("sub-*_ersp_beta.npy"))
        anchors = (
            load_group_anchors(ROOT / "results" / ds) if (ROOT / "results" / ds).exists() else None
        )
    files = [d / f"sub-{s}_ersp_beta.npy" for s in subs]
    if not files or not all(f.exists() for f in files) or anchors is None:
        pytest.skip("stored reference ERSPs not present (fresh clone)")
    return d, subs, phase_split_indices(anchors, 101)


def _contrast(e, w, band, ds_i, sw_i, ch=None):
    sel = (FREQS >= band[0]) & (FREQS <= band[1])
    x = (e[ch] if ch is not None else np.tensordot(w, e, axes=(0, 0)))[sel]
    return x[:, ds_i].mean() - x[:, sw_i].mean()


def _group(ds, band, ch_name=None):
    d, subs, (ds_i, sw_i) = _reference(ds)
    ch = None
    if ch_name:
        mne = pytest.importorskip("mne")
        clean = sorted((ROOT / "datasets" / ds / "d03_clean").glob(f"sub-{subs[0]}_*raw.fif"))
        if not clean:
            pytest.skip("clean recordings not present")
        ch = mne.io.read_info(clean[0], verbose=False).ch_names.index(ch_name)
    off, on = [], []
    for s in subs:
        e = np.load(d / f"sub-{s}_ersp_beta.npy").astype(float)
        w = np.load(d / f"sub-{s}_roi_weights.npy")
        proj, *_ = fit_spca(e, 1)  # 8-60 Hz grid, as in the earlier reports
        off.append(_contrast(e, w, band, ds_i, sw_i, ch))
        on.append(_contrast(project(e, proj), w, band, ds_i, sw_i, ch))
    return [(float(np.mean(x)), float(stats.ttest_1samp(x, 0).statistic)) for x in (off, on)], len(
        subs
    )


@pytest.mark.parametrize(
    "ds, band, ch, n, expected",
    [
        ("jacobsen", (13, 30), None, 14, [(0.570, 3.51), (0.106, 1.70)]),
        ("jacobsen", (20, 30), None, 14, [(0.499, 3.68), (-0.061, -1.00)]),
        ("stepup", (13, 30), "Cz", 17, [(0.664, 2.77), (0.032, 0.35)]),
    ],
)
def test_reproduces_earlier_stored_numbers(ds, band, ch, n, expected):
    got, n_got = _group(ds, band, ch)
    assert n_got == n
    for (m, t), (em, et) in zip(got, expected, strict=True):
        assert abs(m - em) < 5e-4 and abs(t - et) < 5e-3, (got, expected)
