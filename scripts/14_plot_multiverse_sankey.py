"""
14_plot_multiverse_sankey.py -- the 27 universes as a Sankey (alluvial) diagram.

Purpose
    Three columns of decision nodes (high-pass cutoff -> ASR -> ICLabel rule), one ribbon per
    pair of adjacent decisions; every ribbon carries 3 universes, so all ribbons have the same
    width, and each of the 27 left-to-right paths is one universe. Node colours per column as in
    COMET's default node graph (matplotlib Set2), which this figure replaces. Drawn from
    src.config.MULTIVERSE_GRID only; it shows the design, no results. The same figure serves
    both datasets.
Inputs
    src.config.MULTIVERSE_GRID
Outputs
    figures/multiverse_sankey.png, .svg, .pdf
Manuscript
    Methods, multiverse design (figure of the 27 universes).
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
from src.config import DIR_FIGURES, MULTIVERSE_GRID  # noqa: E402

# Node order mild -> strict, top -> bottom (labels as in the explorer and the spec curves).
COLUMNS = [
    ("High-pass cutoff", "highpass_hz", [(0.5, "0.5 Hz"), (1.0, "1 Hz"), (2.0, "2 Hz")]),
    ("ASR", "asr_mode", [("off", "ASR off"), ("sd20", "ASR SD 20"), ("sd3", "ASR SD 3")]),
    (
        "IC rule",
        "iclabel_rule",
        [("conservative", "conservative"), ("balanced", "balanced"), ("liberal", "liberal")],
    ),
]
COLOURS = ["#66c2a5", "#8da0cb", "#ffd92f"]  # COMET's node colours (Set2), one per column
RIBBON = dict(facecolor="#9a9a9a", alpha=0.35, edgecolor="none")

for _, key, levels in COLUMNS:  # same levels as the analysed grid
    assert sorted(v for v, _ in levels) == sorted(MULTIVERSE_GRID[key]), key

N_PER_NODE = 9  # universes through each node
UNIT = 1.0  # height of one universe
PAD = 0.7  # box margin above and below the ribbon stack (keeps ribbons off the rounded corners)
NODE_H = N_PER_NODE * UNIT + 2 * PAD
GAP = 3.0
COL_X = [0.0, 14.0, 28.0]


def node_y(i: int) -> float:
    """Top edge of node i (0 = top)."""
    return -(i * (NODE_H + GAP))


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
    fig, ax = plt.subplots(figsize=(8.0, 4.6))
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
    ax.set_xlim(-4.5, 32.5)
    ax.set_ylim(node_y(2) - NODE_H - 1.0, 6.5)
    # data units per pixel (x) -> box width with padding
    x_per_px = (ax.get_xlim()[1] - ax.get_xlim()[0]) / ax.get_window_extent(r).width
    box_w = widest * x_per_px + 1.2

    # ribbons: column c node i -> column c+1 node j, each carrying 3 universes;
    # outgoing stacked by target order, incoming by source order
    h = 3 * UNIT
    for c in range(2):
        xa, xb = COL_X[c] + box_w / 2, COL_X[c + 1] - box_w / 2
        for i in range(3):
            for j in range(3):
                ribbon(ax, xa, node_y(i) - PAD - j * h, xb, node_y(j) - PAD - i * h, h)

    for c, (head, _, levels) in enumerate(COLUMNS):
        x = COL_X[c]
        ax.text(x, 2.0, head, ha="center", va="bottom", fontsize=fs, fontweight="bold")
        for i, (_, lab) in enumerate(levels):
            y = node_y(i)
            ax.add_patch(
                FancyBboxPatch(
                    (x - box_w / 2, y - NODE_H), box_w, NODE_H,
                    boxstyle="round,pad=0,rounding_size=0.7",
                    facecolor=COLOURS[c], edgecolor="#4d4d4d", linewidth=0.8, zorder=2,
                )
            )  # fmt: skip
            ax.text(x, y - NODE_H / 2, lab, ha="center", va="center", fontsize=fs, zorder=3)
    ax.text(COL_X[1], 5.6, "3 × 3 × 3 = 27 universes", ha="center", va="bottom",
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
