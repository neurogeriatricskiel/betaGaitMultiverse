"""2-D channel positions for the explorer topographies: the mne.viz.plot_topomap projection with the display sphere of
the manuscript figures (src.spatial_filter.topomap_sphere: centred under Cz, z = 0, r = 0.095 m), stored relative to
the sphere centre; radius = the head-circle radius. Used by rc_group.py; run alone to rewrite positions.json only:
    python rc_positions.py <stepup|jacobsen>
(reads the 3-D positions stored in the first participant's WORK/recompute/<ds>/iNN/u01.npz)."""
import json
import sys
from pathlib import Path

import mne
import numpy as np
from mne.channels.layout import _find_topomap_coords

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import RC, ROOT  # noqa: E402

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from src.spatial_filter import topomap_sphere  # noqa: E402


def positions_json(names, pos3d) -> dict:
    """{ch_names, xy (relative to the sphere centre, m), radius (m)} for the explorer."""
    info = mne.create_info(list(names), 250.0, "eeg")
    for i, p in enumerate(pos3d):
        info["chs"][i]["loc"][:3] = p
    sph = topomap_sphere(info)
    xy = _find_topomap_coords(info, picks=list(range(len(names))), sphere=sph)
    return dict(ch_names=list(names), xy=np.round(xy - sph[:2], 5).tolist(), radius=float(sph[3]))


if __name__ == "__main__":
    ds = sys.argv[1]
    first = sorted((RC / ds).glob("i*/u01.npz"))[0]
    z = np.load(first)
    out = positions_json([str(c) for c in z["ch_names"]], z["pos"])
    (RC / ds / "group" / "positions.json").write_text(json.dumps(out), encoding="utf-8")
    print(f"{ds}: positions.json rewritten from {first.parent.name}/{first.name} ({len(out['ch_names'])} channels)")
