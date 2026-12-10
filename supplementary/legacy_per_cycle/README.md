# Legacy: per-cycle TFR results

Superseded. These are the group results of the earlier pipeline that computed the time-frequency
transform separately for each gait cycle (`TFR_MODE = "per_cycle"`). The current pipeline computes
the TFR once on the continuous recording and cuts the cycles afterwards (`continuous`; see
`docs/decisions.md` and `src/continuous_tfr.py`). The files are kept for comparison only; no figure
or number in the manuscript is taken from them.

| File (per dataset `<ds>`) | Contents |
|---|---|
| `<ds>_multiverse_universes_per_cycle.tsv` | Per universe: decisions, n, mean dB, t, p, 95 % CI |
| `<ds>_speccurve_per_cycle.png` | Specification curve |
| `<ds>_multiverse_zoom_per_cycle.png`, `<ds>_zoom_arrays_per_cycle.npz` | Zoom figure and its cache |
| `<ds>_multiverse_frontal_per_cycle.txt`, `.tsv` | Frontal components across universes |
| `stepup/stepup_multiverse_lowpass40_vs_60_per_cycle.tsv`, `stepup_speccurve_lowpass40_per_cycle.png` | 40 vs 60 Hz low-pass comparison |

The per-participant contrasts of this run are participant level
(`archive/participant_level/<ds>/legacy_per_cycle/`, with the per-cycle `multiverse_results` file).
