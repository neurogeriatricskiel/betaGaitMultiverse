"""Group-level arrays per universe (only universes complete for all subjects with passed job controls).

Per universe -> recompute/<ds>/group/uKK.npz + uKK.json:
  ersp_mean (n_ch, 33, 101) group mean of the per-subject ERSP (float32 per subject -> float64 mean)
  gpm_mean  = ersp_mean minus its mean over the 101 bins (per channel and frequency)
  cz_ersp, cz_gpm (33, 101)
  band_dssw (n_ch, 3): group mean DS - swing per channel, bands 8-12, 13-30, 30-40 Hz (inclusive edges, 1 Hz rows;
            30 Hz lies in both 13-30 and 30-40), from the float64 per-subject DS / swing means
  band_t    (n_ch, 3): one-sample t of the same
  ROI tests (13-30 Hz DS - swing, src.roi_diagnostics.roi_test, weights renormalised): headline linear Cz ROI
  (src.spatial_filter.linear_roi_weights), no-frontal (Fp*/AF* removed, src.roi_diagnostics.FRONTAL), narrow (5 nearest
  Cz, equal weights, src.roi_diagnostics.N_NARROW), Cz alone.
DS / swing windows: src.ersp.phase_split_indices with the dataset's group anchors (DS = 0 -> LTO and LHS -> RTO,
swing = LTO -> LHS and RTO -> 100 %), the same indices the multiverse uses.
CONTROL: headline group mean and t vs the stored results/<ds>/<ds>_multiverse_universes.tsv (6 decimals)
within 1e-6, and vs the stored per-subject values in multiverse_results.pkl (full precision) within 1e-6.
Usage: python rc_group.py <stepup|jacobsen> [universe]   (no universe: every complete universe)
"""
import json
import os
import pickle
import sys
from pathlib import Path

ds_name = sys.argv[1]
os.environ["BETAGAIT_DATASET"] = ds_name
sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import RC, ROOT  # noqa: E402
sys.path.insert(0, str(ROOT))
import mne  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import ttest_1samp  # noqa: E402

from src import roi_diagnostics as rd  # noqa: E402
from rc_positions import positions_json  # noqa: E402  (display sphere = src.spatial_filter.topomap_sphere)

G = RC / ds_name / "group"
G.mkdir(parents=True, exist_ok=True)
imap = json.loads((RC / ds_name / "index_map.json").read_text(encoding="utf-8"))
inv = {v: k for k, v in imap.items()}
pkl = pickle.load(open(ROOT / f"results/multiverse/{ds_name}/comet/results/multiverse_results.pkl", "rb"))
T = pd.read_csv(ROOT / f"results/{ds_name}/{ds_name}_multiverse_universes.tsv", sep="\t").set_index("universe")
BANDS = [(8, 12), (13, 30), (30, 40)]
summary = []
pos_written = (G / "positions.json").exists()
ONLY = [int(sys.argv[2])] if len(sys.argv) > 2 else list(range(1, 28))
for u in range(1, 28):
    if u not in ONLY:
        jf = G / f"u{u:02d}.json"
        if jf.exists():
            js = json.loads(jf.read_text(encoding="utf-8"))
            summary.append(dict(universe=u, complete=True, control_ok=js["control"]["ok"],
                                **{f"{k}_{m}": v[m] for k, v in js["tests"].items() for m in ("mean_db", "t", "p")}))
        else:
            summary.append(dict(universe=u, complete=False))
        continue
    files = [RC / ds_name / f"i{i:02d}" / f"u{u:02d}.npz" for i in sorted(inv)]
    jsons = [f.with_suffix(".json") for f in files]
    if not all(f.exists() for f in files) or not all(json.loads(j.read_text())["control_ok"] for j in jsons):
        summary.append(dict(universe=u, complete=False))
        continue
    Z = [np.load(f) for f in files]
    names = [str(c) for c in Z[0]["ch_names"]]
    assert all([str(c) for c in z["ch_names"]] == names for z in Z), "channel order differs across subjects"
    freqs = Z[0]["freqs"]
    E = np.stack([z["ersp"].astype(np.float64) for z in Z])                       # (n, ch, f, 101)
    C = np.stack([z["ds_mean"] - z["sw_mean"] for z in Z])                         # (n, ch, f) float64
    W = np.stack([z["weights"] for z in Z])
    ersp_mean = E.mean(0)
    gpm_mean = ersp_mean - ersp_mean.mean(-1, keepdims=True)
    cz = names.index("Cz")
    band = np.stack([C[:, :, (freqs >= lo) & (freqs <= hi)].mean(-1) for lo, hi in BANDS], -1)   # (n, ch, 3)
    band_mean = band.mean(0)
    band_t = ttest_1samp(band, 0.0, axis=0).statistic
    beta = band[..., 1]                                                            # (n, ch) 13-30 Hz
    narrow = np.zeros_like(W)
    for k, z in enumerate(Z):
        d = np.linalg.norm(z["pos"] - z["pos"][cz], axis=1)
        narrow[k, np.argsort(d)[: rd.N_NARROW]] = 1
    frontal = rd.channel_mask(names, rd.FRONTAL)
    onecz = np.zeros_like(W)
    onecz[:, cz] = 1
    tests = {}
    for k, w in (("headline", W), ("nofrontal", W * ~frontal), ("narrow", narrow), ("cz", onecz)):
        r = rd.roi_test(w, beta)
        tests[k] = dict(mean_db=float(r["mean"]), t=float(r["t"]), p=float(r["p"]), n=len(Z), values=None)
        tests[k].pop("values")
    # controls
    st = T.loc[u]
    P = pkl[f"universe_{u}"]
    stored_vals = dict(zip(P["subjects_ok"], P["t_stats"]))
    sv = np.array([stored_vals[inv[i]] for i in sorted(inv)])
    tt = ttest_1samp(sv, 0.0)
    ctrl = dict(d_mean_vs_tsv=abs(tests["headline"]["mean_db"] - float(st.mean_db)),
                d_t_vs_tsv=abs(tests["headline"]["t"] - float(st.t)),
                d_mean_vs_pkl=abs(tests["headline"]["mean_db"] - float(sv.mean())),
                d_t_vs_pkl=abs(tests["headline"]["t"] - float(tt.statistic)),
                n_vs_tsv=int(st.n) == len(Z))
    ctrl["ok"] = bool(ctrl["d_mean_vs_tsv"] <= 1e-6 and ctrl["d_t_vs_tsv"] <= 1e-6 and ctrl["d_mean_vs_pkl"] <= 1e-6
                      and ctrl["d_t_vs_pkl"] <= 1e-6 and ctrl["n_vs_tsv"])
    np.savez(G / f"u{u:02d}.npz", ersp_mean=ersp_mean, gpm_mean=gpm_mean, cz_ersp=ersp_mean[cz], cz_gpm=gpm_mean[cz],
             band_dssw=band_mean, band_t=band_t, freqs=freqs, anchors=Z[0]["anchors"], ch_names=np.array(names))
    dec = {P["__decisions"][f"Decision {i}"]: P["__decisions"][f"Value {i}"] for i in (1, 2, 3)}
    js = dict(universe=u, decisions=dec, n=len(Z), tests=tests, control=ctrl, anchors=[float(a) for a in Z[0]["anchors"]],
              bands=[f"{lo}-{hi}" for lo, hi in BANDS], n_cycles_mean=float(np.mean([int(z["n_cycles"]) for z in Z])))
    (G / f"u{u:02d}.json").write_text(json.dumps(js, indent=1), encoding="utf-8")
    summary.append(dict(universe=u, complete=True, control_ok=ctrl["ok"], **{f"{k}_{m}": v[m] for k, v in tests.items()
                                                                                for m in ("mean_db", "t", "p")}))
    if not pos_written:
        # 2-D positions as in our topography figures (rc_positions.positions_json: topomap_sphere)
        (G / "positions.json").write_text(json.dumps(positions_json(names, Z[0]["pos"])), encoding="utf-8")
        pos_written = True
    print(f"u{u:02d}: n {len(Z)}, headline {tests['headline']['mean_db']:+.6f} t {tests['headline']['t']:.6f} "
          f"(stored {float(st.mean_db):+.6f} / {float(st.t):.6f}), control {'ok' if ctrl['ok'] else 'FAILED'} {ctrl}")
S = pd.DataFrame(summary)
S.to_csv(G / "group_summary.tsv", sep="\t", index=False)
nc = int(S.complete.sum())
nok = int(S["control_ok"].fillna(False).astype(bool).sum()) if "control_ok" in S else 0
mine = S[S.universe.isin(ONLY) & S.complete]
bad_here = int((~mine["control_ok"].astype(bool)).sum()) if len(mine) else 0
print(f"{ds_name}: complete universes {nc}/27; group controls passed {nok}/{nc}")
sys.exit(0 if bad_here == 0 else 3)
