"""Continuous-segment TFR (src.continuous_tfr) on synthetic data; per-cycle path on real data.

The real-data test recomputes one subject per dataset with the per-cycle
path and compares it with the stored per-cycle arrays kept in
datasets/<ds>/d05_ersp_per_cycle/ (skipped when the data are absent).
"""

import mne
import numpy as np
import pandas as pd
import pytest

from src import config_jacobsen
from src.continuous_tfr import continuous_ersp, file_bounds, padded_data

SFREQ = 250.0
FREQS = np.arange(13.0, 31.0, 4.0)
N_CYCLES = FREQS / 2.0
ANCHORS = (16.0, 50.0, 66.0)
STAND_S, CS_S, PERIOD_S = 30.0, 60.0, 1.0


def synthetic_raw(boundary: bool = False, seed: int = 0) -> mne.io.RawArray:
    """STAND then CS; CS noise amplitude-modulated once per gait cycle (10 uV scale)."""
    rng = np.random.default_rng(seed)
    t = np.arange(int((STAND_S + CS_S) * SFREQ)) / SFREQ
    gain = np.where(t < STAND_S, 1.0, 1.0 + 0.6 * np.sin(2 * np.pi * (t - STAND_S) / PERIOD_S))
    data = 10e-6 * rng.standard_normal((2, t.size)) * gain
    raw = mne.io.RawArray(data, mne.create_info(["Cz", "C3"], SFREQ, "eeg"), verbose=False)
    onsets, durations, labels = [0.0, STAND_S], [STAND_S, CS_S], ["STAND", "CS"]
    if boundary:
        onsets, durations, labels = [*onsets, STAND_S], [*durations, 0.0], [*labels, "BAD boundary"]
    raw.set_annotations(mne.Annotations(onsets, durations, labels))
    return raw


def cycle_table(first: int, last: int) -> pd.DataFrame:
    """Contiguous cycles first..last (heel strike at k s after the CS onset)."""
    k = np.arange(first, last + 1, dtype=float)
    return pd.DataFrame({
        "rhs_start_s": k * PERIOD_S, "rhs_end_s": (k + 1) * PERIOD_S,
        "lto_s": (k + 0.16) * PERIOD_S, "lhs_s": (k + 0.50) * PERIOD_S,
        "rto_s": (k + 0.66) * PERIOD_S,
    })  # fmt: skip


def test_next_cycle_starts_where_this_one_ends():
    raw = synthetic_raw()
    this = continuous_ersp(raw, cycle_table(10, 10), ANCHORS, FREQS, N_CYCLES)
    nxt = continuous_ersp(raw, cycle_table(11, 11), ANCHORS, FREQS, N_CYCLES)
    # 100 % of one cycle and 0 % of the next are the same sample of the same power
    assert np.array_equal(this.ersp[..., -1], nxt.ersp[..., 0])


def test_group_ersp_continuous_across_wrap():
    out = continuous_ersp(synthetic_raw(), cycle_table(3, 55), ANCHORS, FREQS, N_CYCLES)
    assert out.n_cycles == 53
    jump = np.abs(out.ersp[..., -1] - out.ersp[..., 0]).max()
    modulation = np.ptp(out.ersp, axis=-1).min()
    assert modulation > 2.0  # dB, the imposed per-cycle modulation is resolved
    assert jump < 0.1 * modulation


def test_magnitude_order_leaves_ersp_unchanged():
    raw, cycles = synthetic_raw(), cycle_table(3, 20)
    plain = continuous_ersp(raw, cycles, ANCHORS, FREQS, N_CYCLES)
    both = continuous_ersp(raw, cycles, ANCHORS, FREQS, N_CYCLES, magnitude=True)
    assert plain.source_ersp is None
    assert np.array_equal(plain.ersp, both.ersp)
    assert both.source_ersp.shape == both.ersp.shape
    # mean of log power sits ~2.5 dB below the log of mean magnitude for noise (Euler gamma)
    assert 1.0 < (both.source_ersp - both.ersp).mean() < 4.0


def test_padding_stops_at_file_boundary():
    joined, single = synthetic_raw(boundary=True), synthetic_raw()
    assert file_bounds(joined, STAND_S, STAND_S + CS_S) == (STAND_S, joined.times[-1])
    assert file_bounds(joined, 0.0, STAND_S - 2.0) == (0.0, STAND_S)
    assert file_bounds(single, STAND_S, STAND_S + CS_S) == (0.0, single.times[-1])
    _, start = padded_data(joined, STAND_S, STAND_S + CS_S)
    assert start == STAND_S  # no STAND data before the CS onset
    _, start = padded_data(single, STAND_S, STAND_S + CS_S)
    assert start == STAND_S - 3.0


def test_amplitude_rule_rejects_cycle():
    raw = synthetic_raw()
    data = raw.get_data()
    data[0, int((STAND_S + 20.5) * SFREQ)] = 400e-6  # inside cycle 20
    raw = mne.io.RawArray(data, raw.info, verbose=False).set_annotations(raw.annotations)
    out = continuous_ersp(raw, cycle_table(18, 22), ANCHORS, FREQS, N_CYCLES)
    assert (out.n_cycles, out.n_rejected_amplitude) == (4, 1)


@pytest.mark.parametrize(
    ("dataset", "subject"), [("stepup", "S23"), ("jacobsen", "006")]
)  # fmt: skip
def test_per_cycle_path_reproduces_stored_arrays(dataset, subject):
    from src.ersp import load_group_anchors
    from src.paths import get_dataset_dirs
    from src.reference_ersp import subject_ersp

    dirs = get_dataset_dirs(dataset)
    legacy = dirs["ersp"].parent / "d05_ersp_per_cycle"
    clean = dirs["clean"] / f"sub-{subject}_desc-icaClean_concat_raw.fif"
    if not (legacy / f"sub-{subject}_ersp_beta.npy").exists() or not clean.exists():
        pytest.skip("stored per-cycle arrays or clean data not available")
    anchors = (
        tuple(config_jacobsen.REFERENCE_WARP_ANCHORS_PCT)
        if dataset == "jacobsen"
        else load_group_anchors(dirs["anchors"])
    )
    raw = mne.io.read_raw_fif(clean, preload=True, verbose=False)
    segments = np.load(dirs["gaitepochs"] / f"sub-{subject}_gait_segments.npy", allow_pickle=True)
    sfreq = float(np.load(dirs["gaitepochs"] / f"sub-{subject}_gait_sfreq.npy"))
    cycles = pd.read_csv(dirs["gaitepochs"] / f"sub-{subject}_cycles_kept.tsv", sep="\t")
    result = subject_ersp(raw, segments, sfreq, cycles, anchors, subject)
    for key, name in (("ersp", "beta"), ("double_stance", "double_stance"), ("swing", "swing")):
        stored = np.load(legacy / f"sub-{subject}_ersp_{name}.npy")
        assert np.array_equal(result[key], stored), key
