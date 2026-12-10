"""Supplementary figure of the GEDAI gate (supplementary/gedai/qc_gedai_gate.py)."""

from __future__ import annotations

from typing import TYPE_CHECKING

import matplotlib.pyplot as plt
import numpy as np

from src import plot_style as ps
from src.ersp import BETA_FMAX, BETA_FMIN

if TYPE_CHECKING:
    from pathlib import Path

    import pandas as pd

SPECTRUM_FMIN, SPECTRUM_FMAX = 5.0, 40.0  # Hz -- spectrum panels
BEFORE_COLOR, AFTER_COLOR = "0.35", ps.TRACE_COLOR
PRIMARY_COLOR, SEPARATE_COLOR = ps.TRACE_COLOR, "#9fb8cf"


def draw_gate_figure(
    spectra: dict[str, tuple[np.ndarray, np.ndarray, np.ndarray]],
    table: pd.DataFrame,
    limit: float,
    trim_s: float,
    out_path: Path,
) -> None:
    """Draw the spectra before / after GEDAI and the % beta removed per participant.

    Parameters
    ----------
    spectra : dict
        Subject -> (freqs, before, after): Cz-ROI Welch PSD (median average,
        V^2/Hz) of the walking segment without its first ``trim_s`` seconds,
        GEDAI fitted on the whole recording (primary fit).
    table : pandas.DataFrame
        Gate table with role, subject, segment, fit, welch_average,
        broadband_multiplier and roi_beta_removed_pct.
    limit : float
        Gate limit, % beta removed.
    trim_s : float
        Seconds removed at the join.
    out_path : pathlib.Path
        PNG path.
    """
    ps.apply_rc()
    subjects = list(spectra)
    n = len(subjects)
    fig = plt.figure(figsize=(11, 2.4 * n + 1.4))
    grid = fig.add_gridspec(n, 2, width_ratios=[1.6, 1], hspace=0.35, wspace=0.3, top=0.9)
    for i, s in enumerate(subjects):
        freqs, before, after = spectra[s]
        ax = fig.add_subplot(grid[i, 0])
        ax.axvspan(BETA_FMIN, BETA_FMAX, color="0.92", zorder=0)
        ax.semilogy(freqs, before * 1e12, color=BEFORE_COLOR, label="before GEDAI")
        ax.semilogy(freqs, after * 1e12, color=AFTER_COLOR, label="after GEDAI")
        ax.set_xlim(SPECTRUM_FMIN, SPECTRUM_FMAX)
        ax.set_title(f"sub-{s}", loc="left")
        ax.set_ylabel("Power (uV^2/Hz)")
        if i == n - 1:
            ax.set_xlabel("Frequency (Hz)")
        else:
            ax.tick_params(labelbottom=False)
        if i == 0:
            ax.legend(loc="upper right", frameon=False)

    ax = fig.add_subplot(grid[:, 1])
    base = table[table.subject.isin(subjects) & (table.segment == "walking_trim")
                 & (table.welch_average == "median")]  # fmt: skip
    primary = base[base.role == "primary"].set_index("subject").roi_beta_removed_pct
    separate = base[(base.fit == "separate")].set_index("subject").roi_beta_removed_pct
    x = np.arange(n)
    ax.bar(
        x - 0.2, primary[subjects], 0.4, color=PRIMARY_COLOR, label="primary (whole-recording fit)"
    )
    ax.bar(
        x + 0.2, separate[subjects], 0.4, color=SEPARATE_COLOR, label="separate fit (sensitivity)"
    )
    for bars in ax.containers:
        ax.bar_label(bars, fmt="%.1f", fontsize=ps.FS_NOTE, padding=2)
    ax.axhline(limit, color="k", ls="--", lw=1, label=f"limit {limit:g} %")
    ax.set_xticks(x, [f"sub-{s}" for s in subjects])
    ax.set_ylabel(f"Beta {BETA_FMIN:g}-{BETA_FMAX:g} Hz removed (%)")
    ax.set_ylim(0, 100)
    ax.legend(loc="upper right", frameon=False)
    ax.set_title("Beta power removed by GEDAI", loc="left")

    ps.add_header(
        fig,
        ps.figure_title("stepup", "Cz-ROI power before and after GEDAI", n),
        f"{ps.ROI_LABEL[0].upper() + ps.ROI_LABEL[1:]}, walking without its first {trim_s:g} s, "
        f"Welch PSD (median), beta {BETA_FMIN:g}-{BETA_FMAX:g} Hz shaded",
    )
    ps.save(fig, out_path)
