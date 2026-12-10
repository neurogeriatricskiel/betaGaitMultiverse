"""One recompute job = one subject x one universe (fresh process). Read-only on everything outside recompute/.

Reproduces the multiverse's own continuous-TFR step (src.multiverse_pipeline.continuous_universe_ersp:
src.continuous_tfr.continuous_ersp with mp.FREQS = 8-40 Hz, mp.N_CYCLES_WAV, n_points = 101, group anchors from
src.ersp.load_group_anchors) on the cached preprocessed recording of that universe, all channels.
The branch-cache path is built here as in src.multiverse_pipeline.branch_dir_for (not called: it runs mkdir).

Saves recompute/<ds>/i<NN>/u<KK>.npz (neutral names; the index map is local only):
  ersp      float32 (n_ch, 33, 101), dB re standing
  ds_mean   float64 (n_ch, 33) = ERSP mean over the double-stance bins, sw_mean likewise for swing
  ch_names, pos (n_ch, 3), weights (linear Cz ROI), n_cycles
and u<KK>.json with timing, control and status.
CONTROL: ROI beta (13-30 Hz) DS - swing from this ERSP (src.ersp.beta_roi_scalar, as run_subject_multiverse) must
equal the stored per-subject value in comet/results/multiverse_results.pkl to 1e-6 dB; exit code 3 if not.
Usage: python rc_job.py <stepup|jacobsen> <subject> <universe>
"""
import json
import os
import pickle
import sys
import time
from pathlib import Path

ds_name, subject, universe = sys.argv[1], sys.argv[2], int(sys.argv[3])
os.environ["BETAGAIT_DATASET"] = ds_name
sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import RC, ROOT  # noqa: E402
sys.path.insert(0, str(ROOT))
t0 = time.time()

import mne  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from src import multiverse_pipeline as mp  # noqa: E402
from src.config import MULTIVERSE_LOWPASS_HZ, ROI_CENTER_CH, TFR_N_POINTS  # noqa: E402
from src.ersp import beta_roi_scalar, load_group_anchors, phase_split_indices  # noqa: E402
from src.paths import get_dataset_dirs  # noqa: E402
from src.spatial_filter import linear_roi_weights  # noqa: E402

imap = json.loads((RC / ds_name / "index_map.json").read_text(encoding="utf-8"))
idx = imap[subject]
out_dir = RC / ds_name / f"i{idx:02d}"
out_dir.mkdir(parents=True, exist_ok=True)

pkl = pickle.load(open(ROOT / f"results/multiverse/{ds_name}/comet/results/multiverse_results.pkl", "rb"))
U = pkl[f"universe_{universe}"]
dec = {U["__decisions"][f"Decision {i}"]: U["__decisions"][f"Value {i}"] for i in (1, 2, 3)}
stored = dict(zip(U["subjects_ok"], U["t_stats"]))[subject]      # per-subject DS - swing (dB), despite the key name
decisions = {"asr_mode": dec["asr_mode"], "highpass_hz": float(dec["highpass_hz"]), "lowpass_hz": float(MULTIVERSE_LOWPASS_HZ)}
parts = "_".join(f"{k}-{decisions[k]}" for k in sorted(decisions))
path = mp.DIR_MULTIVERSE_BRANCHES / subject / parts / f"sub-{subject}_desc-icaClean_{dec['iclabel_rule']}_raw.fif"
if not path.exists():
    raise SystemExit(f"missing branch cache for index {idx} universe {universe}")

dirs = get_dataset_dirs(ds_name)
cycles = pd.read_csv(Path(dirs["gait_events"]) / f"sub-{subject}_cycles.tsv", sep="\t")
anchors = load_group_anchors(dirs["anchors"])
raw = mne.io.read_raw_fif(path, preload=False, verbose=False)      # as cached_universe_roi_ersp
t_load = time.time()
ersp, n_cycles = mp.continuous_universe_ersp(raw, subject, cycles, anchors)
t_tfr = time.time()
ds_idx, sw_idx = phase_split_indices(anchors, TFR_N_POINTS)
ds_mean, sw_mean = ersp[..., ds_idx].mean(axis=-1), ersp[..., sw_idx].mean(axis=-1)
w = linear_roi_weights(raw.info, center_ch=ROI_CENTER_CH)
val = beta_roi_scalar(ds_mean, w, mp.FREQS) - beta_roi_scalar(sw_mean, w, mp.FREQS)
diff = float(val - stored)
ok = abs(diff) <= 1e-6
np.savez(out_dir / f"u{universe:02d}.npz", ersp=ersp.astype(np.float32), ds_mean=ds_mean, sw_mean=sw_mean,
         ch_names=np.array(raw.ch_names), pos=np.array([c["loc"][:3] for c in raw.info["chs"]]), weights=w,
         n_cycles=n_cycles, freqs=mp.FREQS, anchors=np.array(anchors, float), ds_idx=ds_idx, sw_idx=sw_idx)
info = dict(index=idx, universe=universe, decisions=dec, n_cycles=int(n_cycles), control_value_db=float(val),
            control_stored_db=float(stored), control_diff_db=diff, control_ok=ok, seconds_total=time.time() - t0,
            seconds_tfr=t_tfr - t_load, anchors=[float(a) for a in anchors], n_ch=len(raw.ch_names))
(out_dir / f"u{universe:02d}.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
print(json.dumps(info))
sys.exit(0 if ok else 3)
