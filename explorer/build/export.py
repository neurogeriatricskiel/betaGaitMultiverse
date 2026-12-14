"""Explorer STEP 2 (stored files only; no recompute, no branch-cache reads): one group-level bundle per dataset.

Inputs (read-only):
  results/<ds>/<ds>_multiverse_universes.tsv      group n, mean, t, p, 95 % CI per universe (stored)
  results/<ds>/<ds>_zoom_arrays.npz         ROI-weighted group ERSP, 3 universes, 8-40 Hz
  results/stepup/stepup_betaphase_stats.txt        treadmill reference group line (n = 17)
  supplementary/sensitivity/spca/results/jacobsen_betaphase_stats_spca_off.txt    overground reference without
      spectral PCA, group line (n = 18); the copy in results/jacobsen/ has spectral PCA since 2026-12-12 and is shown
      in the reference card by spca.py
  supplementary/sensitivity/spca/results/jacobsen_duplicate_recordings_spca_off.txt  the same, primary (n = 14)
Only group-level numbers are written (no subject IDs, no per-subject values, no paths, no timestamps).
Output: explorer/data/bundles/<ds>.json
"""
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import DATA, ROOT  # noqa: E402

OUT = DATA / "bundles"
OUT.mkdir(exist_ok=True)
DEC = 4          # decimals kept for map values (dB) -> max rounding error 5e-5 dB


def universes(ds):
    U = pd.read_csv(ROOT / f"results/{ds}/{ds}_multiverse_universes.tsv", sep="\t").sort_values("universe")
    assert len(U) == 27 and U.universe.tolist() == list(range(1, 28))
    return [dict(u=int(r.universe), hp=float(r.highpass_hz), asr=str(r.asr_mode), ic=str(r.iclabel_rule), n=int(r.n),
                 df=int(r.n) - 1, mean_db=float(r.mean_db), t=float(r.t), p=float(r.p),
                 ci=[float(r.ci95_lo_db), float(r.ci95_hi_db)]) for r in U.itertuples()]


def zoom(ds):
    z = np.load(ROOT / f"results/{ds}/{ds}_zoom_arrays.npz")
    maps = []
    for k, lab in (("LOWEST", "lowest"), ("MEDIAN", "median"), ("HIGHEST", "highest")):
        e = np.asarray(z[f"{k}_ersp"], float)
        maps.append(dict(label=lab, u=int(z[f"{k}_universe"]), n=int(z[f"{k}_n"]),
                         ersp=np.round(e, DEC).tolist(),
                         max_abs_rounding_db=float(np.abs(np.round(e, DEC) - e).max())))
    return dict(freqs=[float(f) for f in z["freqs"]], anchors=[round(float(a), 2) for a in z["anchors"]],
                n_bins=int(np.asarray(z["LOWEST_ersp"]).shape[1]), tfr_mode=str(z["tfr_mode"]), maps=maps)


def group_line(path, pat):
    m = re.search(pat, (ROOT / path).read_text(encoding="utf-8"), flags=re.S)
    return m


B = {}
# treadmill
st = group_line("results/stepup/stepup_betaphase_stats.txt",
                r"n=(\d+) subjects:\s+t\((\d+)\) = ([\d.]+)\s+p = ([\d.eE-]+)\s+mean diff = ([+-][\d.]+) dB")
B["stepup"] = dict(
    label="Treadmill", universes=universes("stepup"), zoom=zoom("stepup"),
    reference=dict(in_grid=True, u=11, note="reference pipeline = universe 11 (high-pass 1 Hz, ASR off, balanced); "
                   "reference n = 17, multiverse n = 15",
                   full=dict(n=int(st.group(1)), df=int(st.group(2)), t=float(st.group(3)), p=float(st.group(4)),
                             mean_db=float(st.group(5)))),
    cohort="multiverse n = 15 of the 17 reference participants (2 not computed in the multiverse: AutoReject "
           "failure in some branches; ICA with 1 of 38 brain components)")
jf = group_line("supplementary/sensitivity/spca/results/jacobsen_betaphase_stats_spca_off.txt",
                r"n=(\d+) subjects:\s+t\((\d+)\) = ([\d.]+)\s+p = ([\d.eE-]+)\s+mean diff = ([+-][\d.]+) dB")
jp = group_line("supplementary/sensitivity/spca/results/jacobsen_duplicate_recordings_spca_off.txt",
                r"\(b\) PRIMARY \(headline\)\s+(\d+)\s+(\d+)\s+([\d.]+)\s+([\d.eE-]+)\s+([+-][\d.]+) dB")
B["jacobsen"] = dict(
    label="Overground", universes=universes("jacobsen"), zoom=zoom("jacobsen"),
    reference=dict(in_grid=False, u=None,
                   note="reference pipeline is not one of the 27 universes (high-pass 0.2 Hz, ASR SD 20, ICLabel rule "
                        "P(eye) > 0.9 or P(muscle) > 0.9 = liberal, fixed 18/50/68 % anchors; spectral PCA off)",
                   primary=dict(n=int(jp.group(1)), df=int(jp.group(2)), t=float(jp.group(3)), p=float(jp.group(4)),
                                mean_db=float(jp.group(5))),
                   full=dict(n=int(jf.group(1)), df=int(jf.group(2)), t=float(jf.group(3)), p=float(jf.group(4)),
                             mean_db=float(jf.group(5)))),
    cohort="primary cohort n = 14 (duplicate and inconsistent recordings removed); 18 computed")
for ds, b in B.items():
    s = json.dumps(b, separators=(",", ":"))
    (OUT / f"{ds}.json").write_text(s, encoding="utf-8")
    U = pd.DataFrame(b["universes"])
    print(f"{ds}: {len(U)} universes, n {U.n.min()}-{U.n.max()}, mean {U.mean_db.min():+.3f} to {U.mean_db.max():+.3f} dB, "
          f"t {U.t.min():.2f}-{U.t.max():.2f}; zoom universes {[m['u'] for m in b['zoom']['maps']]}, max rounding "
          f"{max(m['max_abs_rounding_db'] for m in b['zoom']['maps']):.1e} dB; reference {b['reference']}; "
          f"bundle {len(s) / 1e3:.1f} kB")
