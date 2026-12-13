"""
14_plot_multiverse_sankey.py -- the 54 universes as a Sankey (alluvial) diagram.

Purpose
    Four columns of decision nodes (high-pass cutoff -> ASR -> ICLabel rule -> spectral PCA), one
    ribbon per pair of nodes in adjacent columns; each of the 54 left-to-right paths is one
    universe (3 x 3 x 3 preprocessing universes x spectral PCA off / PC1 removed). A ribbon
    between columns with a and b levels carries 54 / (a b) universes, so the ribbons between the
    first three columns are equal (6 universes) and those into the last column carry 9. Node
    colours of the first three columns as in COMET's default node graph (matplotlib Set2), the
    spectral PCA column another Set2 colour. Drawn from src.config.MULTIVERSE_GRID and SPCA_NODE
    only; it shows the design, no results. The same figure serves both datasets.
Inputs
    src.config.MULTIVERSE_GRID, src.config.SPCA_NODE
Outputs
    figures/multiverse_sankey.png, .svg, .pdf
Manuscript
    Methods, multiverse design (figure of the 54 universes).
Run
    python scripts/14_plot_multiverse_sankey.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch, PathPatch
from matplotlib.path import Path as MPath

from src import plot_style as ps  # noqa: E402
from src.config import (  # noqa: E402
    DIR_FIGURES,
    MULTIVERSE_GRID,
    SPCA_DECISION_LABEL,
    SPCA_NODE,
    SPCA_OPTION_LABELS,
)

# Node order mild -> strict, top -> bottom (labels as in the explorer and the spec curves).
COLUMNS = [
    ("High-pass cutoff", "highpass_hz", [(0.5, "0.5 Hz"), (1.0, "1 Hz"), (2.0, "2 Hz")]),
    ("ASR", "asr_mode", [("off", "ASR off"), ("sd20", "ASR SD 20"), ("sd3", "ASR SD 3")]),
    (
        "IC rule",
        "iclabel_rule",
        [("conservative", "conservative"), ("balanced", "balanced"), ("liberal", "liberal")],
    ),
    (
        SPCA_DECISION_LABEL[0].upper() + SPCA_DECISION_LABEL[1:],
        "spca",
        [(v, SPCA_OPTION_LABELS[v]) for v in SPCA_NODE["spca"]],
    ),
]
# COMET's node colours (Set2) for the first three columns; Set2 orange for spectral PCA.
COLOURS = ["#66c2a5", "#8da0cb", "#ffd92f", "#fc8d62"]
RIBBON = dict(facecolor="#9a9a9a", alpha=0.35, edgecolor="none")

GRID = {**MULTIVERSE_GRID, **SPCA_NODE}
for _, key, levels in COLUMNS:  # same levels as the analysed grid
    assert sorted(v for v, _ in levels) == sorted(GRID[key]), key

N_UNIVERSES = 1
for _, _, levels in COLUMNS:
    N_UNIVERSES *= len(levels)  # 54
UNIT = 0.5  # height of one universe
PAD = 0.7  # box margin above and below the ribbon stack (keeps ribbons off the rounded corners)
GAP = 3.0  # gap between the nodes of a three-level column
COL_X = [0.0, 14.0, 28.0, 42.0]


def node_h(c: int) -> float:
    """Height of a node in column c (its universes plus the margins)."""
    return N_UNIVERSES / len(COLUMNS[c][2]) * UNIT + 2 * PAD


# All columns span the height of a three-level column; fewer nodes get a larger gap.
SPAN = 3 * node_h(0) + 2 * GAP


def node_y(c: int, i: int) -> float:
    """Top edge of node i (0 = top) in column c."""
    k = len(COLUMNS[c][2])
    gap = (SPAN - k * node_h(c)) / (k - 1)
    return -(i * (node_h(c) + gap))


def ribbon(ax, x0, y0, x1, y1, h):
    """Band of height h from (x0, top y0) to (x1, top y1), cubic Bezier edges."""
    xm = (x0 + x1) / 2
    verts = [
        (x0, y0), (xm, y0), (xm, y1), (x1, y1),
        (x1, y1 - h), (xm, y1 - h), (xm, y0 - h), (x0, y0 - h), (x0, y0),
    ]  # fmt: skip
    codes = [MPath.MOVETO] + [MPath.CURVE4] * 3 + [MPath.LINETO] + [MPath.CURVE4] * 3
    codes += [MPath.CLOSEPOLY]
    ax.add_patch(PathPatch(MPath(verts, codes), **RIBBON, zorder=1))


def main(stem: Path) -> None:
    """Draw the Sankey and write <stem>.png, .svg and .pdf."""
    ps.apply_rc()
    fig, ax = plt.subplots(figsize=(10.6, 4.6))
    fs = ps.FS_LABEL
    # box width from the widest label (measured), shared by all nodes
    r = fig.canvas.get_renderer()
    widest = max(
        ax.text(0, 0, lab, fontsize=fs).get_window_extent(r).width
        for _, _, lv in COLUMNS
        for _, lab in lv
    )
    for t in list(ax.texts):
        t.remove()
    ax.set_xlim(-4.5, 46.5)
    ax.set_ylim(-SPAN - 1.0, 6.5)
    # data units per pixel (x) -> box width with padding
    x_per_px = (ax.get_xlim()[1] - ax.get_xlim()[0]) / ax.get_window_extent(r).width
    box_w = widest * x_per_px + 1.2

    # ribbons: column c node i -> column c+1 node j, each carrying N / (ka kb) universes;
    # outgoing stacked by target order, incoming by source order
    for c in range(len(COLUMNS) - 1):
        ka, kb = len(COLUMNS[c][2]), len(COLUMNS[c + 1][2])
        h = N_UNIVERSES / (ka * kb) * UNIT
        xa, xb = COL_X[c] + box_w / 2, COL_X[c + 1] - box_w / 2
        for i in range(ka):
            for j in range(kb):
                y0, y1 = node_y(c, i) - PAD - j * h, node_y(c + 1, j) - PAD - i * h
                ribbon(ax, xa, y0, xb, y1, h)

    for c, (head, _, levels) in enumerate(COLUMNS):
        x = COL_X[c]
        ax.text(x, 2.0, head, ha="center", va="bottom", fontsize=fs, fontweight="bold")
        for i, (_, lab) in enumerate(levels):
            y, hh = node_y(c, i), node_h(c)
            ax.add_patch(
                FancyBboxPatch(
                    (x - box_w / 2, y - hh), box_w, hh,
                    boxstyle="round,pad=0,rounding_size=0.7",
                    facecolor=COLOURS[c], edgecolor="#4d4d4d", linewidth=0.8, zorder=2,
                )
            )  # fmt: skip
            ax.text(x, y - hh / 2, lab, ha="center", va="center", fontsize=fs, zorder=3)
    title_x = (COL_X[1] + COL_X[2]) / 2
    ax.text(title_x, 5.6, "3 × 3 × 3 × 2 = 54 universes", ha="center", va="bottom",
            fontsize=ps.FS_TITLE)  # fmt: skip
    ax.set_axis_off()
    stem.parent.mkdir(parents=True, exist_ok=True)
    # No creation dates and fixed SVG ids, so a rerun writes identical bytes.
    no_date = {"svg": {"Date": None}, "pdf": {"CreationDate": None}, "png": None}
    with plt.rc_context({"svg.hashsalt": "multiverse_sankey"}):
        for ext in ("png", "svg", "pdf"):
            fig.savefig(stem.with_suffix(f".{ext}"), dpi=ps.DPI, bbox_inches="tight",
                        metadata=no_date[ext])  # fmt: skip
    plt.close(fig)


if __name__ == "__main__":
    main(Path(DIR_FIGURES) / "multiverse_sankey")
