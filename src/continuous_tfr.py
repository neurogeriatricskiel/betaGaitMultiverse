"""Continuous-segment TFR (config.TFR_MODE == "continuous"), both pipelines.

The Morlet transform runs over the whole walking (CS) segment, padded with
TFR_PAD_S of real data on each side, and each gait cycle is cut out of the
power afterwards, so a cycle's edges see the neighbouring cycles instead of
zeros and no TFR_EDGE_CROP is needed. Padding never crosses a file boundary
(the treadmill STAND/CS join; the overground recording is one file). The
cut runs from the cycle's heel strike to the next one inclusive, so 0 % and
100 % of the warped grid are the same sample of the same continuous power:
the ERSP is continuous across the 0/100 % wrap.

Standing power is the continuous Morlet power of the STAND segment (end
trimmed by BASELINE_EDGE_TRIM_S, padded the same way), averaged over the
samples of the BASELINE_EPOCH_DUR_S epochs that pass the AMP_THRESH
peak-to-peak and absolute checks -- the epochs compute_standing_baseline
keeps. Cycles keep the AMP_THRESH absolute-amplitude rule of the per-cycle
path. Power is computed CHANNEL_CHUNK channels at a time to bound memory.
"""

from typing import NamedTuple

import mne
import numpy as np
import pandas as pd

from src.config import (
    AMP_THRESH,
    BASELINE_EDGE_TRIM_S,
    BASELINE_EPOCH_DUR_S,
    TFR_N_POINTS,
    TFR_PAD_S,
)
from src.ersp import warp_cycle_to_grid

CHANNEL_CHUNK = 4  # channels per Morlet call (a 300 s segment at 53 freqs is ~130 MB per chunk)
EVENT_COLUMNS = ("lto_s", "lhs_s", "rto_s")


class ContinuousErsp(NamedTuple):
    """Mean ERSP over the accepted cycles and the cycle counts."""

    ersp: np.ndarray  # (n_channels, n_freqs, TFR_N_POINTS), dB
    baseline: np.ndarray  # (n_channels, n_freqs), standing power
    n_cycles: int
    n_rejected_amplitude: int
    n_rejected_event_order: int
    n_rejected_bounds: int
    source_ersp: np.ndarray | None = None  # 20*log10(mean |X| / mean |X_standing|), if asked


def annotation_window(raw: mne.io.BaseRaw, description: str) -> tuple[float, float]:
    """Onset and end (s) of the single annotation ``description``, end clipped to the recording."""
    found = [a for a in raw.annotations if a["description"] == description]
    if len(found) != 1:
        raise RuntimeError(f"Expected 1 {description} annotation, found {len(found)}")
    onset = float(found[0]["onset"])
    return onset, min(onset + float(found[0]["duration"]), float(raw.times[-1]))


def file_bounds(raw: mne.io.BaseRaw, tmin: float, tmax: float) -> tuple[float, float]:
    """Edges (s) of the recording file that holds [tmin, tmax].

    Concatenated files are separated by "BAD boundary" / "EDGE boundary"
    annotations; the bounds are the nearest boundary at or before ``tmin``
    and at or after ``tmax``, else the recording edges.
    """
    joins = [float(a["onset"]) for a in raw.annotations if "boundary" in a["description"].lower()]
    lo = max([t for t in joins if t <= tmin + 1e-9], default=0.0)
    hi = min([t for t in joins if t >= tmax - 1e-9], default=float(raw.times[-1]))
    return lo, hi


def padded_data(
    raw: mne.io.BaseRaw, tmin: float, tmax: float, pad_s: float = TFR_PAD_S
) -> tuple[np.ndarray, float]:
    """Return data from ``tmin - pad_s`` to ``tmax + pad_s``, clipped to the segment's file.

    Returns
    -------
    data : numpy.ndarray, shape (n_channels, n_samples)
    start : float
        Time (s) of the first returned sample.
    """
    lo, hi = file_bounds(raw, tmin, tmax)
    start, stop = max(tmin - pad_s, lo), min(tmax + pad_s, hi)
    return raw.copy().crop(start, stop).load_data().get_data(), start


def morlet_power(
    data: np.ndarray, sfreq: float, freqs: np.ndarray, n_cycles: np.ndarray
) -> np.ndarray:
    """Morlet power of (n_channels, n_samples) data, shape (n_channels, n_freqs, n_samples)."""
    return mne.time_frequency.tfr_array_morlet(
        data[np.newaxis], sfreq=sfreq, freqs=freqs, n_cycles=n_cycles, output="power",
        zero_mean=True, verbose=False,
    )[0]  # fmt: skip


def baseline_samples(
    stand: np.ndarray, start: float, sfreq: float, t0: float, t1: float
) -> np.ndarray:
    """Return the samples of the standing epochs in [t0, t1] that pass AMP_THRESH.

    ``stand`` starts at time ``start`` (s).

    Epochs start at ``t0`` every BASELINE_EPOCH_DUR_S s and span that
    duration plus one sample; an epoch is kept if every channel's
    peak-to-peak and absolute amplitude are within AMP_THRESH.
    """
    keep, onset = [], t0
    n_epoch = int(round(BASELINE_EPOCH_DUR_S * sfreq)) + 1
    while onset + BASELINE_EPOCH_DUR_S <= t1 + 1e-9:
        i0 = int(round((onset - start) * sfreq))
        seg = stand[:, i0 : i0 + n_epoch]
        if np.ptp(seg, axis=1).max() <= AMP_THRESH and np.abs(seg).max() <= AMP_THRESH:
            keep.append(np.arange(i0, i0 + n_epoch))
        onset += BASELINE_EPOCH_DUR_S
    if not keep:
        raise RuntimeError("every standing epoch exceeds the amplitude threshold")
    return np.unique(np.concatenate(keep))


def cycle_windows(
    cycles: pd.DataFrame, sfreq: float, offset_s: float, n_walk: int, walk: np.ndarray
) -> tuple[list[tuple[int, int, list[int]]], int, int, int]:
    """Sample windows of the usable cycles in the padded walking data.

    Parameters
    ----------
    cycles : pandas.DataFrame
        rhs_start_s, rhs_end_s, lto_s, lhs_s, rto_s in seconds from the CS onset.
    sfreq : float
        Sampling rate, Hz.
    offset_s : float
        CS onset minus the start of the padded data, s.
    n_walk : int
        Samples of the unpadded CS segment (cycles beyond it are skipped).
    walk : numpy.ndarray, shape (n_channels, n_samples)
        Padded walking data, for the amplitude rule.

    Returns
    -------
    windows : list of (i0, i1, [lto, lhs, rto])
        First and last (next heel strike) sample in the padded data, events relative to i0.
    n_bounds, n_amplitude, n_event_order : int
        Cycles skipped for lying outside the CS segment, for amplitude, for event order.
    """
    windows, n_bounds, n_amplitude, n_order = [], 0, 0, 0
    for _, row in cycles.iterrows():
        w0, w1 = int(round(row["rhs_start_s"] * sfreq)), int(round(row["rhs_end_s"] * sfreq))
        if w0 < 0 or w1 > n_walk or w1 <= w0:
            n_bounds += 1
            continue
        i0 = int(round((row["rhs_start_s"] + offset_s) * sfreq))
        i1 = int(round((row["rhs_end_s"] + offset_s) * sfreq))
        if i1 + 1 > walk.shape[1]:
            n_bounds += 1
            continue
        seg = walk[:, i0:i1]
        if not np.isfinite(seg).all() or np.abs(seg).max() > AMP_THRESH:
            n_amplitude += 1
            continue
        events = [int(round((row[k] + offset_s) * sfreq)) - i0 for k in EVENT_COLUMNS]
        if not 0 < events[0] < events[1] < events[2] < i1 - i0:
            n_order += 1
            continue
        windows.append((i0, i1, events))
    return windows, n_bounds, n_amplitude, n_order


def continuous_ersp(
    raw: mne.io.BaseRaw,
    cycles: pd.DataFrame,
    anchors: tuple[float, float, float],
    freqs: np.ndarray,
    n_cycles: np.ndarray,
    n_points: int = TFR_N_POINTS,
    magnitude: bool = False,
) -> ContinuousErsp:
    """Mean ERSP over cycles, dB re standing, with the continuous-segment TFR.

    Parameters
    ----------
    raw : mne.io.BaseRaw
        ICA-corrected recording with one "STAND" and one "CS" annotation.
    cycles : pandas.DataFrame
        Gait cycles (rhs_start_s, rhs_end_s, lto_s, lhs_s, rto_s), seconds from the CS onset.
    anchors : tuple of float
        (LTO, LHS, RTO) warp targets, % of the cycle.
    freqs : numpy.ndarray
        Morlet frequencies, Hz.
    n_cycles : numpy.ndarray
        Morlet cycles per frequency.
    n_points : int, optional
        Warped grid size.
    magnitude : bool, optional
        Also return the source-order ERSP (src.averaging_order),
        20*log10(mean_k |X_k| / mean |X_standing|) with |X| = sqrt(P), from the same power.

    Returns
    -------
    ContinuousErsp
        ERSP is the mean over cycles of 10*log10(P_cycle / P_standing).
    """
    sfreq = raw.info["sfreq"]
    cs_on, cs_end = annotation_window(raw, "CS")
    st_on, st_end_full = annotation_window(raw, "STAND")
    st_end = st_end_full - BASELINE_EDGE_TRIM_S
    if st_end <= st_on:
        raise RuntimeError(
            f"standing segment too short after trimming ({st_end_full - st_on:.1f} s)"
        )
    walk, walk_start = padded_data(raw, cs_on, cs_end)
    stand, stand_start = padded_data(raw, st_on, st_end)
    keep = baseline_samples(stand, stand_start, sfreq, st_on, st_end)
    n_walk = raw.copy().crop(cs_on, cs_end).n_times  # as cycle_tfr.annotation_segment
    windows, n_bounds, n_amplitude, n_order = cycle_windows(
        cycles, sfreq, cs_on - walk_start, n_walk, walk
    )
    n_ch = walk.shape[0]
    total = np.zeros((n_ch, len(freqs), n_points))
    baseline = np.zeros((n_ch, len(freqs)))
    mag_total, mag_base = np.zeros_like(total), np.zeros_like(baseline)
    for c0 in range(0, n_ch, CHANNEL_CHUNK):
        rows = slice(c0, min(c0 + CHANNEL_CHUNK, n_ch))
        stand_power = morlet_power(stand[rows], sfreq, freqs, n_cycles)[..., keep]
        base = stand_power.mean(axis=-1)
        baseline[rows] = base
        if magnitude:
            mag_base[rows] = np.sqrt(stand_power).mean(axis=-1)
        del stand_power
        power = morlet_power(walk[rows], sfreq, freqs, n_cycles)
        for i0, i1, events in windows:
            warped = warp_cycle_to_grid(power[..., i0 : i1 + 1], *events, anchors=anchors,
                                        n_points=n_points)  # fmt: skip
            total[rows] += 10 * np.log10(warped / base[..., np.newaxis])
            if magnitude:
                mag_total[rows] += warp_cycle_to_grid(
                    np.sqrt(power[..., i0 : i1 + 1]), *events, anchors=anchors, n_points=n_points
                )
        del power
    ersp = total / len(windows) if windows else np.full_like(total, np.nan)
    source = None
    if magnitude and windows:
        source = 20 * np.log10(mag_total / len(windows) / mag_base[..., np.newaxis])
    return ContinuousErsp(ersp, baseline, len(windows), n_amplitude, n_order, n_bounds, source)
