"""
Linear spatial filter for EEG beta ERSP analysis.

Computes distance-weighted channel weights centered on a reference
electrode. Weights decay linearly with 3D Euclidean distance from the
reference channel: w_i = 1 - (d_i / d_max), where d_max is the maximum
distance across all electrodes with valid positions. This defines a
sensorimotor ROI that weights near-center channels more strongly.

The weight topography can be plotted as a Methods figure to show
which channels contribute to the analysis.

References
----------
Petersen et al. 2012 J Physiol 590:2443 — beta ERS at heel contact
Bulea et al. 2015 Front Hum Neurosci 9:247 — beta ERD during swing
Seeber et al. 2015 Front Hum Neurosci 9:1 — gait phase beta dynamics
"""

from pathlib import Path

import mne
import numpy as np

from src.config import ROI_CENTER_CH

# Projection sphere for mne.viz.plot_topomap (display only; channel
# positions, ROI weights and every ERSP/statistical value use the 3-D
# positions and never this sphere). The geometry diagnostic is archived outside
# the repository.
# The sphere is centred under Cz (x, y of Cz) at the head-frame z = 0 with
# the nominal head radius 0.095 m (HEAD_RADIUS_M in src/pipeline_steps.py).
# - Overground (electrodes.tsv on a sphere of 0.095 m around the origin):
#   Cz sits at (0, 0), so this equals the previous (0, 0, 0, 0.095).
# - Treadmill (standard_1005 template): the head-frame origin lies between
#   the ears, 2.8 cm behind Cz, so the origin sphere put Fpz at 1.08 R and
#   Oz at 0.65 R. Centred under Cz, Fpz is at 0.80 R and Oz at 0.90 R; only
#   the mastoids M1/M2 (below the equator) project outside the circle.
# Fitted spheres ('auto', 'eeglab') put the Fp/AF row outside the circle
# for the template (Fpz 1.13 / 1.15 R).
TOPOMAP_HEAD_RADIUS = 0.095
# Channels left out when sizing the colour mask (mastoid reference sites):
# the mask is the head circle unless other channels lie outside it.
TOPOMAP_MASK_EXCLUDE = ("M1", "M2", "A1", "A2")


def topomap_sphere(info: mne.Info, center_ch: str = ROI_CENTER_CH) -> np.ndarray:
    """Projection sphere for plot_topomap: (x_Cz, y_Cz, 0, 0.095 m)."""
    x, y = info["chs"][info["ch_names"].index(center_ch)]["loc"][:2]
    return np.array([x, y, 0.0, TOPOMAP_HEAD_RADIUS])


def topomap_outlines(info: mne.Info, sphere: np.ndarray) -> dict:
    """Head, nose and ears for ``sphere``, with the colour mask centred on it.

    MNE 1.11 (``_make_head_outlines``) sizes the mask from the channel
    distances to (0, 0), not to the sphere centre, so an off-origin sphere
    enlarges and shifts the coloured disc. Here the mask is a circle around
    the sphere centre that reaches the outermost channel (mastoids excluded),
    and never less than the head circle.
    """
    from mne.channels.layout import _find_topomap_coords
    from mne.viz.topomap import _make_head_outlines

    sphere = np.asarray(sphere, float)
    picks = [i for i, n in enumerate(info["ch_names"]) if n not in TOPOMAP_MASK_EXCLUDE]
    xy = _find_topomap_coords(info, picks=picks, sphere=sphere) - sphere[:2]
    scale = max(1.0, float(np.hypot(*xy.T).max()) * 1.01 / sphere[3])
    out = _make_head_outlines(sphere, np.zeros((1, 2)), "head", (0.0, 0.0))
    hx, hy = out["head"]
    out["mask_pos"] = (sphere[0] + scale * (hx - sphere[0]), sphere[1] + scale * (hy - sphere[1]))
    out["clip_radius"] = (sphere[3] * scale,) * 2
    out["clip_origin"] = (sphere[0], sphere[1])
    return out


def topomap_kwargs(info: mne.Info) -> dict:
    """sphere, outlines and extrapolate for mne.viz.plot_topomap; one sphere throughout."""
    sphere = topomap_sphere(info)
    return dict(sphere=sphere, outlines=topomap_outlines(info, sphere), extrapolate="head")


def linear_roi_weights(
    info: mne.Info,
    center_ch: str = ROI_CENTER_CH,
) -> np.ndarray:
    """
    Compute linear distance weights centered on a reference channel.

    w_i = 1 - (d_i / d_max), where d_i is the 3D Euclidean distance from
    each electrode to center_ch and d_max is the maximum distance across
    all electrodes with valid positions. Weights are normalised to sum to 1.0.

    Channels with missing or zero electrode positions receive weight 0.

    Parameters
    ----------
    info : mne.Info
        Info containing electrode positions.
    center_ch : str
        Name of the reference channel (default ``ROI_CENTER_CH``).

    Returns
    -------
    weights : np.ndarray, shape (n_ch,)
        Normalised linear weights. Sums to 1.0.

    Raises
    ------
    ValueError
        If center_ch is not in info.ch_names or has no position, or if the
        distances or weights are all zero.
    """
    if center_ch not in info.ch_names:
        raise ValueError(f"Center channel '{center_ch}' not in info")

    # Extract 3D positions in metres, convert to mm
    positions = np.array(
        [info["chs"][i]["loc"][:3] * 1000.0 for i in range(len(info.ch_names))]
    )  # (n_ch, 3) in mm

    center_idx = info.ch_names.index(center_ch)
    center_pos = positions[center_idx]

    if not np.any(center_pos != 0):
        raise ValueError(f"Center channel '{center_ch}' has no electrode position")

    # Euclidean distance from center in mm
    dists = np.linalg.norm(positions - center_pos, axis=1)  # (n_ch,)

    # Identify channels with valid positions
    has_pos = np.array([np.any(positions[i] != 0) for i in range(len(info.ch_names))])

    valid_dists = dists[has_pos]
    d_max = valid_dists.max()
    if d_max == 0:
        raise ValueError("All electrodes are at the same position — check positions")

    # Linear weights: w_i = 1 - (d_i / d_max), clamped to [0, 1]
    weights = np.zeros(len(info.ch_names))
    weights[has_pos] = np.clip(1.0 - (valid_dists / d_max), 0.0, 1.0)

    # Normalise
    total = weights.sum()
    if total == 0:
        raise ValueError("All channel weights are zero — check positions")
    weights /= total

    return weights


def apply_linear_roi(
    ersp: np.ndarray,
    weights: np.ndarray,
) -> np.ndarray:
    """
    Apply linear ROI weights to an ERSP array.

    Computes the weighted sum across channels, collapsing the channel
    dimension.

    Parameters
    ----------
    ersp : np.ndarray
        ERSP array. Channel axis must be axis 0.
        Accepted shapes:
          (n_ch, n_freqs, n_times)  → returns (n_freqs, n_times)
          (n_ch, n_freqs)           → returns (n_freqs,)
    weights : np.ndarray, shape (n_ch,)
        Normalised weights from linear_roi_weights().

    Returns
    -------
    np.ndarray
        ERSP with the channel dimension collapsed.

    Raises
    ------
    ValueError
        If the channel counts of ``ersp`` and ``weights`` differ.
    """
    if ersp.shape[0] != weights.shape[0]:
        raise ValueError(
            f"Channel count mismatch: ersp has {ersp.shape[0]} channels "
            f"but weights has {weights.shape[0]}"
        )
    # Reshape weights for broadcasting: (n_ch,) → (n_ch, 1, 1) or (n_ch, 1)
    w = weights.reshape((-1,) + (1,) * (ersp.ndim - 1))
    return (ersp * w).sum(axis=0)


def plot_weight_topography(
    weights: np.ndarray,
    info: mne.Info,
    subject: str,
    out_path: Path,
    center_ch: str = ROI_CENTER_CH,
) -> None:
    """
    Save a topography plot of the linear ROI weights.

    Parameters
    ----------
    weights : np.ndarray
        Weight vector from linear_roi_weights().
    info : mne.Info
        Info with electrode positions.
    subject : str
        Subject ID for the title.
    out_path : Path
        Output PNG path.
    center_ch : str
        Reference channel name (title only).
    """
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(4, 4))
    mne.viz.plot_topomap(
        weights,
        info,
        axes=ax,
        show=False,
        cmap="Reds",
        vlim=(0, weights.max()),
        contours=4,
        **topomap_kwargs(info),
    )
    ax.set_title(
        f"sub-{subject}  Linear ROI weights\ncenter={center_ch}",
        fontsize=9,
    )
    fig.tight_layout()
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
