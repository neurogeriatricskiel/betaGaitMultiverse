"""Group-level explorer data for the spectral-PCA-on universes u28-u54 (local per-participant arrays in, group level out).

For every universe k (1-27) and every participant of the explorer recompute (treadmill n = 15, overground primary
n = 14): the participant's all-channel multiverse ERSP (8-40 Hz, 101 bins; the fresh float64 array of
scripts/16_run_spca_multiverse.py where one exists, else the stored float32 recompute array, the same rule as the
54-universe tables), the spectral PCA node applied (src/nodes/spca_node.py, PC1 removed), then the group arrays of
rc_group.py computed in the same way: Cz group ERSP and GPM, per-channel band DS - swing (8-12, 13-30, 30-40 Hz) and
its one-sample t, ROI tests (headline linear Cz ROI, no-frontal, narrow, Cz alone).
Controls: (a) the same code with the node at level "off" reproduces the stored export_<ds>.json (every exported
value within its 4-decimal rounding plus float32 storage, 5e-5 + 2e-6) and the stored 27-row table (headline mean, t within 1e-6);
(b) the sPCA-on headline mean and t equal results/<ds>/<ds>_multiverse_universes_spca.tsv within 1e-6, same n.
Writes (group level only, values rounded as export_<ds>.json): data/export_spca_<ds>.json,
data/ROI_sensitivity_spca_<ds>.tsv, data/controls_spca.json. Stops without writing if a control fails.
Usage: EXPLORER_WORK=<folder with recompute/> python explorer/build/rc_spca.py
"""
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import ttest_1samp

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import DATA, RC, ROOT  # noqa: E402

sys.path.insert(0, str(ROOT))
from src import roi_diagnostics as rd  # noqa: E402
from src.nodes.spca_node import apply_spca_node  # noqa: E402

SPCA_WORK = Path(os.environ.get("SPCA_WORK", ROOT / "archive" / "sPCA"))
BANDS = [(8, 12), (13, 30), (30, 40)]
VAR = ("headline", "nofrontal", "narrow", "cz")
DEC = 4
OFFSET = 27


def load(ds, sub, idx, k):
    """Return (npz, source): fresh float64 array if present, else the stored float32 recompute array."""
    f = SPCA_WORK / "arrays" / ds / f"sub-{sub}" / f"u{k:02d}.npz"
    stored = np.load(RC / ds / f"i{idx:02d}" / f"u{k:02d}.npz")
    if f.exists():  # the fresh arrays hold no channel positions; take them from the same participant's stored array
        z = np.load(f)
        assert [str(c) for c in z["ch_names"]] == [str(c) for c in stored["ch_names"]]
        return {**{key: z[key] for key in z.files}, "pos": stored["pos"]}, "fresh64"
    return stored, "stored32"


def group(Z, level):
    """Group arrays and ROI tests of one universe at one node level (rc_group.py formulas)."""
    names = [str(c) for c in Z[0]["ch_names"]]
    freqs = Z[0]["freqs"]
    E, C = [], []
    for z in Z:
        out, grid, _ = apply_spca_node(z["ersp"].astype(np.float64), z["freqs"], level)
        assert np.array_equal(grid, freqs)
        E.append(out)
        C.append(out[..., z["ds_idx"]].mean(-1) - out[..., z["sw_idx"]].mean(-1))
    E, C = np.stack(E), np.stack(C)
    W = np.stack([z["weights"] for z in Z])
    ersp_mean = E.mean(0)
    gpm_mean = ersp_mean - ersp_mean.mean(-1, keepdims=True)
    cz = names.index("Cz")
    band = np.stack([C[:, :, (freqs >= lo) & (freqs <= hi)].mean(-1) for lo, hi in BANDS], -1)
    narrow = np.zeros_like(W)
    for i, z in enumerate(Z):
        d = np.linalg.norm(z["pos"] - z["pos"][cz], axis=1)
        narrow[i, np.argsort(d)[: rd.N_NARROW]] = 1
    frontal = rd.channel_mask(names, rd.FRONTAL)
    onecz = np.zeros_like(W)
    onecz[:, cz] = 1
    tests = {}
    for key, w in (("headline", W), ("nofrontal", W * ~frontal), ("narrow", narrow), ("cz", onecz)):
        r = rd.roi_test(w, band[..., 1])
        tests[key] = dict(mean_db=float(r["mean"]), t=float(r["t"]), p=float(r["p"]))
    return dict(n=len(Z), tests=tests, cz_ersp=ersp_mean[cz], cz_gpm=gpm_mean[cz], band_dssw=band.mean(0),
                band_t=ttest_1samp(band, 0.0, axis=0).statistic)


def export_entry(u, g):
    """One universe in the export_<ds>.json format (rounding as rc_summary.py)."""
    rdd = {k: np.round(np.asarray(g[k], float), DEC) for k in ("cz_ersp", "cz_gpm", "band_dssw", "band_t")}
    return dict(u=u["u"], hp=u["hp"], asr=u["asr"], ic=u["ic"], n=g["n"],
                tests={v: {m: round(g["tests"][v][m], 6 if m != "p" else 8) for m in ("mean_db", "t", "p")} for v in VAR},
                cz_ersp=rdd["cz_ersp"].tolist(), cz_gpm=rdd["cz_gpm"].tolist(),
                band_dssw=rdd["band_dssw"].T.tolist(), band_t=rdd["band_t"].T.tolist())


def max_diff(a, b):
    """Largest absolute difference between two nested lists of numbers."""
    return float(np.abs(np.asarray(a, float) - np.asarray(b, float)).max())


ctrl, outs = {}, {}
for ds in ("stepup", "jacobsen"):
    imap = json.loads((RC / ds / "index_map.json").read_text(encoding="utf-8"))
    ex = json.loads((DATA / f"export_{ds}.json").read_text(encoding="utf-8"))
    T27 = pd.read_csv(ROOT / f"results/{ds}/{ds}_multiverse_universes.tsv", sep="\t").set_index("universe")
    Ton = pd.read_csv(ROOT / f"results/{ds}/{ds}_multiverse_universes_spca.tsv", sep="\t").set_index("universe")
    c = dict(off_max_export_diff=0.0, off_max_table_diff=0.0, on_max_table_diff=0.0, n_equal=True, sources={})
    universes, rows = [], []
    for u in ex["universes"]:
        k = u["u"]
        Z = []
        for sub, idx in sorted(imap.items(), key=lambda x: x[1]):
            z, src = load(ds, sub, idx, k)
            c["sources"][src] = c["sources"].get(src, 0) + 1
            Z.append(z)
        off = group(Z, "off")
        for key in ("cz_ersp", "cz_gpm", "band_dssw", "band_t"):
            raw = np.asarray(off[key], float)
            raw = raw.T if key.startswith("band") else raw
            c["off_max_export_diff"] = max(c["off_max_export_diff"], max_diff(raw, u[key]))
        h = off["tests"]["headline"]
        c["off_max_table_diff"] = max(c["off_max_table_diff"], abs(h["mean_db"] - T27.mean_db[k]), abs(h["t"] - T27.t[k]))
        on = group(Z, "pc1")
        h = on["tests"]["headline"]
        row = Ton.loc[k + OFFSET]
        c["on_max_table_diff"] = max(c["on_max_table_diff"], abs(h["mean_db"] - row.mean_db), abs(h["t"] - row.t))
        c["n_equal"] &= on["n"] == int(row.n) == u["n"]
        e_on = export_entry(dict(u, u=k + OFFSET), on)
        universes.append(e_on)
        r = dict(universe=k + OFFSET, highpass_hz=u["hp"], asr_mode=u["asr"], iclabel_rule=u["ic"], spca="pc1", n=on["n"])
        for v in VAR:
            for m in ("mean_db", "t", "p"):
                r[f"{v}_{m}"] = on["tests"][v][m]
        rows.append(r)
        print(f"{ds} u{k:02d} -> u{k + OFFSET}: headline {h['mean_db']:+.6f} t {h['t']:.6f} (table {row.mean_db:+.6f} / {row.t:.6f})")
    c["ok"] = bool(c["off_max_export_diff"] <= 5e-5 + 2e-6 and c["off_max_table_diff"] <= 1e-6
                   and c["on_max_table_diff"] <= 1e-6 and c["n_equal"] and len(universes) == 27)
    ctrl[ds] = c
    meta = {k: ex[k] for k in ex if k != "universes"}
    meta["spectral_pca"] = "first spectral principal component removed per participant (src/nodes/spca_node.py, fit 8-40 Hz)"
    outs[ds] = (dict(meta, universes=universes), pd.DataFrame(rows))
    print(f"{ds}: {json.dumps(c)}")
ctrl["all_passed"] = all(ctrl[ds]["ok"] for ds in ("stepup", "jacobsen"))
if not ctrl["all_passed"]:
    sys.exit("controls failed; nothing written")
for ds, (ex_on, tab) in outs.items():
    (DATA / f"export_spca_{ds}.json").write_text(json.dumps(ex_on, separators=(",", ":")), encoding="utf-8")
    tab.to_csv(DATA / f"ROI_sensitivity_spca_{ds}.tsv", sep="\t", index=False, float_format="%.6g")
for ds in ("stepup", "jacobsen"):
    ctrl[ds].pop("sources")  # counts of local array types; not needed on the page
(DATA / "controls_spca.json").write_text(json.dumps(ctrl, indent=1), encoding="utf-8")
print("written")
