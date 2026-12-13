"""Spectral PCA (sPCA) decision node: remove the first spectral principal component.

What is fitted
--------------
One fit per participant and per universe (or per reference pipeline), on that participant's
walking ERSP of that pipeline (one walking condition per participant: treadmill CS, overground
easy).

- Data: the warped all-channel ERSP, dB re standing, shape (n_channels, n_freqs, n_points)
  (n_points = 101 gait-cycle bins), restricted to the fit grid (SPCA_FIT_FMIN-SPCA_FIT_FMAX,
  8-40 Hz in 1 Hz steps = 33 rows; Morlet rows are computed independently, so taking the rows of
  a wider TFR equals computing the TFR on this grid).
- Matrix fitted: m = ERSP averaged over the cycle points, shape (n_channels, n_freqs).
  Channels are the observations, frequencies the features.
- Covariance: np.cov(m, rowvar=False), n_freqs x n_freqs. Each frequency is centred across
  channels; no scaling (covariance, not correlation).
- Decomposition: np.linalg.eigh, eigenvalues re-sorted descending; V = eigenvectors (columns).
- Projection: P = V[:, k:] V[:, k:]^T with k = SPCA_N_REJECT = 1 (PC1 removed). At every cycle
  point, ERSP(ch, :, t) -> ERSP(ch, :, t) P. The projection is applied to the uncentred ERSP and
  no mean is re-added. P does not depend on the sign of the eigenvectors.

PC1 is "the first spectral principal component": the frequency profile with the largest share
of the across-channel covariance of the cycle-averaged spectrum. The node does not label it.

fit_spca and project are the functions behind the earlier read-only checks
(archive/results/diag_spca/scripts/spca_unit.py), unchanged, so the numbers reproduce those
reports (tests/test_spca_node.py).
"""

import numpy as np

from src.config import SPCA_FIT_FMAX, SPCA_FIT_FMIN, SPCA_N_REJECT, SPCA_NODE


def fit_spca(ersp: np.ndarray, n_reject: int):
    """Fit the spectral PCA of one participant's ERSP.

    Parameters
    ----------
    ersp : numpy.ndarray, shape (n_channels, n_freqs, n_points)
        ERSP (dB) on the fit grid.
    n_reject : int
        Number of leading components removed by the returned projector (0 = identity).

    Returns
    -------
    proj : numpy.ndarray, shape (n_freqs, n_freqs)
        V[:, n_reject:] V[:, n_reject:]^T.
    evals : numpy.ndarray, shape (n_freqs,)
        Eigenvalues, descending.
    evecs : numpy.ndarray, shape (n_freqs, n_freqs)
        Eigenvectors (columns) in the same order.
    m : numpy.ndarray, shape (n_channels, n_freqs)
        The cycle-averaged ERSP that was fitted.
    """
    m = ersp.mean(axis=2)  # (n_ch, n_freqs)
    evals, evecs = np.linalg.eigh(np.cov(m, rowvar=False))
    order = np.argsort(evals)[::-1]
    evals, evecs = evals[order], evecs[:, order]
    keep = evecs[:, n_reject:]
    return keep @ keep.T, evals, evecs, m


def project(ersp: np.ndarray, proj: np.ndarray) -> np.ndarray:
    """Apply a frequency-space projector at every channel and cycle point."""
    return np.einsum("cfp,fg->cgp", ersp, proj)


def fit_grid_mask(
    freqs: np.ndarray, fmin: float = SPCA_FIT_FMIN, fmax: float = SPCA_FIT_FMAX
) -> np.ndarray:
    """Boolean mask of the frequency rows inside the fit grid."""
    return (freqs >= fmin) & (freqs <= fmax)


def apply_spca_node(
    ersp: np.ndarray,
    freqs: np.ndarray,
    level: str,
    fmin: float = SPCA_FIT_FMIN,
    fmax: float = SPCA_FIT_FMAX,
) -> tuple[np.ndarray, np.ndarray, dict]:
    """Apply the spectral PCA node at one level.

    Parameters
    ----------
    ersp : numpy.ndarray, shape (n_channels, n_freqs, n_points)
        Warped all-channel ERSP, dB re standing.
    freqs : numpy.ndarray, shape (n_freqs,)
        Frequency axis of ``ersp``.
    level : {"off", "pc1"}
        Node level (src.config.SPCA_NODE).
    fmin, fmax : float
        Fit grid (default 8-40 Hz).

    Returns
    -------
    out : numpy.ndarray, shape (n_channels, n_grid, n_points)
        The ERSP on the fit grid: unchanged ("off") or with PC1 removed ("pc1").
    grid : numpy.ndarray, shape (n_grid,)
        Frequencies of ``out``.
    info : dict
        ``pc1_share`` (PC1 eigenvalue / sum of eigenvalues), ``pc1_loading`` (PC1 eigenvector,
        sign set so the loadings sum to >= 0), ``evals``. Empty for "off".

    Raises
    ------
    ValueError
        Unknown level, or a non-finite input or fit (the caller must stop; no participant is
        dropped).
    """
    if level not in SPCA_NODE["spca"]:
        raise ValueError(f"unknown spca level {level!r}")
    sel = fit_grid_mask(freqs, fmin, fmax)
    e = np.asarray(ersp, dtype=float)[:, sel]
    if not np.isfinite(e).all():
        raise ValueError("non-finite ERSP")
    if level == "off":
        return e, freqs[sel], {}
    proj, evals, evecs, _ = fit_spca(e, SPCA_N_REJECT)
    if not (np.isfinite(evals).all() and np.isfinite(proj).all()):
        raise ValueError("non-finite sPCA fit")
    v1 = evecs[:, 0] * (1.0 if evecs[:, 0].sum() >= 0 else -1.0)
    info = {"pc1_share": float(evals[0] / evals.sum()), "pc1_loading": v1, "evals": evals}
    return project(e, proj), freqs[sel], info


def remove_directions(ersp: np.ndarray, directions: np.ndarray) -> np.ndarray:
    """Remove arbitrary frequency-space directions (controls): ERSP (I - U U^T), U orthonormalised.

    Parameters
    ----------
    ersp : numpy.ndarray, shape (n_channels, n_freqs, n_points)
    directions : numpy.ndarray, shape (n_freqs,) or (n_freqs, k)
    """
    u = np.asarray(directions, dtype=float).reshape(ersp.shape[1], -1)
    q, _ = np.linalg.qr(u)
    return project(ersp, np.eye(ersp.shape[1]) - q @ q.T)
