"""Reference-pipeline ERSP input, with the spectral PCA node where the dataset's reference uses it.

The stored stage-5 arrays (06_gaitcycles2tfr: ERSP 8-60 Hz, double-stance and swing maps) are
never rewritten. When the reference of a dataset uses spectral PCA (src.config.SPCA_REFERENCE:
overground yes, treadmill no), the loaders here apply the node (src.nodes.spca_node, level
"pc1", fit grid SPCA_REFERENCE_FIT, one fit per participant on that participant's ERSP) and
return the corrected ERSP on the fit grid (8-40 Hz); the phase maps are its double-stance and
swing means. Otherwise they return the stored arrays unchanged, on the stored grid (8-60 Hz).

BETAGAIT_REFERENCE_SPCA=off|pc1 overrides the setting for one run; outputs of such a run go to
the spectral PCA sensitivity folder with a suffix (reference_output_path), so the reference
outputs are never overwritten by a sensitivity run.
"""

import os
from pathlib import Path

import numpy as np

from src.config import DATASET, DIR_SUPP, SPCA_REFERENCE, SPCA_REFERENCE_FIT, TFR_N_POINTS
from src.ersp import load_reference_anchors, phase_split_indices
from src.nodes.spca_node import apply_spca_node
from src.paths import get_dataset_dirs
from src.reference_ersp import FREQS

DIR_SENS_SPCA = DIR_SUPP / "sensitivity" / "spca" / "results"


def reference_spca(dataset: str = DATASET) -> bool:
    """Return whether the dataset's reference pipeline applies spectral PCA (env override)."""
    env = os.environ.get("BETAGAIT_REFERENCE_SPCA")
    if env is not None:
        if env not in ("off", "pc1"):
            raise ValueError(f"BETAGAIT_REFERENCE_SPCA must be off or pc1, not {env!r}")
        return env == "pc1"
    return SPCA_REFERENCE[dataset]


def reference_output_path(path: Path, dataset: str = DATASET) -> Path:
    """Return ``path``, or its sensitivity copy if this run overrides the dataset's setting.

    A run with the dataset's own setting writes the reference output itself. A run with the
    other setting (BETAGAIT_REFERENCE_SPCA) writes
    supplementary/sensitivity/spca/results/<stem>_spca_<off|pc1><suffix>.
    """
    on = reference_spca(dataset)
    if on == SPCA_REFERENCE[dataset]:
        return Path(path)
    return DIR_SENS_SPCA / f"{Path(path).stem}_spca_{'pc1' if on else 'off'}{Path(path).suffix}"


def spca_label(dataset: str = DATASET) -> str:
    """Short label for figure notes and reports."""
    lo, hi = SPCA_REFERENCE_FIT
    if reference_spca(dataset):
        return f"spectral PCA: PC1 removed (fit {lo:g}-{hi:g} Hz per participant)"
    return "spectral PCA: off"


def reference_ersp(subject: str, ersp_dir: Path, spca: bool) -> tuple[np.ndarray, np.ndarray]:
    """Return one participant's reference ERSP and its frequencies.

    Parameters
    ----------
    subject : str
        Participant ID.
    ersp_dir : pathlib.Path
        Folder of the stage-5 outputs.
    spca : bool
        Apply the spectral PCA node (PC1 removed, fit grid SPCA_REFERENCE_FIT).

    Returns
    -------
    ersp : numpy.ndarray, shape (n_channels, n_freqs, TFR_N_POINTS)
        Stored ERSP (spca False, dtype as stored) or the corrected ERSP (float64, fit grid).
    freqs : numpy.ndarray
    """
    ersp = np.load(Path(ersp_dir) / f"sub-{subject}_ersp_beta.npy")
    if not spca:
        return ersp, FREQS
    out, grid, _ = apply_spca_node(ersp, FREQS, "pc1", *SPCA_REFERENCE_FIT)
    return out, grid


def reference_phase_maps(
    subject: str, ersp_dir: Path, spca: bool, dataset: str = DATASET
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return one participant's double-stance and swing maps (n_channels, n_freqs) and freqs.

    spca False: the stored stage-5 maps. spca True: the double-stance and swing means of the
    corrected ERSP (the same phase windows as stage 5, from the dataset's reference anchors).
    """
    ersp_dir = Path(ersp_dir)
    if not spca:
        return (np.load(ersp_dir / f"sub-{subject}_ersp_double_stance.npy"),
                np.load(ersp_dir / f"sub-{subject}_ersp_swing.npy"), FREQS)  # fmt: skip
    ersp, grid = reference_ersp(subject, ersp_dir, True)
    anchors = load_reference_anchors(get_dataset_dirs(dataset)["anchors"])
    ds, sw = phase_split_indices(anchors, n_points=TFR_N_POINTS)
    return ersp[..., ds].mean(axis=-1), ersp[..., sw].mean(axis=-1), grid
