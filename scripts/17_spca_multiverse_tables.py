"""
17_spca_multiverse_tables.py -- 54-universe tables, summary, variance shares, specification curve.

Purpose
    Combines the stored sPCA-off half (u01-u27, unchanged) with the sPCA-on half (u28-u54; the
    twin of uk is u(k + 27), same participants) computed by 16_run_spca_multiverse.py.
    - <ds>_multiverse_universes_spca.tsv: the 27 sPCA-on rows, same columns and statistics as the
      27-row table (src.multiverse_results.contrast_statistics: one-sample t-test against 0,
      two-sided, uncorrected; t-based 95 % CI), plus the column spca.
    - <ds>_multiverse_universes_54.tsv (canonical): column spca (off / pc1); the off rows are the
      lines of the stored 27-row table copied as text, so the old table is exactly reproducible.
    - <ds>_multiverse_54_summary.txt: contrast range, t range, universes with p < .05 and with a
      positive sign, for sPCA off, sPCA on and all 54 (uncorrected); variance shares.
    - <ds>_multiverse_variance_shares.tsv: balanced-ANOVA variance decomposition
      (src.variance_decomposition, the earlier D2 method) of the universe group mean and group t,
      four factors (HP, ASR, IC rule, sPCA) and all interactions; and three factors within each
      half. Control: the sPCA-off three-factor shares equal the earlier ones.
    - figures/<ds>_speccurve_54.png: the specification curve with the spectral PCA row group.
    - jacobsen_multiverse_universes_54_full.tsv, jacobsen_multiverse_54_full_summary.txt: the
      overground full cohort (n = 18), sPCA off and PC1 removed, the columns of the 54-row table
      plus df, p in APA format (src.apa), positive and p < .05. Control: the sPCA-off half equals
      the earlier n = 18 universe values (D2) where that local table exists.
    Treadmill n = 15 per universe; overground primary cohort n = 14 (as the 27-row tables).
    Stops without writing if a check fails.
Inputs
    results/<ds>/<ds>_multiverse_universes.tsv (stored 27-row table, read-only)
    archive/participant_level/<ds>/<ds>_universe_subject_contrasts.tsv (stored sPCA-off values)
    archive/participant_level/<ds>/<ds>_spca_universe_subject_contrasts.tsv (from script 16)
Outputs
    results/<ds>/<ds>_multiverse_universes_spca.tsv, <ds>_multiverse_universes_54.tsv,
    <ds>_multiverse_54_summary.txt, <ds>_multiverse_variance_shares.tsv;
    figures/<ds>_speccurve_54.png;
    results/jacobsen/jacobsen_multiverse_universes_54_full.tsv,
    results/jacobsen/jacobsen_multiverse_54_full_summary.txt
Manuscript
    Results, multiverse with the spectral PCA node; supplementary tables.
Run
    python scripts/17_spca_multiverse_tables.py   (both datasets; light, < 1 min)
"""

import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src import apa  # noqa: E402
from src import plot_style as ps  # noqa: E402
from src.config import ALPHA, MULTIVERSE_GRID, SPCA_NODE, SPCA_UNIVERSE_OFFSET  # noqa: E402
from src.multiverse_results import contrast_statistics  # noqa: E402
from src.spec_curve import (  # noqa: E402
    CI_LEVEL,
    NODE_ORDER_SPCA,
    check_ci_within_ylim,
    plot_spec_curve,
)
from src.variance_decomposition import shares  # noqa: E402

DATASETS = {"stepup": "treadmill", "jacobsen": "overground"}
FACTORS = ["highpass_hz", "asr_mode", "iclabel_rule"]
LEVELS3 = {k: list(v) for k, v in MULTIVERSE_GRID.items()}
LEVELS4 = {**LEVELS3, **{k: list(v) for k, v in SPCA_NODE.items()}}
COLS = ["universe", *FACTORS, "n", "mean_db", "t", "p", "ci95_lo_db", "ci95_hi_db"]
TOL_OFF = 5e-7  # recomputed sPCA-off group values vs the stored table (rounded to 6 decimals)
TOL_D2 = 1e-12  # three-factor shares vs the earlier D2 values (same data, same code)
D2 = ROOT / "archive/results/diag_treadmill_qc/part_d/d2"


def participant_dir(ds: str) -> Path:
    """Return the local per-participant folder of a dataset."""
    return ROOT / "archive" / "participant_level" / ds


def load_contrasts(ds: str, cohort: str | None = None) -> pd.DataFrame:
    """Return per participant x universe the off (stored) and PC1-removed contrasts (cohort)."""
    off = pd.read_csv(
        participant_dir(ds) / f"{ds}_universe_subject_contrasts.tsv",
        sep="\t",
        dtype={"subject": str},
    )
    on = pd.read_csv(
        participant_dir(ds) / f"{ds}_spca_universe_subject_contrasts.tsv",
        sep="\t",
        dtype={"participant": str},
    ).rename(columns={"participant": "subject"})
    df = off.merge(
        on[["universe", "subject", "off_db", "pc1_removed_db"]], on=["universe", "subject"]
    )
    if len(df) != len(off) or len(df) != len(on):
        raise SystemExit(f"{ds}: participants differ between the sPCA-off and sPCA-on files")
    dev = float(np.abs(df.off_db - df.beta_diff_db).max())
    if dev > 1e-4:
        raise SystemExit(f"{ds}: sPCA-off input differs from the stored values ({dev:.1e} dB)")
    df["highpass_hz"] = df.highpass_hz.astype(float)
    if cohort is None:
        cohort = "in_speccurve_cohort" if ds == "jacobsen" else "in_multiverse_cohort"
    return df[df[cohort]].reset_index(drop=True)


def universe_rows(df: pd.DataFrame, col: str, offset: int, level: str) -> pd.DataFrame:
    """Return one row per universe (statistics of column `col`), sorted by mean as the old table."""
    rows = []
    for (u, hp, asr, ic), g in df.groupby(["universe", *FACTORS]):
        s = contrast_statistics(g[col].to_numpy(), CI_LEVEL)
        rows.append(
            {
                "universe": u + offset,
                "highpass_hz": hp,
                "asr_mode": asr,
                "iclabel_rule": ic,
                "spca": level,
                "n": s["n"],
                "mean_db": s["mean"],
                "t": s["t"],
                "p": s["p"],
                "ci95_lo_db": s["ci_lo"],
                "ci95_hi_db": s["ci_hi"],
            }
        )
    return pd.DataFrame(rows).sort_values("mean_db", kind="stable").reset_index(drop=True)


def merged_text(old_lines: list[str], on_text: list[str]) -> list[str]:
    """Return the 54-row table: spca inserted after iclabel_rule; off rows copied as text."""
    head = old_lines[0].split("\t")
    i = head.index("iclabel_rule") + 1
    out = ["\t".join([*head[:i], "spca", *head[i:]])]
    for line in old_lines[1:]:
        f = line.split("\t")
        out.append("\t".join([*f[:i], "off", *f[i:]]))
    return out + on_text[1:]


def half_summary(tab: pd.DataFrame, label: str) -> str:
    """Return one summary line (APA formatting) for a set of universes."""
    n = sorted(set(tab.n))
    return (
        f"{label}: {len(tab)} universes, n = {', '.join(map(str, n))} per universe; contrast "
        f"{apa.format_number(tab.mean_db.min(), 3)} to "
        f"{apa.format_number(tab.mean_db.max(), 3)} dB; "
        f"t({n[0] - 1}) {apa.format_number(tab.t.min())} to {apa.format_number(tab.t.max())}; "
        f"p < {apa.format_alpha(ALPHA)} in {(tab.p < ALPHA).sum()}/{len(tab)}; positive in "
        f"{(tab.mean_db > 0).sum()}/{len(tab)} (uncorrected)"
    )


def d2_control(ds: str, u_off: pd.DataFrame) -> tuple[list[str], bool]:
    """Compare the three-factor sPCA-off shares with the earlier D2 shares (if available)."""
    cname = "n15" if ds == "stepup" else "n14"
    lines, ok = [], True
    for col in ("mean_db", "t"):
        path = D2 / f"{ds}_{cname}_between_{col}_shares.tsv"
        new, _ = shares(u_off, col, LEVELS3)
        if not path.exists():
            lines.append(f"  {col}: earlier D2 table not available (fresh clone); not compared")
            continue
        old = pd.read_csv(path, sep="\t").set_index("term").share
        dev = float(np.abs(new.set_index("term").share - old).max())
        ok &= dev <= TOL_D2 and set(old.index) == set(new.term)
        lines.append(f"  {col}: max |share - earlier share| = {dev:.1e} (tolerance {TOL_D2:g})")
    return lines, ok


def run(ds: str) -> None:
    """Build and check every output of one dataset; write only if all checks pass."""
    label = DATASETS[ds]
    res = ROOT / "results" / ds
    old_path = res / f"{ds}_multiverse_universes.tsv"
    old_lines = old_path.read_text(encoding="utf-8").splitlines()
    eol = "\r\n" if b"\r\n" in old_path.read_bytes() else "\n"  # keep the stored line endings
    old = pd.read_csv(old_path, sep="\t")

    df = load_contrasts(ds)
    u_off = universe_rows(df, "beta_diff_db", 0, "off")
    u_on = universe_rows(df, "pc1_removed_db", SPCA_UNIVERSE_OFFSET, "pc1")

    # Checks: recomputed off half = stored table; same n per twin; merged off rows = old table.
    cmp = u_off.set_index("universe")[["n", "mean_db", "t", "p"]]
    ref = old.set_index("universe")[["n", "mean_db", "t", "p"]]
    d_off = float((cmp.loc[ref.index, ["mean_db", "t"]] - ref[["mean_db", "t"]]).abs().max().max())
    n_on = u_on.set_index("universe").n
    n_twin = all(n_on[k + SPCA_UNIVERSE_OFFSET] == ref.n[k] for k in ref.index)
    on_cols = [*COLS[:4], "spca", *COLS[4:]]
    on_text = u_on[on_cols].round(6).to_csv(sep="\t", index=False, lineterminator=eol)
    on_lines = on_text.splitlines()
    merged = merged_text(old_lines, on_lines)
    back = [
        "\t".join(f for j, f in enumerate(x.split("\t")) if j != 4)
        for x in merged
        if x.split("\t")[4] in ("spca", "off")
    ]
    finite = bool(np.isfinite(u_on[["mean_db", "t", "p", "ci95_lo_db", "ci95_hi_db"]]).all().all())
    ctrl_lines, d2_ok = d2_control(ds, u_off)
    checks = [
        (
            f"recomputed sPCA-off group values vs stored table: max |diff| {d_off:.1e}",
            d_off <= TOL_OFF,
        ),
        (f"sPCA-on twin has the same n as its sPCA-off universe (27/27): {n_twin}", n_twin),
        (
            f"off rows of the 54-row table reproduce the stored table exactly: {back == old_lines}",
            back == old_lines,
        ),  # fmt: skip
        (f"sPCA-on values finite: {finite}", finite),
        ("three-factor sPCA-off shares reproduce the earlier variance decomposition (D2)", d2_ok),
    ]
    if not all(ok for _, ok in checks):
        raise SystemExit(f"{ds}: check failed:\n" + "\n".join(f"  {m} -> {ok}" for m, ok in checks))

    # Variance shares (group mean and group t; 4 factors; 3 factors within each half).
    u54 = pd.concat([u_off, u_on], ignore_index=True)
    vrows, vtext = [], []
    for scope, tab, lev in (
        ("all 54 universes (HP x ASR x IC x sPCA)", u54, LEVELS4),
        ("sPCA off, 27 universes (HP x ASR x IC)", u_off, LEVELS3),
        ("sPCA on, 27 universes (HP x ASR x IC)", u_on, LEVELS3),
    ):
        for col, name in (("mean_db", "group mean"), ("t", "group t")):
            sh, tot = shares(tab, col, lev)
            for r in sh.itertuples():
                vrows.append(
                    {"scope": scope, "response": name, "term": r.term, "ss": r.ss, "share": r.share}
                )
            top = sh.sort_values("share", ascending=False)
            vtext.append(
                f"  {scope}, {name}: "
                + ", ".join(f"{r.term} {apa.format_number(r.share, 3)}" for r in top.itertuples())
            )

    summary = [
        f"Multiverse with the spectral PCA node, {label} ({ds}); "
        "ROI 13-30 Hz double stance - swing",
        "Universes u01-u27: spectral PCA off (the stored table); u28-u54: PC1 removed (twin of "
        "u(k - 27), same participants). One-sample t-tests against 0, two-sided, uncorrected for "
        "the number of universes.",
        "",
        half_summary(u_off, "sPCA off (u01-u27)"),
        half_summary(u_on, "sPCA on (u28-u54)"),
        half_summary(u54, "all 54"),
        "",
        "Variance shares (balanced-ANOVA projection, share of the total sum of squares; the "
        "highest-order term is the residual):",
        *vtext,
        "",
        "Checks",
        *[f"  {m}" for m, _ in checks],
        *ctrl_lines,
        "",
    ]
    (res / f"{ds}_multiverse_universes_spca.tsv").write_bytes(on_text.encode("utf-8"))
    (res / f"{ds}_multiverse_universes_54.tsv").write_bytes(
        (eol.join(merged) + eol).encode("utf-8")
    )
    pd.DataFrame(vrows).to_csv(res / f"{ds}_multiverse_variance_shares.tsv", sep="\t", index=False)
    (res / f"{ds}_multiverse_54_summary.txt").write_text("\n".join(summary), encoding="utf-8")
    print("\n".join(summary))

    fig_tab = u54.rename(
        columns={"mean_db": "mean", "ci95_lo_db": "ci_lo", "ci95_hi_db": "ci_hi"}
    ).sort_values("mean", kind="stable")
    fig_tab = fig_tab.reset_index(drop=True)
    ylim = ps.SPEC_YLIM[ds]
    check_ci_within_ylim(fig_tab, ylim)
    plot_spec_curve(
        fig_tab,
        ds,
        "specification curve, 54 universes (spectral PCA off / PC1 removed)",
        int(fig_tab.n.iloc[0]),
        ylim,
        ROOT / "figures" / f"{ds}_speccurve_54.png",
        node_order=NODE_ORDER_SPCA,
    )


def full_cohort(ds: str = "jacobsen") -> None:
    """Write the 54-universe table and summary of the overground full cohort (n = 18)."""
    res = ROOT / "results" / ds
    eol = "\r\n" if b"\r\n" in (res / f"{ds}_multiverse_universes.tsv").read_bytes() else "\n"
    df = load_contrasts(ds, cohort="in_multiverse_cohort")
    u_off = universe_rows(df, "beta_diff_db", 0, "off")
    u_on = universe_rows(df, "pc1_removed_db", SPCA_UNIVERSE_OFFSET, "pc1")
    u54 = pd.concat([u_off, u_on], ignore_index=True)

    n_all = sorted(set(u54.n))
    finite = bool(np.isfinite(u54[["mean_db", "t", "p", "ci95_lo_db", "ci95_hi_db"]]).all().all())
    checks = [(f"n = {n_all} in all 54 universes (expected [18])", n_all == [18]),
              (f"values finite: {finite}", finite)]  # fmt: skip
    earlier = D2 / f"{ds}_n18_universes.tsv"
    if earlier.exists():
        ref = pd.read_csv(earlier, sep="\t").set_index("universe")
        dev = float(
            (u_off.set_index("universe").loc[ref.index, ["mean_db", "t"]] - ref[["mean_db", "t"]])
            .abs()
            .max()
            .max()
        )
        checks.append((f"sPCA-off half vs earlier n = 18 values (D2): max |diff| {dev:.1e}",
                       dev <= 1e-9))  # fmt: skip
    else:
        checks.append(("earlier n = 18 values (D2) not available (fresh clone); skipped", True))
    if not all(ok for _, ok in checks):
        raise SystemExit(f"{ds} n = 18: check failed:\n" + "\n".join(f"  {m}" for m, _ in checks))

    out = u54[[*COLS[:4], "spca", *COLS[4:]]].round(6)
    out["df"] = out.n - 1
    out["p_apa"] = u54.p.map(apa.format_p)
    out["positive"] = u54.mean_db > 0
    out["p_below_05"] = u54.p < ALPHA
    text = out.to_csv(sep="\t", index=False, lineterminator=eol)
    summary = [
        f"Multiverse with the spectral PCA node, {DATASETS[ds]} ({ds}), full cohort (n = 18); "
        "ROI 13-30 Hz double stance - swing",
        "Universes u01-u27: spectral PCA off; u28-u54: PC1 removed (twin of u(k - 27), same "
        "participants). One-sample t-tests against 0, two-sided, uncorrected for the number of "
        "universes. The primary cohort (n = 14) is in jacobsen_multiverse_universes_54.tsv.",
        "",
        half_summary(u_off, "sPCA off (u01-u27)"),
        half_summary(u_on, "sPCA on (u28-u54)"),
        half_summary(u54, "all 54"),
        "",
        "Checks",
        *[f"  {m}" for m, _ in checks],
        "",
    ]
    (res / f"{ds}_multiverse_universes_54_full.tsv").write_bytes(text.encode("utf-8"))
    (res / f"{ds}_multiverse_54_full_summary.txt").write_text("\n".join(summary), encoding="utf-8")
    print("\n".join(summary))


def main() -> None:
    """Run both datasets, then the overground full cohort."""
    sys.stdout.reconfigure(encoding="utf-8")
    matplotlib.use("Agg")
    for ds in DATASETS:
        run(ds)
    full_cohort("jacobsen")


if __name__ == "__main__":
    main()
