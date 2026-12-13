"""
16_run_spca_multiverse.py -- the spectral-PCA-on half of the multiverse (u28-u54).

Purpose
    For every universe k (u01-u27, spectral PCA off) and every participant of that universe
    (subjects_ok in the COMET results), take the participant's all-channel multiverse ERSP
    (continuous TFR, 8-40 Hz, group anchors; src.multiverse_pipeline.continuous_universe_ersp, the
    code path of the multiverse itself), apply the spectral PCA node (src/nodes/spca_node.py,
    PC1 removed) and compute the ROI 13-30 Hz double stance - swing contrast. The sPCA-on twin of
    uk is u(k + 27); it uses exactly the participants of uk. Statistics as in the 27-row table:
    one-sample t-test against 0, two-sided, uncorrected, t-based 95 % CI.
    Also a QC diagnostic (not a node): the frequency-flat direction removed instead of PC1.
Subcommands
    job <ds> <subject> <universe>    one fresh TFR from the branch cache (float64), checked against
                                     the stored per-participant value (1e-6 dB), saved to WORK
    drive [--reuse-dir DIR]          runs the pending jobs one per fresh process, resumable:
                                     pilot (2 universes x 2 participants per dataset), the
                                     participants without an ERSP array, control (i) (3 seeded
                                     random universes per dataset, all participants). Memory rule:
                                     start at >= 3.0 GB free, kill below 2.5 GB, then wait and retry
                                     the same job (no participant is dropped). Writes
                                     WORK/progress.tsv and WORK/STATUS.txt.
    pilot-check [--reuse-dir DIR]    pilot equality checks (run by drive after the pilot)
    summarise <ds> [--reuse-dir DIR] node on every universe x participant; group tables and controls
    --reuse-dir: optional local store of earlier float32 ERSP arrays (<ds>/iNN/uKK.npz +
    index_map.json; explorer recompute). Without it every array is computed by `job`.
Inputs
    results/multiverse/<ds>/branches/ (preprocessed recordings),
    comet/results/multiverse_results.pkl,
    datasets/<ds>/d01_gaitevents/sub-*_cycles.tsv, frozen anchors; datasets/stepup/d05_ersp
    (treadmill reference, pilot check)
Outputs
    archive/sPCA/arrays/<ds>/sub-<id>/uKK.npz, .json   fresh float64 ERSP per job (local)
    archive/sPCA/part3/<ds>_*                          group tables and control reports (local)
    supplementary/sensitivity/spca/results/<ds>_spca_flat_qc.tsv, <ds>_spca_pc1_share_universes.tsv
    archive/participant_level/<ds>/<ds>_spca_universe_subject_contrasts.tsv  (per participant)
Run
    python scripts/16_run_spca_multiverse.py drive --reuse-dir <dir>   (detached; heavy, ~2.5 h)
    python scripts/16_run_spca_multiverse.py summarise <stepup|jacobsen> --reuse-dir <dir>   (light)
"""

import json
import os
import pickle
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
WORK = Path(os.environ.get("SPCA_WORK", ROOT / "archive" / "sPCA"))
START_GB, FLOOR_GB = 3.0, 2.5
SEED = 42
DATASETS = ("stepup", "jacobsen")
TOL_FRESH, TOL_STORED32 = 1e-6, 1e-4


# --------------------------------------------------------------------------------------------
# shared helpers (no src import at module level: the dataset is chosen per process)
# --------------------------------------------------------------------------------------------
def load_pkl(ds: str) -> dict:
    """COMET results of one dataset (per-universe decisions, participants, contrasts)."""
    path = ROOT / f"results/multiverse/{ds}/comet/results/multiverse_results.pkl"
    with open(path, "rb") as f:
        return pickle.load(f)


def decisions(u: dict) -> dict:
    """Universe decisions as {node: value}."""
    d = u["__decisions"]
    return {d[f"Decision {i}"]: d[f"Value {i}"] for i in (1, 2, 3)}


def stored_contrast(u: dict, subject: str) -> float:
    """Return the stored per-participant ROI 13-30 Hz DS - swing (dB; COMET key 't_stats')."""
    return float(dict(zip(u["subjects_ok"], u["t_stats"], strict=True))[subject])


def fresh_path(ds: str, subject: str, universe: int) -> Path:
    """Path of a fresh float64 array."""
    return WORK / "arrays" / ds / f"sub-{subject}" / f"u{universe:02d}.npz"


def reused_path(reuse: Path | None, ds: str, subject: str, universe: int) -> Path | None:
    """Path of an earlier float32 array for this job, if the store has one."""
    if reuse is None:
        return None
    imap_path = reuse / ds / "index_map.json"
    if not imap_path.exists():
        return None
    imap = json.loads(imap_path.read_text(encoding="utf-8"))
    if subject not in imap:
        return None
    p = reuse / ds / f"i{imap[subject]:02d}" / f"u{universe:02d}.npz"
    return p if p.exists() else None


def job_done(ds: str, subject: str, universe: int) -> bool:
    """Return True if the fresh job finished and passed its control."""
    j = fresh_path(ds, subject, universe).with_suffix(".json")
    return j.exists() and json.loads(j.read_text(encoding="utf-8")).get("control_ok", False)


def reuse_arg(argv: list[str]) -> Path | None:
    """Value of --reuse-dir, if given."""
    if "--reuse-dir" in argv:
        return Path(argv[argv.index("--reuse-dir") + 1]).resolve()
    return None


# --------------------------------------------------------------------------------------------
# job: one fresh TFR (same code path as the multiverse and the explorer recompute)
# --------------------------------------------------------------------------------------------
def run_job(ds: str, subject: str, universe: int) -> int:
    """Compute, check and save one participant x universe ERSP (float64)."""
    os.environ["BETAGAIT_DATASET"] = ds
    import mne
    import pandas as pd

    from src import multiverse_pipeline as mp
    from src.config import MULTIVERSE_LOWPASS_HZ, ROI_CENTER_CH, TFR_N_POINTS
    from src.ersp import beta_roi_scalar, load_group_anchors, phase_split_indices
    from src.paths import get_dataset_dirs
    from src.spatial_filter import linear_roi_weights

    t0 = time.time()
    u = load_pkl(ds)[f"universe_{universe}"]
    dec = decisions(u)
    parts_d = {
        "asr_mode": dec["asr_mode"],
        "highpass_hz": float(dec["highpass_hz"]),
        "lowpass_hz": float(MULTIVERSE_LOWPASS_HZ),
    }
    parts = "_".join(f"{k}-{parts_d[k]}" for k in sorted(parts_d))
    rule = dec["iclabel_rule"]
    path = (
        mp.DIR_MULTIVERSE_BRANCHES / subject / parts / f"sub-{subject}_desc-icaClean_{rule}_raw.fif"
    )
    if not path.exists():
        print(f"missing branch cache: {path}")
        return 4
    dirs = get_dataset_dirs(ds)
    cycles = pd.read_csv(Path(dirs["gait_events"]) / f"sub-{subject}_cycles.tsv", sep="\t")
    anchors = load_group_anchors(dirs["anchors"])
    raw = mne.io.read_raw_fif(path, preload=False, verbose=False)
    ersp, n_cycles = mp.continuous_universe_ersp(raw, subject, cycles, anchors)
    ds_idx, sw_idx = phase_split_indices(anchors, TFR_N_POINTS)
    w = linear_roi_weights(raw.info, center_ch=ROI_CENTER_CH)
    val = beta_roi_scalar(ersp[..., ds_idx].mean(-1), w, mp.FREQS) - beta_roi_scalar(
        ersp[..., sw_idx].mean(-1), w, mp.FREQS
    )
    stored = stored_contrast(u, subject)
    ok = bool(abs(val - stored) <= TOL_FRESH and np.isfinite(ersp).all())
    out = fresh_path(ds, subject, universe)
    out.parent.mkdir(parents=True, exist_ok=True)
    np.savez(
        out,
        ersp=ersp,
        weights=w,
        freqs=mp.FREQS,
        ds_idx=ds_idx,
        sw_idx=sw_idx,
        ch_names=np.array(raw.ch_names),
        n_cycles=n_cycles,
        anchors=np.array(anchors, float),
    )
    info = dict(
        dataset=ds,
        subject=subject,
        universe=universe,
        decisions=dec,
        n_cycles=int(n_cycles),
        control_value_db=float(val),
        control_stored_db=stored,
        control_diff_db=float(val - stored),
        control_ok=ok,
        seconds=time.time() - t0,
    )
    out.with_suffix(".json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    print(json.dumps(info))
    return 0 if ok else 3


# --------------------------------------------------------------------------------------------
# drive: pilot, missing arrays, control (i); one fresh process per job; memory rule; resumable
# --------------------------------------------------------------------------------------------
def plan(reuse: Path | None) -> list[tuple[str, str, str, int]]:
    """Ordered job list (phase, dataset, subject, universe)."""
    jobs: list[tuple[str, str, str, int]] = []
    rng = np.random.default_rng(SEED)
    control_u = {
        ds: sorted(int(x) + 1 for x in rng.choice(27, 3, replace=False)) for ds in DATASETS
    }
    pilot_u = {"stepup": (11, 1), "jacobsen": (1, 11)}  # treadmill u11 = treadmill reference
    for ds in DATASETS:
        pkl = load_pkl(ds)
        subs = [
            s
            for s in pkl["universe_1"]["subjects_ok"]
            if reuse is None or reused_path(reuse, ds, s, 1) is not None
        ]
        for k in pilot_u[ds]:
            jobs += [("pilot", ds, s, k) for s in subs[:2]]
    for ds in DATASETS:
        pkl = load_pkl(ds)
        for k in range(1, 28):
            for s in pkl[f"universe_{k}"]["subjects_ok"]:
                if reused_path(reuse, ds, s, k) is None:
                    jobs.append(("missing", ds, s, k))
    for ds in DATASETS:
        pkl = load_pkl(ds)
        for k in control_u[ds]:
            jobs += [("control_i", ds, s, k) for s in pkl[f"universe_{k}"]["subjects_ok"]]
    seen, out = set(), []
    for j in jobs:
        if j[1:] not in seen:
            seen.add(j[1:])
            out.append(j)
    return out


def drive(reuse: Path | None) -> None:
    """Run every pending job, one fresh process each, under the memory rule."""
    import psutil

    WORK.mkdir(parents=True, exist_ok=True)
    status, progress = WORK / "STATUS.txt", WORK / "progress.tsv"

    def st(msg):
        with open(status, "a", encoding="utf-8") as f:
            f.write(f"{datetime.now():%Y-%m-%d %H:%M:%S}  {msg}\n")

    def free():
        return psutil.virtual_memory().available / 1e9

    jobs = plan(reuse)
    if not progress.exists():
        progress.write_text(
            f"# driver pid {os.getpid()}, started {datetime.now():%Y-%m-%d %H:%M:%S}\n"
            "time\tphase\tdataset\tsubject\tuniverse\tstatus\tattempt\tseconds\t"
            "peak_gb\tlowest_free_gb\n",
            encoding="utf-8",
        )
    else:
        with open(progress, "a", encoding="utf-8") as f:
            f.write(f"# driver pid {os.getpid()}, resumed {datetime.now():%Y-%m-%d %H:%M:%S}\n")
    pending = [j for j in jobs if not job_done(*j[1:])]
    st(
        f"driver pid {os.getpid()} start; {len(jobs)} jobs planned, {len(pending)} pending "
        f"(memory: start >= {START_GB} GB, floor {FLOOR_GB} GB)"
    )
    peak_seen = 0.5
    pilot_checked = not any(j[0] == "pilot" for j in pending)
    for n_done, (phase, ds, sub, k) in enumerate(pending, 1):
        if phase != "pilot" and not pilot_checked:
            rc = subprocess.run(
                [
                    sys.executable,
                    __file__,
                    "pilot-check",
                    *(["--reuse-dir", str(reuse)] if reuse else []),
                ],
                cwd=ROOT,
            ).returncode
            if rc != 0:
                st("PILOT CHECK FAILED; stopped (see part3/pilot_check.txt)")
                return
            st("pilot check passed")
            pilot_checked = True
        attempt = 0
        while True:
            attempt += 1
            need = max(START_GB, FLOOR_GB + peak_seen + 0.1)
            waited = False
            while free() < need:
                if not waited:
                    st(
                        f"{phase} {ds} {sub} u{k:02d}: waiting for {need:.1f} GB free "
                        f"(now {free():.2f})"
                    )
                    waited = True
                time.sleep(20)
            t0 = time.time()
            env = {**os.environ, "BETAGAIT_DATASET": ds, "PYTHONDONTWRITEBYTECODE": "1"}
            (WORK / "logs").mkdir(exist_ok=True)
            logf = open(WORK / "logs" / f"{ds}_{sub}_u{k:02d}.log", "w", encoding="utf-8")  # noqa: SIM115
            p = subprocess.Popen(
                [sys.executable, __file__, "job", ds, sub, str(k)],
                cwd=ROOT,
                env=env,
                stdout=logf,
                stderr=subprocess.STDOUT,
            )
            proc = psutil.Process(p.pid)
            peak, low, killed = 0.0, free(), False
            while p.poll() is None:
                try:
                    rss = sum(q.memory_info().rss for q in [proc, *proc.children(recursive=True)])
                    peak = max(peak, rss / 1e9)
                except psutil.Error:
                    pass
                low = min(low, free())
                if low < FLOOR_GB:
                    for q in [*proc.children(recursive=True), proc]:
                        try:
                            q.kill()
                        except psutil.Error:
                            pass
                    killed = True
                    break
                time.sleep(0.5)
            p.wait()
            logf.close()
            peak_seen = max(peak_seen, peak)
            result = (
                "killed_memory"
                if killed
                else ("done" if p.returncode == 0 else f"exit_{p.returncode}")
            )
            with open(progress, "a", encoding="utf-8") as f:
                f.write(
                    f"{datetime.now():%Y-%m-%d %H:%M:%S}\t{phase}\t{ds}\t{sub}\t{k}\t{result}\t"
                    f"{attempt}\t{time.time() - t0:.0f}\t{peak:.2f}\t{low:.2f}\n"
                )
            if killed:
                st(
                    f"{phase} {ds} {sub} u{k:02d}: killed (free {low:.2f} GB < {FLOOR_GB}); "
                    f"waiting and retrying the same job"
                )
                continue
            if p.returncode != 0:
                st(
                    f"FAILED {phase} {ds} {sub} u{k:02d}: exit {p.returncode}; stopped "
                    "(no participant "
                    f"is dropped; see logs/{ds}_{sub}_u{k:02d}.log)"
                )
                return
            break
        if n_done % 10 == 0 or n_done == len(pending):
            st(f"progress {n_done}/{len(pending)} jobs")
    if not pilot_checked:
        subprocess.run(
            [
                sys.executable,
                __file__,
                "pilot-check",
                *(["--reuse-dir", str(reuse)] if reuse else []),
            ],
            cwd=ROOT,
        )
    st("DRIVER_DONE: all jobs finished")


# --------------------------------------------------------------------------------------------
# pilot-check and summarise (light)
# --------------------------------------------------------------------------------------------
def load_ersp(ds: str, sub: str, k: int, reuse: Path | None):
    """(npz, source) for one job: the fresh float64 array if present, else the reused float32."""
    f = fresh_path(ds, sub, k)
    if f.exists():
        return np.load(f), "fresh64"
    r = reused_path(reuse, ds, sub, k)
    if r is None:
        raise SystemExit(f"no ERSP array for {ds} {sub} u{k:02d}")
    return np.load(r), "stored32"


def roi_contrast(ersp, z) -> float:
    """ROI 13-30 Hz DS - swing (as src.ersp.beta_roi_scalar)."""
    from src.ersp import beta_roi_scalar

    a = beta_roi_scalar(ersp[..., z["ds_idx"]].mean(-1), z["weights"], z["freqs"])
    return a - beta_roi_scalar(ersp[..., z["sw_idx"]].mean(-1), z["weights"], z["freqs"])


def pilot_check(reuse: Path | None) -> int:
    """Pilot: treadmill u11 = treadmill reference (sPCA off and on); fresh vs stored float32."""
    os.environ["BETAGAIT_DATASET"] = "stepup"
    from src.nodes.spca_node import apply_spca_node
    from src.paths import get_dataset_dirs
    from src.reference_ersp import FREQS

    lines, ok = ["Pilot check (fresh float64 jobs)"], True
    for _phase, ds, sub, k in [j for j in plan(reuse) if j[0] == "pilot"]:
        z = np.load(fresh_path(ds, sub, k))
        e = z["ersp"]
        on, _, _ = apply_spca_node(e, z["freqs"], "pc1")
        r = reused_path(reuse, ds, sub, k)
        if r is not None:
            z32 = np.load(r)
            e32 = z32["ersp"].astype(float)
            on32, _, _ = apply_spca_node(e32, z32["freqs"], "pc1")
            d_e = float(np.abs(e - e32).max())
            d_c = abs(roi_contrast(on, z) - roi_contrast(on32, z32))
            good = d_e <= TOL_STORED32 and d_c <= TOL_FRESH
            ok &= good
            lines.append(
                f"  {ds} {sub} u{k:02d}: fresh vs stored float32: ERSP max|diff| {d_e:.1e} dB, "
                f"sPCA-on ROI contrast |diff| {d_c:.1e} dB -> {'ok' if good else 'FAIL'}"
            )
        if ds == "stepup" and k == 11:
            dirs = get_dataset_dirs("stepup")
            ref = np.load(dirs["ersp"] / f"sub-{sub}_ersp_beta.npy").astype(float)
            ref_on, _, _ = apply_spca_node(ref, FREQS, "pc1")
            ref_off = ref[:, (FREQS >= 8) & (FREQS <= 40)]
            d_off = float(np.abs(e - ref_off).max())
            d_on = float(np.abs(on - ref_on).max())
            d_c = abs(roi_contrast(on, z) - roi_contrast(ref_on, z))
            # Both paths start from separately written single-precision FIF recordings, so the
            # maps agree to float32 rounding (tolerance 1e-4 dB); the ROI contrast to 1e-6 dB.
            good = d_off <= TOL_STORED32 and d_on <= TOL_STORED32 and d_c <= TOL_FRESH
            ok &= good
            lines.append(
                f"  stepup {sub} u11 vs treadmill reference: ERSP off max|diff| {d_off:.1e} dB, "
                f"sPCA on {d_on:.1e} dB (tol {TOL_STORED32:g}; float32 FIF inputs), "
                f"ROI contrast on {d_c:.1e} dB (tol {TOL_FRESH:g}) -> "
                f"{'ok' if good else 'FAIL'}"
            )
    lines.append("PASSED" if ok else "FAILED")
    (WORK / "part3").mkdir(parents=True, exist_ok=True)
    (WORK / "part3" / "pilot_check.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0 if ok else 5


def group_row(values: np.ndarray) -> dict:
    """n, mean, t, p, t-based 95 % CI (as the 27-row universe table)."""
    from scipy import stats

    n = len(values)
    m, se = float(values.mean()), float(values.std(ddof=1) / np.sqrt(n))
    t, p = stats.ttest_1samp(values, 0.0)
    h = stats.t.ppf(0.975, n - 1) * se
    return dict(
        n=n, df=n - 1, mean_db=m, t=float(t), p=float(p), ci95_lo_db=m - h, ci95_hi_db=m + h
    )


def summarise(ds: str, reuse: Path | None) -> int:
    """Node on every universe x participant; group tables; Part 3 controls."""
    os.environ["BETAGAIT_DATASET"] = ds
    import pandas as pd

    from src.apa import format_number
    from src.config import SPCA_UNIVERSE_OFFSET, participant_dir
    from src.nodes.spca_node import apply_spca_node, remove_directions
    from src.qc import load_cohort_variants

    pkl = load_pkl(ds)
    primary = list(load_cohort_variants()["PRIMARY"]) if ds == "jacobsen" else None
    stored_tab = pd.read_csv(ROOT / f"results/{ds}/{ds}_multiverse_universes.tsv", sep="\t")
    rows, bad, max_off = [], [], {"fresh64": 0.0, "stored32": 0.0}
    for k in range(1, 28):
        u = pkl[f"universe_{k}"]
        dec = decisions(u)
        for sub in u["subjects_ok"]:
            z, src = load_ersp(ds, sub, k, reuse)
            e = z["ersp"].astype(float)
            if not np.isfinite(e).all():
                bad.append(f"{sub} u{k:02d} input")
            off, freqs, _ = apply_spca_node(e, z["freqs"], "off")
            on, _, info = apply_spca_node(e, z["freqs"], "pc1")
            flat = remove_directions(off, np.ones(len(freqs)))
            c_off, c_on, c_flat = roi_contrast(off, z), roi_contrast(on, z), roi_contrast(flat, z)
            for name, v in (("on", c_on), ("flat", c_flat), ("share", info["pc1_share"])):
                if not np.isfinite(v):
                    bad.append(f"{sub} u{k:02d} {name}")
            max_off[src] = max(max_off[src], abs(c_off - stored_contrast(u, sub)))
            rows.append(
                dict(
                    universe=k,
                    universe_spca=k + SPCA_UNIVERSE_OFFSET,
                    **dec,
                    participant=sub,
                    source=src,
                    off_db=c_off,
                    pc1_removed_db=c_on,
                    flat_removed_db=c_flat,
                    pc1_share=info["pc1_share"],
                )
            )
    df = pd.DataFrame(rows)
    pdir = participant_dir(ds)
    pdir.mkdir(parents=True, exist_ok=True)
    df.to_csv(
        pdir / f"{ds}_spca_universe_subject_contrasts.tsv",
        sep="\t",
        index=False,
    )
    cohorts = {"table": primary} if ds == "jacobsen" else {"table": None}
    if ds == "jacobsen":
        cohorts["full"] = None
    out_tabs, flat_rows, share_rows = {}, [], []
    for cname, members in cohorts.items():
        tab = []
        for k in range(1, 28):
            sel = df[df.universe == k]
            if members is not None:
                sel = sel[sel.participant.isin(members)]
            dec = {c: sel.iloc[0][c] for c in ("highpass_hz", "asr_mode", "iclabel_rule")}
            g_off, g_on = group_row(sel.off_db.to_numpy()), group_row(sel.pc1_removed_db.to_numpy())
            g_flat = group_row(sel.flat_removed_db.to_numpy())
            tab.append(
                dict(
                    universe=k + SPCA_UNIVERSE_OFFSET,
                    **dec,
                    spca="PC1 removed",
                    **{c: g_on[c] for c in ("n", "mean_db", "t", "p", "ci95_lo_db", "ci95_hi_db")},
                    off_n=g_off["n"],
                    off_mean_db=g_off["mean_db"],
                    off_t=g_off["t"],
                    off_p=g_off["p"],
                )
            )
            if cname == "table":
                flat_rows.append(
                    dict(
                        universe=k,
                        **dec,
                        n=g_off["n"],
                        off_mean_db=g_off["mean_db"],
                        pc1_removed_mean_db=g_on["mean_db"],
                        pc1_removed_t=g_on["t"],
                        flat_removed_mean_db=g_flat["mean_db"],
                        flat_removed_t=g_flat["t"],
                        flat_share_removed=1 - g_flat["mean_db"] / g_off["mean_db"],
                        pc1_share_removed=1 - g_on["mean_db"] / g_off["mean_db"],
                    )
                )
                s = sel.pc1_share.to_numpy()
                share_rows.append(
                    dict(
                        universe=k,
                        **dec,
                        n=len(s),
                        pc1_share_median=np.median(s),
                        pc1_share_min=s.min(),
                        pc1_share_max=s.max(),
                    )
                )
        out_tabs[cname] = pd.DataFrame(tab)
    # controls ------------------------------------------------------------------------------
    rep = [f"Part 3 controls, {ds}", ""]
    t27 = out_tabs["table"].copy()
    st = stored_tab.set_index("universe").sort_index()
    t27["k"] = t27.universe - SPCA_UNIVERSE_OFFSET
    t27 = t27.set_index("k").sort_index()
    d_mean = float(np.abs(t27.off_mean_db - st.mean_db).max())
    d_t = float(np.abs(t27.off_t - st.t).max())
    n_equal = bool((t27.n == st.n).all() and (t27.off_n == st.n).all())
    rep += [
        f"(ii) participants per universe, sPCA on = sPCA off = stored table: {n_equal} "
        f"(n = {sorted(set(t27.n))}; df = {sorted(set(t27.n - 1))})",
        "     recomputed sPCA-off group values vs stored 27-row table: max|diff| "
        f"mean {d_mean:.1e} dB, "
        f"t {d_t:.1e} (stored table rounded to 6 decimals)",
        f"     per-participant sPCA-off vs stored COMET value: max|diff| fresh float64 "
        f"{max_off['fresh64']:.1e} dB (tol {TOL_FRESH:g}), "
        f"stored float32 {max_off['stored32']:.1e} dB "
        f"(tol {TOL_STORED32:g})",
        "(iii) NaN/inf scan (inputs, sPCA-on and flat contrasts, PC1 shares): "
        f"{len(bad)} non-finite",
        f"     sources: {df.source.value_counts().to_dict()}",
    ]
    ok = n_equal and d_mean < 5e-6 and d_t < 5e-6 and not bad
    ok &= max_off["fresh64"] <= TOL_FRESH and max_off["stored32"] <= TOL_STORED32
    # control (i): fresh vs stored float32 for the control universes
    ctrl = [j for j in plan(reuse) if j[0] == "control_i" and j[1] == ds]
    worst_e, worst_c, n_cmp = 0.0, 0.0, 0
    for _, _, sub, k in ctrl:
        r = reused_path(reuse, ds, sub, k)
        if r is None or not fresh_path(ds, sub, k).exists():
            continue
        z, z32 = np.load(fresh_path(ds, sub, k)), np.load(r)
        worst_e = max(worst_e, float(np.abs(z["ersp"] - z32["ersp"].astype(float)).max()))
        worst_c = max(
            worst_c, abs(roi_contrast(z["ersp"], z) - roi_contrast(z32["ersp"].astype(float), z32))
        )
        n_cmp += 1
    ctrl_u = sorted({k for _, _, _, k in ctrl})
    rep.append(
        f"(i) control universes {ctrl_u}: {n_cmp} fresh float64 arrays vs stored float32: ERSP "
        f"max|diff| {worst_e:.1e} dB (tol {TOL_STORED32:g}), ROI contrast {worst_c:.1e} dB; every "
        f"fresh job also equals the stored COMET value within {TOL_FRESH:g} dB"
    )
    ok &= worst_e <= TOL_STORED32
    rep.append("ALL CONTROLS PASSED" if ok else "CONTROL FAILED")
    for cname, tab in out_tabs.items():
        tag = "" if cname == "table" else f"_{cname}"
        tab.round(6).to_csv(WORK / "part3" / f"{ds}_universes_spca{tag}.tsv", sep="\t", index=False)
        on = tab
        rep.append(
            f"[{cname}] sPCA on (u28-u54): mean {format_number(on.mean_db.min(), 3)} to "
            f"{format_number(on.mean_db.max(), 3)} dB, t {format_number(on.t.min(), 2)} to "
            f"{format_number(on.t.max(), 2)}; p < .05 in {(on.p < 0.05).sum()}/27, positive in "
            f"{(on.mean_db > 0).sum()}/27 (uncorrected)"
        )
    sens = ROOT / "supplementary/sensitivity/spca/results"
    pd.DataFrame(flat_rows).round(6).to_csv(sens / f"{ds}_spca_flat_qc.tsv", sep="\t", index=False)
    pd.DataFrame(share_rows).round(4).to_csv(
        sens / f"{ds}_spca_pc1_share_universes.tsv", sep="\t", index=False
    )
    (WORK / "part3" / f"{ds}_controls.txt").write_text("\n".join(rep) + "\n", encoding="utf-8")
    print("\n".join(rep))
    return 0 if ok else 6


def main() -> None:
    """Dispatch the subcommand."""
    # The reports contain U+2212 (minus); a Windows console defaults to cp1252.
    sys.stdout.reconfigure(encoding="utf-8")
    cmd = sys.argv[1]
    if cmd == "job":
        sys.exit(run_job(sys.argv[2], sys.argv[3], int(sys.argv[4])))
    if cmd == "drive":
        drive(reuse_arg(sys.argv))
    elif cmd == "plan":
        from collections import Counter

        jobs = plan(reuse_arg(sys.argv))
        print(
            Counter((j[0], j[1]) for j in jobs),
            len(jobs),
            "jobs;",
            sum(job_done(*j[1:]) for j in jobs),
            "done",
        )
        print([j for j in jobs if j[0] == "pilot"])
    elif cmd == "pilot-check":
        sys.exit(pilot_check(reuse_arg(sys.argv)))
    elif cmd == "summarise":
        (WORK / "part3").mkdir(parents=True, exist_ok=True)
        sys.exit(summarise(sys.argv[2], reuse_arg(sys.argv)))
    else:
        raise SystemExit(f"unknown subcommand {cmd!r}")


if __name__ == "__main__":
    main()
