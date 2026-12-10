# Treadmill low-pass 40 Hz vs 60 Hz

The treadmill multiverse was first run with a 40 Hz raw low-pass; the reported run uses 60 Hz.
This folder compares the two runs on the same 27-universe grid.

| Output (`results/`) | Contents |
|---|---|
| `stepup_multiverse_lowpass40_vs_60.tsv` | Per universe: mean (dB), one-sample t, p and n at 60 Hz and at 40 Hz. The 60 Hz columns equal the current specification-curve statistics |
| `stepup_speccurve_lowpass40.png` | Specification curve of the 40 Hz run, drawn with the main figure's code |

The 40 Hz run was computed with the per-cycle TFR and is not recomputed; the 60 Hz run uses the TFR
mode stored in its results. Column suffixes and the figure title name each run's TFR.

Run (treadmill; < 1 min; reads both git-ignored `multiverse_results.pkl` files):

```
python supplementary/sensitivity/lowpass40/lowpass40_supplement.py
```

Manuscript: Supplement (sensitivity of the treadmill multiverse to the low-pass).
