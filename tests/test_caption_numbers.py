"""Caption numbers in figures/README.md agree with the stored tables they quote."""

import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SECTION = "### Supplementary: beta contrast per channel"
CENTRAL = ["C3", "C1", "Cz", "C2", "C4", "CPz"]


def _section(title):
    text = (ROOT / "figures" / "README.md").read_text(encoding="utf-8")
    start = text.index(title)
    end = text.find("\n### ", start + len(title))
    return " ".join(text[start : end if end > 0 else None].split())


def _contrast(ds):
    path = ROOT / "supplementary/sensitivity/roi_definition/results" / f"{ds}_channel_contrast.tsv"
    return pd.read_csv(path, sep="\t").set_index("channel")["mean_contrast_db"]


def _num(pattern, text):
    m = re.search(pattern, text)
    assert m, pattern
    return [float(g) for g in m.groups()]


def test_contrast_topography_caption_matches_channel_table():
    """Colour limits, channel maxima, central ranges and Cz match the stored channel table."""
    cap = _section(SECTION)
    tm, og = _contrast("stepup"), _contrast("jacobsen")

    lim_tm, lim_og = _num(r"treadmill ±([\d.]+) dB, overground ±([\d.]+) dB", cap)
    assert lim_tm == round(tm.abs().max(), 2)
    assert lim_og == round(og.abs().max(), 2)
    table = (ROOT / "figures" / "README.md").read_text(encoding="utf-8")
    for ds, lim in (("stepup", lim_tm), ("jacobsen", lim_og)):
        topo = f"supplementary/sensitivity/roi_definition/results/{ds}_contrast_topography.png"
        (row,) = _num(rf"`{topo}`[^\n]*?±([\d.]+) dB", table)
        assert row == lim, (ds, row, lim)

    tm_part = cap[cap.index("Treadmill: positive") : cap.index("Overground: positive")]
    og_part = cap[cap.index("Overground: positive") :]

    (fz,) = _num(r"Fz \+([\d.]+) dB", tm_part)
    assert tm.idxmax() == "Fz" and fz == round(tm["Fz"], 2)
    (above,) = _num(r"AF3, AF4, all above \+([\d.]+) dB", tm_part)
    assert tm[["F1", "F2", "Fpz", "AF3", "AF4"]].min() > above
    lo, hi = _num(r"CPz: \+([\d.]+) to \+([\d.]+) dB", tm_part)
    assert (lo, hi) == (round(tm[CENTRAL].min(), 2), round(tm[CENTRAL].max(), 2))
    (cz,) = _num(r"Cz \+([\d.]+) dB", tm_part)
    assert cz == round(tm["Cz"], 2)
    assert (tm > 0).all()

    (i1,) = _num(r"I1 \+([\d.]+) dB", og_part)
    assert og.idxmax() == "I1" and i1 == round(og["I1"], 2)
    lo, hi = _num(r"CPz\) \+([\d.]+) to \+([\d.]+) dB", og_part)
    assert (lo, hi) == (round(og[CENTRAL].min(), 2), round(og[CENTRAL].max(), 2))
    (cz,) = _num(r"Cz \+([\d.]+) dB", og_part)
    assert cz == round(og["Cz"], 2)
    assert (og > 0).all()
