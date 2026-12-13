"""Caption numbers in figures/README.md agree with the stored tables they quote."""

import re
from pathlib import Path

import pandas as pd

from src import plot_style as ps
from src.apa import format_p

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

    (po10,) = _num(r"PO10 \+([\d.]+) dB", og_part)
    assert og.idxmax() == "PO10" and po10 == round(og["PO10"], 2)
    k, n = _num(r"positive at (\d+) of (\d+) channels", og_part)
    assert (k, n) == ((og > 0).sum(), len(og))
    negative = re.search(r"\(([\w, ]+) slightly negative, down to -([\d.]+) dB\)", og_part)
    assert negative, "negative channels"
    assert set(negative.group(1).split(", ")) == set(og[og < 0].index)
    assert float(negative.group(2)) == round(-og.min(), 2)
    lo, hi = _num(r"CPz\) \+([\d.]+) to \+([\d.]+) dB", og_part)
    assert (lo, hi) == (round(og[CENTRAL].min(), 2), round(og[CENTRAL].max(), 2))
    (cz,) = _num(r"Cz \+([\d.]+) dB", og_part)
    assert cz == round(og["Cz"], 2)

    off = pd.read_csv(
        ROOT / "supplementary/sensitivity/spca/results/jacobsen_channel_contrast_spca_off.tsv",
        sep="\t",
    ).set_index("channel")["mean_contrast_db"]
    (lim_off,) = _num(r"jacobsen_contrast_topography_spca_off.png` \(±([\d.]+) dB\)", cap)
    assert lim_off == round(off.abs().max(), 2)


def test_roi_sensitivity_caption_matches_tables_with_and_without_spca():
    """Overground ROI sensitivity caption: spectral PCA on (stored) and off (sensitivity copy)."""
    cap = _section("### Supplementary table: ROI sensitivity")
    res = ROOT / "supplementary/sensitivity"
    on = pd.read_csv(res / "roi_definition/results/jacobsen_roi_sensitivity.tsv", sep="\t")
    off = pd.read_csv(res / "spca/results/jacobsen_roi_sensitivity_spca_off.tsv", sep="\t")
    num = r"([\d.]+) / ([\d.]+) / ([\d.]+) / ([\d.]+)"
    t_on = _num(rf"PC1 removed\) t\(13\) = {num}", cap)
    t_off = _num(rf"_spca_off.tsv`\) t\(13\) = {num}", cap)
    assert t_on == [round(x, 2) for x in on["t"]]
    assert t_off == [round(x, 2) for x in off["t"]]
    m_on = _num(rf"{t_on[-1]:.2f} \(\+([\d.]+) / \+([\d.]+) / \+([\d.]+) / \+([\d.]+) dB\)", cap)
    assert m_on == [round(x, 2) for x in on["mean_db"]]

    sens = pd.read_csv(res / "spca/results/jacobsen_reference_spca_sensitivity.tsv", sep="\t")
    head = sens[(sens["band"] == "13-30 Hz") & (sens["roi"] == "headline ROI (linear Cz)")]
    ref = head[head["variant"].str.endswith("(reference)")].iloc[0]
    no = head[head["variant"] == "spectral PCA off"].iloc[0]
    assert abs(ref["t"] - on["t"].iloc[0]) < 1e-3 and abs(no["t"] - off["t"].iloc[0]) < 1e-3


def _signed(s):
    return float(s.replace("−", "-").replace("+", ""))


def _table54(ds):
    path = ROOT / "results" / ds / f"{ds}_multiverse_universes_54.tsv"
    return pd.read_csv(path, sep="\t")


def test_speccurve_54_captions_match_54_tables():
    """Ranges and counts in the 54-universe captions match the merged 54-row tables."""
    for ds, title in (
        ("stepup", "### Treadmill specification curve, 54 universes"),
        ("jacobsen", "### Overground specification curve, 54 universes"),
    ):
        cap, tab = _section(title), _table54(ds)
        off, on = tab[tab.spca == "off"], tab[tab.spca == "pc1"]
        assert len(off) == len(on) == 27 and (on.universe == on.universe.astype(int)).all()
        num = r"([−+]?[\d.]+)"
        m = re.search(
            rf"PC1 removed: contrast {num} to {num} dB, t\((\d+)\) = {num} to {num}, "
            r"(\d+) / 27 universes p < \.05, (\d+) / 27 positive",
            cap,
        )
        assert m, ds
        lo, hi, df, tlo, thi = (_signed(g) for g in m.groups()[:5])
        k_sig, k_pos = int(m.group(6)), int(m.group(7))
        assert (lo, hi) == (round(on.mean_db.min(), 3), round(on.mean_db.max(), 3))
        assert (tlo, thi) == (round(on.t.min(), 2), round(on.t.max(), 2))
        assert df == on.n.iloc[0] - 1
        assert (k_sig, k_pos) == ((on.p < 0.05).sum(), (on.mean_db > 0).sum())
        (k_off,) = _num(r"Spectral PCA off: (\d+) / 27 universes p < \.05", cap)
        assert k_off == (off.p < 0.05).sum()
        a_sig, a_pos = _num(r"All 54: (\d+) / 54 p < \.05, (\d+) / 54 positive", cap)
        assert (a_sig, a_pos) == ((tab.p < 0.05).sum(), (tab.mean_db > 0).sum())


def test_gpm_spca_scale_and_clipping_agree_with_config():
    """GPM sPCA rows and caption: scale = GPM_SPCA_VLIM; figure share = mean of the two panels."""
    table = (ROOT / "figures" / "README.md").read_text(encoding="utf-8")
    cap = _section("### Spectral PCA on the reference pipelines: gait power modulation at Cz")
    for ds, label in (("stepup", "treadmill"), ("jacobsen", "overground")):
        vlim, fig, off, pc1 = _num(
            rf"`figures/{ds}_gpm_spca.png`[^\n]*?±([\d.]+) dB \(([\d.]+) % of the figure: "
            r"spectral PCA off panel ([\d.]+) %, PC1 removed panel ([\d.]+) %\)",
            table,
        )
        assert vlim == ps.GPM_SPCA_VLIM[ds], (ds, vlim)
        assert abs(fig - (off + pc1) / 2) <= 0.006, (ds, fig, off, pc1)  # equal panel sizes
        assert fig <= 100 * ps.MAX_CLIP
        (c_vlim,) = _num(rf"{label} ±([\d.]+) dB", cap)
        assert c_vlim == vlim
        c_fig, c_off, c_pc1 = _num(
            rf"{label} ([\d.]+) % of the figure \(spectral PCA off panel ([\d.]+) %, "
            r"PC1 removed panel ([\d.]+) %",
            cap,
        )
        assert (c_fig, c_off, c_pc1) == (fig, off, pc1)


def test_overground_full_cohort_table_matches_summary_and_decisions():
    """n = 18 table: APA p column, flags, summary counts and the numbers in docs/decisions.md."""
    res = ROOT / "results" / "jacobsen"
    tab = pd.read_csv(res / "jacobsen_multiverse_universes_54_full.tsv", sep="\t")
    assert len(tab) == 54 and set(tab.n) == {18} and set(tab.df) == {17}
    assert sorted(tab.universe) == list(range(1, 55))
    assert (tab.p_apa == tab.p.map(format_p)).all()
    assert (tab.positive == (tab.mean_db > 0)).all()
    assert (tab.p_below_05 == (tab.p < 0.05)).all()
    off, on = tab[tab.spca == "off"], tab[tab.spca == "pc1"]

    summary = (res / "jacobsen_multiverse_54_full_summary.txt").read_text(encoding="utf-8")
    for label, part, k in (("sPCA off", off, 27), ("sPCA on", on, 27), ("all 54", tab, 54)):
        line = next(x for x in summary.splitlines() if x.startswith(label))
        lo, hi = _num(r"contrast (\S+) to (\S+) dB", line.replace("−", "-"))
        assert (lo, hi) == (round(part.mean_db.min(), 3), round(part.mean_db.max(), 3))
        sig, pos = _num(rf"p < \.05 in (\d+)/{k}; positive in (\d+)/{k}", line)
        assert (sig, pos) == (part.p_below_05.sum(), part.positive.sum())

    dec = " ".join((ROOT / "docs" / "decisions.md").read_text(encoding="utf-8").split())
    seg = dec[dec.index("overground full cohort (n = 18;") :]
    lo, hi = _num(r"PC1 removed \+([\d.]+) to \+([\d.]+) dB", seg)
    assert (lo, hi) == (round(on.mean_db.min(), 3), round(on.mean_db.max(), 3))
    (k_on,) = _num(r"(\d+) / 27 p < \.05, 27 / 27 positive", seg)
    assert k_on == on.p_below_05.sum() == 24
