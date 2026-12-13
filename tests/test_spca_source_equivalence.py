"""Spectral PCA node vs a literal port of the source study's function (specPCAdenoising.m).

The source function (Jacobsen et al., 2022, analysis code, codebase/specPCAdenoising.m; written by
M. Seeber, after Seeber et al., 2015) takes ERSP as times x channels x frequencies and does:

    CC = cov(squeeze(mean(ERSP)));          % time mean (chans x freqs); cov over frequencies
    [v, d] = eig(CC);
    [D, sort_ix] = sort(diag(d), 'descend');
    V = v(:, sort_ix);                       % or V passed in (fit on other data)
    Ai = V.';
    for t: F_psc = squeeze(ERSP(t,:,:)) * V;
           ERSP_corr(t,:,:) = F_psc(:, 2:end) * Ai(2:end, :);
    GPM_corr = ERSP_corr - mean(ERSP_corr);  % mean over time

`source_spca` below ports this line by line in numpy; it does not call src/nodes/spca_node.py.
MATLAB `cov` normalises by N - 1 like numpy.cov (rows = observations); MATLAB `eig` on a
symmetric matrix uses the symmetric solver, as numpy.linalg.eigh. The tests check that the node
(channels x frequencies x cycle points) gives the same corrected ERSP and GPM within 1e-12 dB.

Reference: Seeber, M., Scherer, R., Wagner, J., Solis-Escalante, T., & Müller-Putz, G. R. (2015).
High and low gamma EEG oscillations in central sensorimotor areas are conversely modulated during
the human gait cycle. *NeuroImage*, *112*, 318-326. https://doi.org/10.1016/j.neuroimage.2015.03.045
"""

from pathlib import Path

import numpy as np
import pytest

from src.gpm import gait_power_modulation
from src.nodes.spca_node import apply_spca_node, fit_spca, project

ROOT = Path(__file__).resolve().parents[1]
TOL = 1e-12


def source_spca(ersp_tcf: np.ndarray, v: np.ndarray | None = None):
    """Literal port of specPCAdenoising.m; input and outputs times x chans x freqs."""
    if v is None:
        cc = np.cov(ersp_tcf.mean(axis=0), rowvar=False)  # cov(squeeze(mean(ERSP)))
        d, vv = np.linalg.eigh(cc)  # [v, d] = eig(CC)
        sort_ix = np.argsort(d)[::-1]  # sort(diag(d), 'descend')
        v = vv[:, sort_ix]
    ai = v.T  # Ai = V.'
    ersp_corr = np.zeros_like(ersp_tcf)
    for t in range(ersp_tcf.shape[0]):
        f_psc = ersp_tcf[t] @ v
        ersp_corr[t] = f_psc[:, 1:] @ ai[1:, :]
    gpm_corr = ersp_corr - ersp_corr.mean(axis=0)
    return ersp_corr, gpm_corr, v


def to_tcf(ersp_cfp: np.ndarray) -> np.ndarray:
    """Channels x freqs x points -> times x chans x freqs (the source layout)."""
    return np.transpose(ersp_cfp, (2, 0, 1))


def compare(ersp_cfp: np.ndarray, freqs: np.ndarray) -> None:
    """Node (8-40 Hz) vs the port on the same rows."""
    node, grid, _ = apply_spca_node(ersp_cfp, freqs, "pc1")
    sel = (freqs >= grid[0]) & (freqs <= grid[-1])
    corr, gpm, _ = source_spca(to_tcf(ersp_cfp[:, sel]))
    assert np.abs(to_tcf(node) - corr).max() < TOL
    assert np.abs(to_tcf(gait_power_modulation(node)) - gpm).max() < TOL


def test_node_equals_source_port_random():
    """Random ERSP with a broadband component: corrected ERSP and GPM equal the port."""
    rng = np.random.default_rng(3)
    freqs = np.arange(8.0, 61.0)
    broad = rng.normal(size=(32, 1, 1)) * np.linspace(1, 3, freqs.size)[None, :, None]
    ersp = broad + rng.normal(size=(32, freqs.size, 101))
    compare(ersp, freqs)


def test_node_with_external_fit_equals_source_port_with_v():
    """A fit on other data (the source's pooled-condition call specPCAdenoising(ERSP, V))."""
    rng = np.random.default_rng(5)
    pooled = rng.normal(size=(32, 33, 101)) + rng.normal(size=(32, 1, 1))
    single = rng.normal(size=(32, 33, 101)) + rng.normal(size=(32, 1, 1))
    proj, _, evecs, _ = fit_spca(pooled, 1)
    _, _, v = source_spca(to_tcf(pooled))
    corr, _, _ = source_spca(to_tcf(single), v)
    assert np.abs(to_tcf(project(single, proj)) - corr).max() < TOL
    assert np.abs(np.abs(evecs.T @ v) - np.eye(33)).max() < 1e-10  # same vectors up to sign


def test_node_equals_source_port_stored_overground_participant():
    """One stored overground participant (primary cohort), 8-40 Hz; needs the local datasets/."""
    from src import config_jacobsen as cj
    from src.reference_ersp import FREQS

    sub = sorted(cj.COHORT_PRIMARY)[0]
    path = ROOT / "datasets" / "jacobsen" / "d05_ersp" / f"sub-{sub}_ersp_beta.npy"
    if not path.exists():
        pytest.skip("local datasets/ not available")
    compare(np.load(path).astype(float), FREQS)
