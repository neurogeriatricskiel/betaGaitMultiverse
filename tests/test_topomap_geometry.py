"""Topography geometry with the display sphere (src.spatial_filter.topomap_sphere).

Every channel above the sphere's equator projects inside the head circle, the channels
allowed outside it are exactly the expected ones, and the colour disc
(TOPOMAP_COLOUR_EXTENT x the head radius, one value for both datasets) contains every
channel. Positions come from the header of one preprocessed recording per dataset
(mne.io.read_info, no data loaded); the test is skipped where the datasets are not available.
"""

import numpy as np
import pytest
from mne.channels.layout import _find_topomap_coords

from src.paths import get_dataset_dirs
from src.spatial_filter import (
    TOPOMAP_COLOUR_EXTENT,
    TOPOMAP_HEAD_RADIUS,
    topomap_kwargs,
    topomap_sphere,
)

TOL = 1.005  # r2d above this counts as outside (overground rim channels sit at 1.000)
EXPECTED_OUTSIDE = {
    "stepup": {"M1", "M2"},
    "jacobsen": {"F9", "F10", "FT9", "FT10", "TP9", "TP10", "P9", "P10", "PO9", "PO10", "I1", "I2"},
}


def _info(dataset):
    import mne

    files = sorted(get_dataset_dirs(dataset)["clean"].glob("sub-*_desc-icaClean_concat_raw.fif"))
    if not files:
        pytest.skip(f"no preprocessed {dataset} recording available")
    return mne.io.read_info(files[0], verbose=False)


@pytest.mark.parametrize("dataset", ["stepup", "jacobsen"])
def test_channels_inside_head_circle(dataset):
    info = _info(dataset)
    sphere = topomap_sphere(info)
    assert sphere[2] == 0.0 and sphere[3] == TOPOMAP_HEAD_RADIUS
    pos = np.array([c["loc"][:3] for c in info["chs"]])
    xy = _find_topomap_coords(info, picks=list(range(len(info.ch_names))), sphere=sphere)
    r2d = np.hypot(*(xy - sphere[:2]).T) / sphere[3]
    above = pos[:, 2] - sphere[2] > 0
    outside = {n for n, r in zip(info.ch_names, r2d, strict=True) if r > TOL}
    bad_above = {n for n, r, a in zip(info.ch_names, r2d, above, strict=True) if a and r > TOL}
    assert not bad_above, f"channels above the equator outside the head circle: {sorted(bad_above)}"
    assert outside == EXPECTED_OUTSIDE[dataset]
    # the channels outside lie below the equator
    assert all(not above[info.ch_names.index(n)] for n in outside)


@pytest.mark.parametrize("dataset", ["stepup", "jacobsen"])
def test_colour_disc_contains_every_channel(dataset):
    info = _info(dataset)
    kw = topomap_kwargs(info)
    sphere, out = kw["sphere"], kw["outlines"]
    assert kw["extrapolate"] == "head"
    xy = _find_topomap_coords(info, picks=list(range(len(info.ch_names))), sphere=sphere)
    r = np.hypot(*(xy - sphere[:2]).T)
    clip = out["clip_radius"][0]
    assert clip == pytest.approx(TOPOMAP_COLOUR_EXTENT * TOPOMAP_HEAD_RADIUS)
    assert tuple(out["clip_origin"]) == pytest.approx(tuple(sphere[:2]))
    outermost = info.ch_names[int(r.argmax())]
    assert r.max() < clip, f"outermost channel {outermost} outside the colour disc"
    mask_r = np.hypot(out["mask_pos"][0] - sphere[0], out["mask_pos"][1] - sphere[1])
    assert np.allclose(mask_r, clip)
    # outline drawn at the head radius around the same centre
    head_r = np.hypot(out["head"][0] - sphere[0], out["head"][1] - sphere[1])
    assert np.allclose(head_r, TOPOMAP_HEAD_RADIUS)
