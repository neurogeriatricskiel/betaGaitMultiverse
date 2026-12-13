"""
15_spca_reference.py -- reference pipelines with and without spectral PCA (sPCA).

Purpose
    Apply the spectral PCA node (src/nodes/spca_node.py: first spectral principal component
    removed, one fit per participant) to the stored reference ERSPs and report the double
    stance - swing contrast with and without it, for the headline ROI (linear Cz ROI), the
    no-frontal ROI (Fp*/AF* removed), the narrow ROI (5 channels nearest Cz; src.roi_diagnostics)
    and Cz alone, in 13-30 Hz and 20-30 Hz. Fit grid 8-40 Hz (the node); the 8-60 Hz fit is
    written as a sensitivity table. One-sample t-tests against 0, two-sided, uncorrected.
    Treadmill: reference cohort (n = 17). Overground: primary (n = 14) and full (n = 18).
    QC: the sPCA-off values must equal the stored reference values (per participant within
    1e-6 dB against the stored phase maps; group values against the stored ROI tables at
    their printed precision); the script stops otherwise.
Inputs
    datasets/<ds>/d05_ersp/sub-*_ersp_beta.npy, _ersp_double_stance.npy, _ersp_swing.npy,
    _roi_weights.npy; datasets/<ds>/d03_clean/sub-*_desc-icaClean_concat_raw.fif (positions);
    supplementary/sensitivity/roi_definition/results/<ds>_roi_sensitivity.tsv,
    <ds>_channel_contrast.tsv (stored values for the check; overground: their spectral PCA off
    copies in supplementary/sensitivity/spca/results/, as its reference applies spectral PCA)
Outputs
    results/<ds>/<ds>_spca_reference.txt          group table, fit grid 8-40 Hz
    results/<ds>/<ds>_spca_pc1_loading.tsv        PC1 frequency loading (group mean, min, max)
    supplementary/sensitivity/spca/results/<ds>_spca_reference_fit8-60.txt   8-60 Hz fit
    supplementary/sensitivity/spca/results/jacobsen_reference_spca_sensitivity.tsv   (overground,
        whose reference applies spectral PCA: sPCA off / node 8-40 Hz (the reference) / node
        8-60 Hz, primary cohort, four ROIs, 13-30 and 20-30 Hz; group level)
    figures/<ds>_gpm_spca.png                     Cz GPM without / with sPCA, 8-40 Hz
    figures/<ds>_topo_spca.png                    DS - swing topographies without / with sPCA
    archive/participant_level/<ds>/<ds>_spca_reference_subjects.tsv   (per participant; local)
Manuscript
    Supplement, spectral PCA node; Methods, multiverse nodes.
Run
    BETAGAIT_DATASET=<stepup|jacobsen> python scripts/15_spca_reference.py   (light, < 1 min)
"""

import matplotlib

matplotlib.use("Agg")
import matplotlib.gridspec as gridspec  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import mne  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from src import plot_style as ps  # noqa: E402
from src.apa import format_number, format_p, format_test  # noqa: E402
from src.config import (  # noqa: E402
    DATASET,
    DIR_FIGURES,
    DIR_RESULTS_DS,
    DIR_SENS_ROI,
    DIR_SUPP,
    ROI_CENTER_CH,
    SPCA_FIT_FMAX,
    SPCA_FIT_FMIN,
    SPCA_REFERENCE,
    participant_dir,
)
from src.ersp import load_reference_anchors, phase_split_indices  # noqa: E402
from src.gpm import gait_power_modulation  # noqa: E402
from src.nodes.spca_node import apply_spca_node, fit_spca, project  # noqa: E402
from src.paths import get_dataset_dirs  # noqa: E402
from src.qc import load_cohort_variants  # noqa: E402
from src.reference_ersp import FREQS  # noqa: E402
from src.reference_stats import phase_beta_values  # noqa: E402
from src.roi_diagnostics import load_phase_maps, roi_test, roi_variants  # noqa: E402
from src.spatial_filter import topomap_kwargs  # noqa: E402

BANDS = {"13-30 Hz": (13.0, 30.0), "20-30 Hz": (20.0, 30.0)}
ROIS = {"stored": "headline ROI (linear Cz)", "without_frontal": "no-frontal ROI",
        "narrow": "narrow ROI (5 nearest Cz)", "cz": "Cz alone"}  # fmt: skip
GRIDS = {"8-40": (SPCA_FIT_FMIN, SPCA_FIT_FMAX), "8-60": (SPCA_FIT_FMIN, float(FREQS[-1]))}
DIR_SENS_SPCA = DIR_SUPP / "sensitivity" / "spca" / "results"
TOL_DB = 1e-6


def cohorts(dirs: dict) -> dict[str, list[str]]:
    """Return the reference cohorts (treadmill: stored ERSP; overground: primary and full)."""
    if DATASET == "jacobsen":
        v = load_cohort_variants()
        return {"primary": list(v["PRIMARY"]), "full": list(v["FULL"])}
    from src.config import SUBJECTS

    subs = [s for s in SUBJECTS if (dirs["ersp"] / f"sub-{s}_ersp_double_stance.npy").exists()]
    return {"reference": subs}


def channel_contrasts(ersp: np.ndarray, freqs: np.ndarray, ds, sw) -> dict[str, np.ndarray]:
    """Per-channel DS - swing (n_ch,) in each band, dB."""
    out = {}
    for b, (lo, hi) in BANDS.items():
        sel = (freqs >= lo) & (freqs <= hi)
        x = ersp[:, sel]
        out[b] = x[..., ds].mean(-1).mean(-1) - x[..., sw].mean(-1).mean(-1)
    return out


def participant_versions(sub: str, dirs: dict, ds, sw) -> dict:
    """Channel contrasts, Cz GPM (fit grid) and PC1 info of one participant, per grid and level."""
    e = np.load(dirs["ersp"] / f"sub-{sub}_ersp_beta.npy").astype(float)
    res = {}
    for g, (lo, hi) in GRIDS.items():
        for level in ("off", "pc1"):
            out, freqs, info = apply_spca_node(e, FREQS, level, lo, hi)
            res[(g, level)] = {"c": channel_contrasts(out, freqs, ds, sw), "info": info,
                               "freqs": freqs, "ersp": out if g == "8-40" else None}  # fmt: skip
    # The 8-60 Hz node output equals the earlier reports' fit_spca/project on all 53 rows.
    proj, *_ = fit_spca(e, 1)
    old = channel_contrasts(project(e, proj), FREQS, ds, sw)
    for b in BANDS:
        if np.abs(old[b] - res[("8-60", "pc1")]["c"][b]).max() > TOL_DB:
            raise SystemExit(f"sub-{sub}: 8-60 Hz node output differs from fit_spca/project")
    return res


def stored_off(name: str):
    """Return the stored sPCA-off ROI table (the sPCA-off copy where the reference uses sPCA).

    Overground: its reference applies spectral PCA (src.config.SPCA_REFERENCE), so the
    sPCA-off tables are the copies in supplementary/sensitivity/spca/results/.
    """
    if not SPCA_REFERENCE[DATASET]:
        return DIR_SENS_ROI / name
    stem, ext = name.rsplit(".", 1)
    return DIR_SENS_SPCA / f"{stem}_spca_off.{ext}"


def check_off(subs, dirs, fits, maps, variants, cz_idx, cname) -> list[str]:
    """Stop unless the sPCA-off values equal the stored reference values."""
    worst = 0.0
    for i, s in enumerate(subs):
        bd, bs = phase_beta_values(s, dirs["ersp"])
        w = maps.weights[i] / maps.weights[i].sum()
        mine = float(w @ fits[i][("8-40", "off")]["c"]["13-30 Hz"])
        worst = max(worst, abs(mine - (bd - bs)))
    if worst > TOL_DB:
        raise SystemExit(f"QC FAILED ({cname}): sPCA-off ROI differs from stored by {worst:.2e} dB")
    lines = [f"  QC sPCA off = stored: per participant max |diff| {worst:.1e} dB (ROI 13-30 Hz)"]
    primary = cname in ("reference", "primary")
    if primary:
        stored = pd.read_csv(stored_off(f"{DATASET}_roi_sensitivity.tsv"), sep="\t", index_col=0)
        chan = pd.read_csv(stored_off(f"{DATASET}_channel_contrast.tsv"), sep="\t", index_col=0)
        c = np.array([f[("8-40", "off")]["c"]["13-30 Hz"] for f in fits])
        for roi in ("stored", "without_frontal", "narrow"):
            r = roi_test(variants[roi], c)
            ok = (round(r["mean"], 4) == round(stored.loc[roi, "mean_db"], 4)
                  and round(r["t"], 4) == round(stored.loc[roi, "t"], 4))  # fmt: skip
            if not ok:
                raise SystemExit(f"QC FAILED ({cname}): {roi} differs from the stored ROI table")
        czv = c[:, cz_idx]
        t = float(np.mean(czv) / (np.std(czv, ddof=1) / np.sqrt(len(czv))))
        if not (round(czv.mean(), 4) == round(chan.loc[ROI_CENTER_CH, "mean_contrast_db"], 4)
                and round(t, 3) == round(chan.loc[ROI_CENTER_CH, "t"], 3)):  # fmt: skip
            raise SystemExit(f"QC FAILED ({cname}): Cz differs from the stored channel table")
        lines.append("  QC sPCA off = stored ROI tables (headline, no-frontal, narrow, Cz; "
                     "13-30 Hz): equal at the stored precision")  # fmt: skip
    return lines


def stat_line(values: np.ndarray) -> str:
    """APA-style group summary of per-participant values."""
    from scipy.stats import ttest_1samp

    t, p = ttest_1samp(values, 0.0)
    k, n = int((values > 0).sum()), len(values)
    return f"M = {format_number(values.mean(), 3)} dB, {format_test(t, n - 1, p)}, {k}/{n} positive"


def roi_values(fits, grid, level, band, variants, cz_idx) -> dict[str, np.ndarray]:
    """Per-participant ROI / Cz values for one grid, level and band."""
    c = np.array([f[(grid, level)]["c"][band] for f in fits])
    out = {
        roi: roi_test(variants[roi], c)["values"] for roi in ("stored", "without_frontal", "narrow")
    }
    out["cz"] = c[:, cz_idx]
    return out


def report(grid: str, all_fits: dict, ctx: dict) -> tuple[list[str], list[dict]]:
    """Report lines and per-participant rows for one fit grid."""
    lo, hi = GRIDS[grid]
    lines = [
        f"Spectral PCA (sPCA) on the {DATASET} reference pipeline: double stance - swing, "
        "dB re standing",
        f"Node: first spectral principal component removed (src/nodes/spca_node.py), one fit per "
        f"participant, fit grid {lo:g}-{hi:g} Hz.",
        "Tests: one-sample t-tests against 0, two-sided, uncorrected; k/n = participants with a "
        "positive contrast.",
        "",
    ]
    rows = []
    for cname, fits in all_fits.items():
        subs, variants, cz_idx, qc = ctx[cname]
        shares = np.array([f[(grid, "pc1")]["info"]["pc1_share"] for f in fits])
        lines += [f"== {cname} cohort, n = {len(subs)}", *qc,
                  f"  PC1 share of the across-channel spectral covariance: median "
                  f"{100 * np.median(shares):.1f} % (range {100 * shares.min():.1f}-"
                  f"{100 * shares.max():.1f} %)"]  # fmt: skip
        for band in BANDS:
            off = roi_values(fits, grid, "off", band, variants, cz_idx)
            on = roi_values(fits, grid, "pc1", band, variants, cz_idx)
            lines.append(f"  {band}")
            for roi, label in ROIS.items():
                lines.append(f"    {label:<26s} off:         {stat_line(off[roi])}")
                lines.append(f"    {'':<26s} PC1 removed: {stat_line(on[roi])}")
                for i, s in enumerate(subs):
                    rows.append({"cohort": cname, "participant": s, "fit_grid": grid, "band": band,
                                 "roi": roi, "off_db": off[roi][i], "pc1_removed_db": on[roi][i],
                                 "pc1_share": shares[i]})  # fmt: skip
        lines.append("")
    return lines, rows


def loading_table(fits: list) -> pd.DataFrame:
    """Group PC1 frequency loading on the node grid (sign: loadings sum >= 0)."""
    v = np.array([f[("8-40", "pc1")]["info"]["pc1_loading"] for f in fits])
    freqs = fits[0][("8-40", "pc1")]["freqs"]
    return pd.DataFrame({"freq_hz": freqs, "loading_mean": v.mean(0), "loading_min": v.min(0),
                         "loading_max": v.max(0)}).round(4)  # fmt: skip


def gpm_figure(fits: list, cz_idx: int, anchors, n: int) -> None:
    """Cz GPM without and with sPCA (8-40 Hz), layout and scale of the GPM supplement figure."""
    freqs = fits[0][("8-40", "off")]["freqs"]
    beta = (freqs >= 13) & (freqs <= 30)
    panels = []
    for level, title in (("off", "Cz, spectral PCA off"), ("pc1", "Cz, PC1 removed")):
        g = np.mean([gait_power_modulation(f[("8-40", level)]["ersp"])[cz_idx] for f in fits], 0)
        panels.append((title, g))
    vlim = ps.GPM_SPCA_VLIM[DATASET]
    ps.report_clipping(
        "GPM sPCA (Cz)", [g for _, g in panels], vlim, candidates=ps.GPM_VLIM_CANDIDATES
    )
    for title, g in panels:
        print(f"    {title}: {100 * ps.clip_fraction([g], vlim):.2f}% clipped at +/-{vlim:g} dB")
    ps.apply_rc()
    fig = plt.figure(figsize=ps.FIGSIZE["gpm"])
    gs = gridspec.GridSpec(1, 3, width_ratios=[1, 1, 0.04], wspace=0.2, top=0.86, bottom=0.06,
                           left=0.06, right=0.95, figure=fig)  # fmt: skip
    ps.add_header(
        fig,
        ps.figure_title(DATASET, "gait power modulation without and with spectral PCA", n),
        f"GPM = ERSP (dB re standing baseline) minus each frequency's mean over the gait cycle, "
        f"{freqs[0]:g}-{freqs[-1]:g} Hz (spectral PCA fit grid)",
        ps.scale_note(vlim, zero="0 dB (cycle mean)"),
    )
    im = None
    for col, (title, g) in enumerate(panels):
        ax_heat, ax_beta, ax_events, ax_phases = ps.gait_column(fig, gs[col])
        im = ps.draw_heatmap(ax_heat, g, freqs, vlim, anchors, beta_band=(13, 30), ylabel=col == 0)
        ax_heat.set_title(title, fontsize=ps.FS_LABEL)
        ps.draw_beta_trace(ax_beta, g[beta].mean(0), ps.GPM_TRACE_YLIM, anchors,
                           ylabel="Beta 13-30 Hz\nGPM (dB)" if col == 0 else None)  # fmt: skip
        ps.draw_event_row(ax_events, anchors)
        ps.draw_phase_bar(ax_phases, anchors)
    ps.add_ersp_colorbar(fig, im, None, vlim, label=ps.GPM_CBAR_LABEL, high="above cycle mean",
                         low="below cycle mean", cax=fig.add_subplot(gs[2]))  # fmt: skip
    ps.save(fig, DIR_FIGURES / f"{DATASET}_gpm_spca.png")


def topo_figure(fits: list, info: mne.Info, n: int) -> None:
    """Group DS - swing topographies (13-30, 20-30 Hz) without and with sPCA, one shared scale."""
    maps = {(lvl, b): np.mean([f[("8-40", lvl)]["c"][b] for f in fits], 0)
            for lvl in ("off", "pc1") for b in BANDS}  # fmt: skip
    vlim = float(max(np.abs(m).max() for m in maps.values()))
    print(f"  Topography sPCA: colour range +/-{vlim:.2f} dB (largest channel value, unclipped)")
    ps.apply_rc()
    fig = plt.figure(figsize=(10, 10))
    gs = gridspec.GridSpec(2, 3, width_ratios=[1, 1, 0.06], wspace=0.15, hspace=0.25, top=0.84,
                           bottom=0.04, left=0.06, right=0.92, figure=fig)  # fmt: skip
    ps.add_header(
        fig,
        ps.figure_title(DATASET, "double stance - swing without and with spectral PCA", n),
        "Group mean per channel, dB re standing baseline; spectral PCA fit grid 8-40 Hz",
        f"Colour scale +/-{vlim:.2f} dB (largest channel value of the four maps, unclipped), "
        f"white = 0 dB",
    )
    im = None
    for r, (lvl, row_label) in enumerate((("off", "spectral PCA off"), ("pc1", "PC1 removed"))):
        for c, b in enumerate(BANDS):
            ax = fig.add_subplot(gs[r, c])
            im, _ = mne.viz.plot_topomap(maps[(lvl, b)], info, axes=ax, show=False, cmap=ps.CMAP,
                                         vlim=(-vlim, vlim), contours=4,
                                         **topomap_kwargs(info))  # fmt: skip
            ax.set_title(f"{row_label}, {b}", fontsize=ps.FS_LABEL)
    ps.add_ersp_colorbar(fig, im, None, vlim, label="Double stance - swing (dB)",
                         high="double stance > swing", low="swing > double stance",
                         cax=fig.add_subplot(gs[:, 2]))  # fmt: skip
    ps.save(fig, DIR_FIGURES / f"{DATASET}_topo_spca.png")


def sensitivity_table(rows: list[dict]) -> pd.DataFrame:
    """Group table of the reference under sPCA off / 8-40 Hz (reference) / 8-60 Hz (primary)."""
    from scipy.stats import ttest_1samp

    df = pd.DataFrame(rows)
    df = df[df.cohort.isin(["primary", "reference"])]
    out = []
    variants = (
        ("spectral PCA off", "8-40", "off_db"),
        ("PC1 removed, fit 8-40 Hz (reference)", "8-40", "pc1_removed_db"),
        ("PC1 removed, fit 8-60 Hz", "8-60", "pc1_removed_db"),
    )
    for label, grid, col in variants:
        for band in BANDS:
            for roi in ROIS:
                v = df[(df.fit_grid == grid) & (df.band == band) & (df.roi == roi)][col].to_numpy()
                t, p = ttest_1samp(v, 0.0)
                out.append({"variant": label, "band": band, "roi": ROIS[roi], "n": len(v),
                            "mean_db": round(float(v.mean()), 6), "t": round(float(t), 6),
                            "df": len(v) - 1, "p": round(float(p), 6), "p_apa": format_p(p),
                            "k_positive": int((v > 0).sum())})  # fmt: skip
    return pd.DataFrame(out)


def main() -> None:
    """Run the reference sPCA analysis of the active dataset."""
    dirs = get_dataset_dirs(DATASET)
    anchors = load_reference_anchors(dirs["anchors"])
    ds, sw = phase_split_indices(anchors, 101)
    all_fits, ctx = {}, {}
    for cname, subs in cohorts(dirs).items():
        maps = load_phase_maps(subs, dirs)
        variants = roi_variants(maps)
        cz_idx = maps.ch_names.index(ROI_CENTER_CH)
        fits = [participant_versions(s, dirs, ds, sw) for s in subs]
        qc = check_off(subs, dirs, fits, maps, variants, cz_idx, cname)
        all_fits[cname] = fits
        ctx[cname] = (subs, variants, cz_idx, qc)
        if cname in ("reference", "primary"):
            gpm_figure(fits, cz_idx, anchors, len(subs))
            topo_figure(fits, maps.infos[0], len(subs))
            loading_table(fits).to_csv(DIR_RESULTS_DS / f"{DATASET}_spca_pc1_loading.tsv",
                                       sep="\t", index=False)  # fmt: skip
    rows = []
    outputs = {
        "8-40": DIR_RESULTS_DS / f"{DATASET}_spca_reference.txt",
        "8-60": DIR_SENS_SPCA / f"{DATASET}_spca_reference_fit8-60.txt",
    }
    for grid, path in outputs.items():
        lines, r = report(grid, all_fits, ctx)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        rows += r
        print("\n".join(lines))
    if SPCA_REFERENCE[DATASET]:
        sensitivity_table(rows).to_csv(
            DIR_SENS_SPCA / f"{DATASET}_reference_spca_sensitivity.tsv", sep="\t", index=False
        )
    pdir = participant_dir(DATASET)
    pdir.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(pdir / f"{DATASET}_spca_reference_subjects.tsv", sep="\t",
                              index=False, float_format="%.6f")  # fmt: skip


if __name__ == "__main__":
    main()
