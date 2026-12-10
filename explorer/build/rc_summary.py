"""STEP 4: ROI sensitivity tables, group-level export JSON, controls.json and REPORT.md (recompute/ only).

Inputs: recompute/<ds>/group/uKK.{json,npz} (rc_group.py), recompute/<ds>/iNN/uKK.json (rc_job.py), units_runtime.tsv,
status_log.txt, STEP1_timing.txt; for a consistency comparison (not a pass/fail control) part_d/d6/<ds>_universes_roi_variants.tsv.
Export: group level only (no per-subject values, no index map, no IDs, no paths), values rounded to 4 decimals.
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import os

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import DATA, RC  # noqa: E402

D6 = Path(os.environ["RC_D6"]) if os.environ.get("RC_D6") else RC.parents[1] / "part_d" / "d6"  # part_d archived 2026-12-09
DEC = 4
DSL = {"stepup": "Treadmill", "jacobsen": "Overground"}
VAR = ("headline", "nofrontal", "narrow", "cz")
VLAB = {"headline": "headline linear Cz ROI", "nofrontal": "no-frontal (Fp*/AF* removed)", "narrow": "narrow (5 nearest Cz)",
        "cz": "Cz alone"}
ctrl = {"jobs": {}, "groups": {}}
L_res = []
for ds in ("stepup", "jacobsen"):
    imap = json.loads((RC / ds / "index_map.json").read_text(encoding="utf-8"))
    n_sub = len(imap)
    # job-level controls
    J = [json.loads(f.read_text(encoding="utf-8")) for f in sorted((RC / ds).glob("i*/u*.json"))]
    diffs = np.array([abs(j["control_diff_db"]) for j in J]) if J else np.array([np.nan])
    ctrl["jobs"][ds] = dict(expected=n_sub * 27, with_output=len(J), passed=sum(j["control_ok"] for j in J),
                            failed=sum(not j["control_ok"] for j in J), max_abs_diff_db=float(np.nanmax(diffs)),
                            seconds_median=float(np.median([j["seconds_total"] for j in J])) if J else None,
                            n_cycles_range=[min(j["n_cycles"] for j in J), max(j["n_cycles"] for j in J)] if J else None)
    # group level
    rows, ex_u = [], []
    G = RC / ds / "group"
    pos = json.loads((G / "positions.json").read_text(encoding="utf-8")) if (G / "positions.json").exists() else None
    max_round, freqs, anchors = 0.0, None, None
    gctl = dict(complete=0, passed=0, failed=0, max_d_mean=0.0, max_d_t=0.0)
    for u in range(1, 28):
        jf = G / f"u{u:02d}.json"
        if not jf.exists():
            continue
        g = json.loads(jf.read_text(encoding="utf-8"))
        z = np.load(G / f"u{u:02d}.npz")
        freqs, anchors = z["freqs"], z["anchors"]
        gctl["complete"] += 1
        gctl["passed" if g["control"]["ok"] else "failed"] += 1
        gctl["max_d_mean"] = max(gctl["max_d_mean"], g["control"]["d_mean_vs_tsv"], g["control"]["d_mean_vs_pkl"])
        gctl["max_d_t"] = max(gctl["max_d_t"], g["control"]["d_t_vs_tsv"], g["control"]["d_t_vs_pkl"])
        d = g["decisions"]
        r = dict(universe=u, highpass_hz=float(d["highpass_hz"]), asr_mode=d["asr_mode"], iclabel_rule=d["iclabel_rule"], n=g["n"])
        for v in VAR:
            for m in ("mean_db", "t", "p"):
                r[f"{v}_{m}"] = g["tests"][v][m]
        r["control_ok"] = g["control"]["ok"]
        rows.append(r)
        arrs = {k: np.asarray(z[k], float) for k in ("cz_ersp", "cz_gpm", "band_dssw", "band_t")}
        rd = {k: np.round(a, DEC) for k, a in arrs.items()}
        max_round = max(max_round, *(float(np.abs(rd[k] - arrs[k]).max()) for k in arrs))
        ex_u.append(dict(u=u, hp=float(d["highpass_hz"]), asr=d["asr_mode"], ic=d["iclabel_rule"], n=g["n"],
                         tests={v: {m: round(g["tests"][v][m], 6 if m != "p" else 8) for m in ("mean_db", "t", "p")}
                                for v in VAR},
                         cz_ersp=rd["cz_ersp"].tolist(), cz_gpm=rd["cz_gpm"].tolist(),
                         band_dssw=rd["band_dssw"].T.tolist(), band_t=rd["band_t"].T.tolist()))
    ctrl["groups"][ds] = gctl
    T = pd.DataFrame(rows)
    if len(T):
        T.to_csv(DATA / f"ROI_sensitivity_{ds}.tsv", sep="\t", index=False, float_format="%.6g")
    # consistency with part D6 (stored-file values; 4 significant figures except the treadmill Cz column)
    cons = ""
    f6 = D6 / f"{ds}_universes_roi_variants.tsv"
    if f6.exists() and len(T):
        S6 = pd.read_csv(f6, sep="\t").set_index("universe")
        dd = {}
        for v, c in (("nofrontal", "nofrontal_db"), ("narrow", "narrow_db"), ("cz", "cz_db")):
            x = S6.loc[T.universe, c].to_numpy(float)
            ok = ~np.isnan(x)
            if ok.any():
                rel = np.abs(T[f"{v}_mean_db"].to_numpy()[ok] - x[ok]) / np.maximum(np.abs(x[ok]), 1e-12)
                dd[v] = (float(np.abs(T[f"{v}_mean_db"].to_numpy()[ok] - x[ok]).max()), float(rel.max()), int(ok.sum()))
        cons = "; ".join(f"{v}: max |diff| {a:.2g} dB (rel {b:.1g}, {n} universes)" for v, (a, b, n) in dd.items())
    if ex_u and pos is not None:
        ex = dict(dataset=DSL[ds], level="group only (no per-participant values)", rounding=f"{DEC} decimals",
                  max_abs_rounding_error=max_round, freqs_hz=[float(f) for f in freqs], anchors_pct=[round(float(a), 2) for a in anchors],
                  n_bins=101, bands_hz=["8-12", "13-30", "30-40"], ch_names=pos["ch_names"],
                  xy=pos["xy"], head_radius=pos["radius"],
                  definitions=dict(ds_window="double stance = 0 % -> left toe-off and left heel strike -> right toe-off "
                                             "(group anchors), swing = left toe-off -> left heel strike and right toe-off -> 100 %",
                                   band_dssw="per channel: group mean of (DS mean - swing mean) averaged over the band's 1 Hz rows, dB",
                                   band_t="one-sample t of the same across participants",
                                   cz_ersp="Cz group-mean ERSP, dB re standing, 33 frequencies x 101 gait-cycle bins",
                                   cz_gpm="Cz group-mean ERSP minus its cycle mean per frequency (gait-phase modulation), dB"),
                  universes=ex_u)
        s = json.dumps(ex, separators=(",", ":"))
        (DATA / f"export_{ds}.json").write_text(s, encoding="utf-8")
        ctrl.setdefault("export", {})[ds] = dict(bytes=len(s.encode()), max_abs_rounding_error=max_round)
    L_res.append((ds, T, cons))

jobs_ok = all(c["failed"] == 0 and c["passed"] == c["expected"] for c in ctrl["jobs"].values())
groups_ok = all(c["failed"] == 0 and c["complete"] == 27 for c in ctrl["groups"].values())
ctrl["all_passed"] = bool(jobs_ok and groups_ok)
(DATA / "controls.json").write_text(json.dumps(ctrl, indent=1), encoding="utf-8")

# runtimes / memory / kills / disk
R = pd.read_csv(RC / "units_runtime.tsv", sep="\t", header=None,
                names=["time", "tag", "state", "runtime_s", "peak_rss_gb", "lowest_free_gb"])
R["ds"] = R.tag.str.split().str[0]
Rj = R[R.tag.str.match(r"^(stepup|jacobsen) i\d\d u\d\d$")]
log = (RC / "status_log.txt").read_text(encoding="utf-8")
kills = [l for l in log.splitlines() if "KILLED" in l]
disk = sum(f.stat().st_size for f in RC.rglob("*") if f.is_file()) / 1e9
step1 = (RC / "STEP1_timing.txt").read_text(encoding="utf-8") if (RC / "STEP1_timing.txt").exists() else "(missing)"
m_tot = re.search(r"total ([\d.]+) h", step1)
if m_tot and float(m_tot.group(1)) <= 12:
    step1 = re.sub(r"order: .*", "order: projected total <= 12 h, so (a) treadmill and then (b) overground both ran universe by "
                   "universe (group arrays written as each universe completed)", step1)

L = ["# Overnight recompute — report", "",
     "Treadmill = stepup (multiverse cohort n = 15), overground = jacobsen (primary cohort n = 14, `in_speccurve_cohort`).",
     "Each job re-ran the multiverse's own continuous TFR (`src.multiverse_pipeline.continuous_universe_ersp`, 8-40 Hz, 33 rows,",
     "101 bins, group anchors) on the cached preprocessed recording of one participant x universe, all channels; nothing outside",
     "`results/diag_treadmill_qc/explorer/recompute/` was written. Files use index numbers (`i<NN>`), not IDs; the index map is",
     "local (`<ds>/index_map.json`) and is not exported.", "",
     "## Runtimes and memory (rule: start >= 3.0 GB free, kill < 2.5 GB, whole process tree)", "",
     "STEP 1 timed test:", "```", step1.strip(), "```", "",
     "| dataset | jobs run | runtime median / mean / max (s) | total (h) | peak RSS max (GB) | lowest free (GB) |", "|---|---|---|---|---|---|"]
for ds in ("stepup", "jacobsen"):
    r = Rj[Rj.ds == ds]
    if len(r):
        L.append(f"| {DSL[ds]} | {len(r)} | {r.runtime_s.median():.0f} / {r.runtime_s.mean():.0f} / {r.runtime_s.max():.0f} | "
                 f"{r.runtime_s.sum() / 3600:.2f} | {r.peak_rss_gb.max():.2f} | {r.lowest_free_gb.min():.2f} |")
L += ["", f"Kills at the floor: {len(kills)}" + ("" if not kills else " — " + "; ".join(k[21:] for k in kills)),
      f"Disk used by recompute/: {disk:.2f} GB.", "",
      "## Controls", "",
      "Job control: ROI 13-30 Hz DS − swing from the recomputed ERSP vs the stored per-participant value in",
      "`multiverse_results.pkl`, tolerance 1e-6 dB. Group control: headline group mean and t vs the stored",
      "`<ds>_multiverse_universes.tsv` (6 decimals) and vs the stored per-participant values (full precision), tolerance 1e-6.", "",
      "| dataset | jobs expected | jobs with output | job controls passed / failed | max abs job diff (dB) | universes complete | group controls passed / failed | max group diff mean / t |",
      "|---|---|---|---|---|---|---|---|"]
for ds in ("stepup", "jacobsen"):
    j, g = ctrl["jobs"][ds], ctrl["groups"][ds]
    L.append(f"| {DSL[ds]} | {j['expected']} | {j['with_output']} | {j['passed']} / {j['failed']} | {j['max_abs_diff_db']:.1e} | "
             f"{g['complete']} / 27 | {g['passed']} / {g['failed']} | {g['max_d_mean']:.1e} / {g['max_d_t']:.1e} |")
L += ["", f"**All controls passed and every universe complete: {'yes' if ctrl['all_passed'] else 'NO'}.**", "",
      "## Definitions", "",
      "- DS window: double stance = 0 % -> left toe-off and left heel strike -> right toe-off; swing = left toe-off -> left heel",
      "  strike and right toe-off -> 100 % (`src.ersp.phase_split_indices`, group anchors; treadmill 10 / 50 / 59.81 %,",
      "  overground 15.98 / 50.28 / 65.98 %). Per channel: mean over the DS bins minus mean over the swing bins.",
      "- Bands: 8-12, 13-30, 30-40 Hz, inclusive 1 Hz rows of the 8-40 Hz grid (30 Hz belongs to both 13-30 and 30-40).",
      "- ROI variants (13-30 Hz, weights renormalised, `src.roi_diagnostics.roi_test`): headline = linear Cz ROI",
      "  (`linear_roi_weights`); no-frontal = Fp*/AF* removed; narrow = 5 channels nearest Cz, equal weights; Cz alone.",
      "- GPM = group-mean ERSP minus its mean over the 101 bins, per channel and frequency.", "",
      "## ROI sensitivity (`ROI_sensitivity_<ds>.tsv`)", ""]
for ds, T, cons in L_res:
    L.append(f"### {DSL[ds]}")
    if not len(T):
        L += ["No complete universe.", ""]
        continue
    L += ["", "| variant | mean range (dB) | t range | universes p < 0.05 | universe 11 mean (t) |", "|---|---|---|---|---|"]
    for v in VAR:
        r11 = T[T.universe == 11]
        u11 = f"{r11[f'{v}_mean_db'].iloc[0]:+.3f} ({r11[f'{v}_t'].iloc[0]:.2f})" if len(r11) else "-"
        L.append(f"| {VLAB[v]} | {T[f'{v}_mean_db'].min():+.3f} to {T[f'{v}_mean_db'].max():+.3f} | "
                 f"{T[f'{v}_t'].min():.2f} to {T[f'{v}_t'].max():.2f} | {(T[f'{v}_p'] < 0.05).sum()} / {len(T)} | {u11} |")
    L += ["", f"Consistency with part D6 (stored-file values, not a control): {cons or 'n/a'}.", ""]
L += ["## Export (`export_<ds>.json`)", "",
      "Group level only: per universe the decisions, n, the four ROI tests, the Cz ERSP and GPM (33 x 101), and per-channel",
      "band DS − swing means and t (3 bands); channel names and 2-D positions; frequencies and anchors.",
      f"Values rounded to {DEC} decimals."]
for ds, e in ctrl.get("export", {}).items():
    L.append(f"- {DSL[ds]}: {e['bytes'] / 1e6:.2f} MB, max abs rounding error {e['max_abs_rounding_error']:.1e}.")
L += ["", "## Incomplete / not done", ""]
inc = []
for ds in ("stepup", "jacobsen"):
    j, g = ctrl["jobs"][ds], ctrl["groups"][ds]
    if j["with_output"] < j["expected"]:
        inc.append(f"- {DSL[ds]}: {j['expected'] - j['with_output']} jobs without output.")
    if g["complete"] < 27:
        inc.append(f"- {DSL[ds]}: {27 - g['complete']} universes without group arrays.")
if not ctrl["all_passed"]:
    inc.append("- STEP 5 (explorer v2) skipped: not every control passed or not every universe complete.")
L += inc or ["- nothing"]
L += ["", "## STEP 5", "", "(filled in by rc_check.py if STEP 5 ran)", ""]
(RC / "REPORT.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print(json.dumps(ctrl, indent=1))
sys.exit(0)
