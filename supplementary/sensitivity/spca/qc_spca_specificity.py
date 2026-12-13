"""Test whether the sPCA reduction of the double stance - swing contrast is specific to PC1.

Data
    Stored reference ERSPs (datasets/<ds>/d05_ersp/sub-*_ersp_beta.npy: all channels, dB re
    standing, 101 warped points), fit grid 8-40 Hz (src.config.SPCA_FIT_FMIN/FMAX), linear Cz-ROI
    weights, reference anchors. Treadmill: reference cohort (n = 17). Overground: primary (n = 14)
    and full (n = 18) cohorts, fixed 18/50/68 % anchors.
Contrast
    ROI double stance - swing, 13-30 Hz (headline) and 20-30 Hz, dB. One-sample t-test against 0,
    two-sided, uncorrected.
Controls (each removes one frequency-space direction per participant unless stated)
    (1) PC1: the node (src.nodes.spca_node.apply_spca_node, level "pc1").
    (2) PC2 instead of PC1.
    (3) 1,000 random unit directions in the 33-dimensional frequency space (normal draws,
        normalised; seed SEED; the same direction for every participant in one draw). Null
        distribution of the group reduction; PC1's position in it.
    (4a) Another participant's PC1: participant i is projected with the PC1 of participant i + k
        (cyclic, k = 1 .. n - 1); k = 1 is the fixed derangement, the range covers every k.
    (4b) PC1 fitted on the cycle-averaged ERSP with the frequency values permuted independently
        per channel (100 seeded draws), removed in the true frequency order. One permutation
        shared by all channels only permutes the covariance and returns PC1 itself.
    (4c) The participant's own PC1 removed from only the cycle-mean part M (ERSP = M + GPM) or
        from only the GPM part. The contrast does not depend on M, so the first gives no
        reduction by construction.
Added reference (not a requested control)
    The flat direction (equal weight on every frequency) removed instead of PC1, and the |cosine|
    of each fitted direction with it. Removing it subtracts each participant's 8-40 Hz mean
    contrast from every frequency, so its reduction is the same in every band.
Reduction = contrast without sPCA - contrast after the control; share = reduction / contrast
without sPCA.
Outputs
    supplementary/sensitivity/spca/results/<ds>_spca_specificity.txt   (group level)
    supplementary/sensitivity/spca/results/<ds>_spca_random_null.tsv   (group level, 1,000 draws)
    archive/participant_level/<ds>/<ds>_spca_specificity_subjects.tsv  (per participant; local)
Run
    python supplementary/sensitivity/spca/qc_spca_specificity.py <stepup|jacobsen>   (< 1 min)
"""

import os
import sys

DATASET_ARG = sys.argv[1] if len(sys.argv) > 1 else "jacobsen"
if DATASET_ARG not in ("jacobsen", "stepup"):
    raise SystemExit(f"Unknown dataset {DATASET_ARG!r}; use jacobsen or stepup.")
os.environ["BETAGAIT_DATASET"] = DATASET_ARG

from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

from src.apa import format_number, format_test  # noqa: E402
from src.config import RANDOM_STATE, SUBJECTS, participant_dir  # noqa: E402
from src.ersp import load_reference_anchors, phase_split_indices  # noqa: E402
from src.nodes.spca_node import apply_spca_node, fit_grid_mask, fit_spca  # noqa: E402
from src.paths import get_dataset_dirs  # noqa: E402
from src.qc import load_cohort_variants  # noqa: E402
from src.reference_ersp import FREQS  # noqa: E402

SEED = RANDOM_STATE  # 42
N_RANDOM = 1000
N_PERMUTED = 100
BANDS = {"13-30 Hz": (13, 30), "20-30 Hz": (20, 30)}
OUT = Path(__file__).resolve().parent / "results"
GRID = FREQS[fit_grid_mask(FREQS)]
FLAT = np.ones(GRID.size) / np.sqrt(GRID.size)


def cohorts() -> dict[str, list[str]]:
    """Return the reference cohorts of the active dataset."""
    dirs = get_dataset_dirs(DATASET_ARG)
    if DATASET_ARG == "stepup":
        subs = [s for s in SUBJECTS if (dirs["ersp"] / f"sub-{s}_ersp_beta.npy").exists()]
        return {"reference": subs}
    v = load_cohort_variants()
    return {"primary": list(v["PRIMARY"]), "full": list(v["FULL"])}


def contrast_vector(e: np.ndarray, w: np.ndarray, ds: np.ndarray, sw: np.ndarray) -> np.ndarray:
    """Return the per-frequency ROI DS - swing (n_grid,); linear, so D P is the contrast after P."""
    roi = np.tensordot(w, e, axes=(0, 0))  # (n_grid, n_points)
    return roi[:, ds].mean(1) - roi[:, sw].mean(1)


def band_mean(dvec: np.ndarray, band) -> np.ndarray:
    """Mean of the per-frequency contrast over a band (last axis)."""
    sel = (GRID >= band[0]) & (GRID <= band[1])
    return dvec[..., sel].mean(-1)


def removed(dvec: np.ndarray, u: np.ndarray) -> np.ndarray:
    """D (I - u u^T) for a unit vector u; D is (n_grid,) or (n, n_grid)."""
    return dvec - np.multiply.outer(dvec @ u, u)


def summ(x) -> dict:
    """Group mean, t, df, p, k positive, n."""
    x = np.asarray(x, float)
    t, p = stats.ttest_1samp(x, 0.0)
    return dict(mean=float(x.mean()), t=float(t), df=len(x) - 1, p=float(p),
                k=int((x > 0).sum()), n=len(x))  # fmt: skip


def median_abs_cos(vectors) -> float:
    """Median |cosine| of unit vectors with the flat direction."""
    return float(np.median(np.abs(np.asarray(vectors) @ FLAT)))


def fmt(x: float) -> str:
    """Three-decimal number in APA style (U+2212 for negative values)."""
    return format_number(x, 3)


def participant_fit(sub: str, dirs: dict, ds: np.ndarray, sw: np.ndarray) -> dict:
    """Contrast vectors under the node and the per-participant controls."""
    e = np.load(dirs["ersp"] / f"sub-{sub}_ersp_beta.npy").astype(float)
    w = np.load(dirs["ersp"] / f"sub-{sub}_roi_weights.npy")
    off, _, _ = apply_spca_node(e, FREQS, "off")
    on, _, info = apply_spca_node(e, FREQS, "pc1")
    proj, _, evecs, m = fit_spca(off, 1)
    d = contrast_vector(off, w, ds, sw)
    d_on = contrast_vector(on, w, ds, sw)
    if np.abs(d_on - removed(d, evecs[:, 0])).max() > 1e-9:
        raise SystemExit(f"linear shortcut differs from the node path for sub-{sub}")
    mean = off.mean(axis=2, keepdims=True)
    gpm = off - mean
    mean_only = np.einsum("cfp,fg->cgp", mean, proj) + gpm
    gpm_only = mean + np.einsum("cfp,fg->cgp", gpm, proj)
    return {
        "d": d,
        "pc1": d_on,
        "pc2": removed(d, evecs[:, 1]),
        "mean_only": contrast_vector(mean_only, w, ds, sw),
        "gpm_only": contrast_vector(gpm_only, w, ds, sw),
        "v1": evecs[:, 0],
        "v2": evecs[:, 1],
        "share": info["pc1_share"],
        "m": m,
    }


def permuted_pc1(m: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """PC1 directions fitted after permuting each channel's frequency values (N_PERMUTED draws)."""
    out = []
    for _ in range(N_PERMUTED):
        mp = np.array([row[rng.permutation(row.size)] for row in m])
        ev, vec = np.linalg.eigh(np.cov(mp, rowvar=False))
        out.append(vec[:, np.argmax(ev)])
    return np.array(out)


def band_lines(fits: list[dict], perm: list[np.ndarray], rand_u: np.ndarray, band) -> tuple:
    """Report lines for one band, and the random-direction null distribution."""
    n = len(fits)
    dmat = np.array([f["d"] for f in fits])
    v1s = np.array([f["v1"] for f in fits])
    base = summ(band_mean(dmat, band))

    def reduction(x):
        return base["mean"] - float(np.mean(x))

    def other_pc1(k):
        return band_mean(np.array([removed(dmat[i], v1s[(i + k) % n]) for i in range(n)]), band)

    rows = [
        ("without sPCA", band_mean(dmat, band)),
        ("(1) PC1 removed (node)", band_mean(np.array([f["pc1"] for f in fits]), band)),
        ("(2) PC2 removed", band_mean(np.array([f["pc2"] for f in fits]), band)),
        ("(4c) PC1 removed from the cycle mean only",
         band_mean(np.array([f["mean_only"] for f in fits]), band)),
        ("(4c) PC1 removed from the GPM only",
         band_mean(np.array([f["gpm_only"] for f in fits]), band)),
        ("(4a) another participant's PC1 (k = 1)", other_pc1(1)),
    ]  # fmt: skip
    lines = []
    for label, x in rows:
        st = summ(x)
        test = format_test(st["t"], st["df"], st["p"])
        line = f"    {label:<44s} M = {fmt(st['mean'])} dB, {test}, {st['k']}/{st['n']} positive"
        if label != "without sPCA":
            r = reduction(x)
            line += f"; reduction {fmt(r)} dB ({format_number(100 * r / base['mean'], 0)} %)"
        lines.append(line)
    r_pc1 = reduction(rows[1][1])
    shift = [reduction(other_pc1(k)) for k in range(1, n)]
    lines.append(f"    (4a) all {n - 1} cyclic shifts: reduction median "
                 f"{fmt(np.median(shift))} dB, range {fmt(min(shift))} to {fmt(max(shift))} dB; "
                 f"own PC1 {fmt(r_pc1)} dB")  # fmt: skip
    red_perm = [
        reduction(band_mean(np.array([removed(dmat[i], perm[i][j]) for i in range(n)]), band))
        for j in range(N_PERMUTED)
    ]
    lines.append(f"    (4b) frequency-permuted PC1, {N_PERMUTED} draws: reduction median "
                 f"{fmt(np.median(red_perm))} dB, range {fmt(min(red_perm))} to "
                 f"{fmt(max(red_perm))} dB")  # fmt: skip
    r_flat = reduction(band_mean(removed(dmat, FLAT), band))
    cos_perm = median_abs_cos(np.concatenate(perm))
    cos_pc2 = median_abs_cos([f["v2"] for f in fits])
    lines.append(f"    (ref) flat direction removed: reduction {fmt(r_flat)} dB "
                 f"({format_number(100 * r_flat / base['mean'], 0)} %); median |cos| with flat: "
                 f"own PC1 {median_abs_cos(v1s):.2f}, PC2 {cos_pc2:.2f}, "
                 f"permuted PC1 {cos_perm:.2f}")  # fmt: skip
    null = np.array([reduction(band_mean(removed(dmat, u), band)) for u in rand_u])
    n_ge = int((null >= r_pc1).sum())
    lines.append(f"    (3) random frequency directions, {N_RANDOM} draws: reduction median "
                 f"{fmt(np.median(null))} dB, 2.5-97.5 % {fmt(np.percentile(null, 2.5))} to "
                 f"{fmt(np.percentile(null, 97.5))} dB, max {fmt(null.max())} dB; draws reducing "
                 f"at least as much as PC1: {n_ge}/{N_RANDOM}")  # fmt: skip
    return lines, null


def main() -> None:
    """Run the controls for every cohort of the dataset and write the reports."""
    dirs = get_dataset_dirs(DATASET_ARG)
    anchors = load_reference_anchors(dirs["anchors"])
    ds, sw = phase_split_indices(anchors, 101)
    rng = np.random.default_rng(SEED)
    rand_u = rng.normal(size=(N_RANDOM, GRID.size))
    rand_u /= np.linalg.norm(rand_u, axis=1, keepdims=True)
    lines = [
        f"Specificity of the spectral PCA (sPCA) reduction, {DATASET_ARG} reference pipeline",
        "Contrast: linear Cz-ROI double stance - swing (dB); fit grid 8-40 Hz; one-sample t-tests, "
        "two-sided, uncorrected.",
        f"Anchors {tuple(round(float(a), 2) for a in anchors)}; random directions: {N_RANDOM} "
        f"draws, permuted fits: {N_PERMUTED} draws, numpy default_rng seed {SEED}.",
        "Reduction = contrast without sPCA - contrast after the control; share = reduction / "
        "contrast without sPCA.",
        "",
    ]
    null_cols, subj_rows = {}, []
    for cname, subs in cohorts().items():
        fits = [participant_fit(s, dirs, ds, sw) for s in subs]
        perm = [permuted_pc1(f["m"], np.random.default_rng([SEED, i])) for i, f in enumerate(fits)]
        shares = [f["share"] for f in fits]
        lines.append(f"== {cname} cohort, n = {len(subs)}; PC1 share median "
                     f"{100 * np.median(shares):.1f} % (range {100 * min(shares):.1f}-"
                     f"{100 * max(shares):.1f} %)")  # fmt: skip
        for bname, band in BANDS.items():
            blines, null = band_lines(fits, perm, rand_u, band)
            lines += [f"  {bname}", *blines]
            null_cols[f"reduction_db_{cname}_{bname.split()[0]}"] = np.round(null, 6)
        lines.append("")
        for s, f in zip(subs, fits, strict=True):
            row = {"cohort": cname, "participant": s, "pc1_share": f["share"]}
            for bname, band in BANDS.items():
                b = bname.split()[0]
                for key in ("d", "pc1", "pc2", "mean_only", "gpm_only"):
                    row[f"{'off' if key == 'd' else key}_{b}"] = float(band_mean(f[key], band))
            subj_rows.append(row)
    OUT.mkdir(parents=True, exist_ok=True)
    text = "\n".join(lines) + "\n"
    (OUT / f"{DATASET_ARG}_spca_specificity.txt").write_text(text, encoding="utf-8")
    null_df = pd.DataFrame({"draw": np.arange(1, N_RANDOM + 1), **null_cols})
    null_df.to_csv(OUT / f"{DATASET_ARG}_spca_random_null.tsv", sep="\t", index=False)
    pdir = participant_dir(DATASET_ARG)
    pdir.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(subj_rows).to_csv(pdir / f"{DATASET_ARG}_spca_specificity_subjects.tsv",
                                   sep="\t", index=False, float_format="%.6f")  # fmt: skip
    print(text)


if __name__ == "__main__":
    main()
