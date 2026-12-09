# APA formatting: outputs that would change on regeneration

Status (2026-12-09, Stage A of the cleanup): **partly regenerated**.
- Regenerated from stored data: the two `*_betaphase_stats.txt` files (`prepana07`) and the two spec-curve figures
  (`mulana03`). Checks:
  - SHA-256 over all 134 files in `results/figures`, `results/supplementary`, `results/pipeline`,
    `results/multiverse/<ds>/outputs` and `comet/`: only these 4 files changed; every TSV, JSON and npz is byte-identical.
  - Stats files: the APA line was appended; every existing line is byte-identical.
  - Spec curves: same image size; 7,634 changed pixels, all in one 33 × 688 px strip (the legend line
    "p < 0.05" → "p < .05"); nothing else in the image changed.
- Not regenerated: the two `*_multiverse_zoom.png`. They contain no topographies (heatmaps and beta traces only; no
  `plot_topomap` in `src/multiverse_zoom.py`), so they do not need to wait for the topography fix (Stage B). They were
  not in the Stage A list, and their APA panel titles are still waiting for your go.

Helper: `src/apa.py` (`format_p`, `format_p_text`, `format_t`, `format_ci`, `format_mean`, `format_test`,
`format_number`, `format_alpha`), tests in `tests/test_apa.py`. Rules: p to three decimals without a leading zero,
"< .001" below .001; t and effects to two decimals (leading zero kept); "95% CI [lo, hi]"; U+2212 for negative
numbers in display text only. TSV / JSON / npz outputs keep raw values and are not affected.

## Code changed

| file | function | change |
|---|---|---|
| `src/apa.py` (new) | all | shared helper |
| `tests/test_apa.py` (new) | - | unit tests |
| `src/plot_style.py` | `format_p` | now returns `apa.format_p_text(p)` ("p = .012", "p < .001") instead of "p = 0.0123" / "p < 0.001" |
| `src/multiverse_zoom.py` | panel titles in the zoom figure | "M = 0.35 dB, t(14) = 5.11, p < .001" instead of "+0.35 dB, t(14) = 5.11, p = 0.00016" |
| `src/spec_curve.py` | legend labels | "p < .05" / "p ≥ .05" instead of "p < 0.05" / "p >= 0.05" |
| `scripts/prepana07_betaphase_stats.py` | `format_summary` | one APA line added under the existing full-precision lines (the explorer export parses those lines; they stay) |

## Figures and text outputs that would change (old vs new text)

| output file | produced by | old text | new text |
|---|---|---|---|
| `results/figures/stepup_multiverse_zoom.png` | src/multiverse_zoom.py (panel title, lowest universe 22) | +0.35 dB, t(14) = 5.11, p < 0.001 | M = 0.35 dB, t(14) = 5.11, p < .001 |
| `results/figures/stepup_multiverse_zoom.png` | src/multiverse_zoom.py (panel title, median universe 7) | +1.24 dB, t(14) = 6.50, p < 0.001 | M = 1.24 dB, t(14) = 6.50, p < .001 |
| `results/figures/stepup_multiverse_zoom.png` | src/multiverse_zoom.py (panel title, highest universe 2) | +1.76 dB, t(14) = 5.17, p < 0.001 | M = 1.76 dB, t(14) = 5.17, p < .001 |
| `results/figures/jacobsen_multiverse_zoom.png` | src/multiverse_zoom.py (panel title, lowest universe 16) | +0.24 dB, t(13) = 3.06, p = 0.00907 | M = 0.24 dB, t(13) = 3.06, p = .009 |
| `results/figures/jacobsen_multiverse_zoom.png` | src/multiverse_zoom.py (panel title, median universe 15) | +0.40 dB, t(13) = 4.38, p < 0.001 | M = 0.40 dB, t(13) = 4.38, p < .001 |
| `results/figures/jacobsen_multiverse_zoom.png` | src/multiverse_zoom.py (panel title, highest universe 21) | +0.59 dB, t(13) = 3.53, p = 0.00366 | M = 0.59 dB, t(13) = 3.53, p = .004 |
| `results/pipeline/stepup/qc/stepup_betaphase_stats.txt` | scripts/prepana07_betaphase_stats.py format_summary (new line added; existing lines unchanged) | (none) |   APA: t(16) = 5.10, p < .001, M = 1.66 dB  **(regenerated)** |
| `results/pipeline/jacobsen/qc/jacobsen_betaphase_stats.txt` | scripts/prepana07_betaphase_stats.py format_summary (new line added; existing lines unchanged) | (none) |   APA: t(17) = 3.96, p = .001, M = 0.52 dB  **(regenerated)** |
| `results/figures/stepup_speccurve.png` | src/spec_curve.py legend | p < 0.05, one-sample t-test vs 0, uncorrected | p < .05, one-sample t-test vs 0, uncorrected |
| `results/figures/jacobsen_speccurve.png` | src/spec_curve.py legend | p < 0.05, one-sample t-test vs 0, uncorrected | p < .05, one-sample t-test vs 0, uncorrected |

The `p ≥ .05` legend entry appears only if a universe is not significant (none at present: 27 / 27).

## Left unchanged on purpose (verification and QC logs, full precision)

These print t to three decimals and p to 3-4 significant digits into console output or QC `.txt` files that are
compared against stored values (reproduction checks, tolerances of 1e-3 or less). APA rounding would hide the
agreement they document. They can be switched to `src/apa.py` if you want them manuscript-ready:

| file | line(s) | output |
|---|---|---|
| `scripts/prepana06_plotbetagait.py` | 55-59 | console check of the displayed cohort |
| `scripts/prepana06b_plot_gpm_supplement.py` | 53-64 | console check vs the primary result |
| `scripts/prepana07_betaphase_stats.py` | 63-64 | `<ds>_betaphase_stats.txt` (kept; APA line added) |
| `scripts/qc/qc_gpm_band_check.py` | 70 | `<ds>_gpm_band_check.txt` |
| `scripts/qc/qc_ica_audit.py` | 104 | ICA audit text |
| `scripts/qc/qc_join_transient.py` | 254 | `stepup_join_transient.txt` |
| `scripts/qc/qc_roi_channel_sensitivity.py` | 108, 121, 127, 146 | `<ds>_roi_channel_sensitivity.txt` (incl. tab-separated tables) |
| `src/averaging_order.py` | 210-216 | `<ds>_ersp_averaging_order.txt`, `<ds>_gpm_averaging_order.txt` |
| `src/multiverse_frontal.py` | 157 | `<ds>_multiverse_frontal.txt` (Pearson r / Spearman rho with p, `.2g`) |
| `src/multiverse_zoom.py` | 67 | console summary (`p={...:.4g}`) |
| `scripts/mulana03_visualize_multiverse.py` | 57 | console count "universes p < 0.05" |

## Hand-written docs changed (p-values only)

- `readme.md`: "27 / 27 universes p < 0.05" -> "p < .05".
- `docs/decisions.md`: "p = 1.07e-4" -> "p < .001"; "p < 0.05" -> "p < .05"; "p = 0.000123" -> "p < .001".
- `docs/figures.md`: the figure p-value rule paragraph; "p < 0.05" -> "p < .05" (2x); zoom-figure captions
  "p = 0.00016" -> "p < .001", "p < 0.001" -> "p < .001" (2x), "p = 0.0091" -> "p = .009", "p = 0.00074" -> "p < .001",
  "p = 0.0037" -> "p = .004"; GPM section "p = 0.0039" -> "p = .004". The zoom captions still give the exact p
  1.4e-05 / 1.43e-04 as a pointer to the table (not changed). t values written to three decimals in the decision notes
  (e.g. 5.098 vs 5.129) were left as they are: they document small differences that two decimals would hide.
  The captions' "+0.35 dB" style effects match the current figures; they would become "M = 0.35 dB" after
  regeneration.

## Notebooks (not re-executed)

- `notebooks/treadmill_frontal_troubleshooting.ipynb`, cell 35 (code): Pearson r / Spearman rho with p (`scipy.stats.pearsonr`,
  `spearmanr`); the stored output is a raw DataFrame with columns `pearson_r`, `p`, `spearman_rho`, `p_rho`.
- `notebooks/treadmill_stepwise_qc.ipynb`: no p-values or test statistics (matches for `p` are path variables).

## Explorer

`results/diag_treadmill_qc/explorer/multiverse_explorer.html` already uses the same rules (see its REPORT_style.md).
## Rounding notes (not changed; for your decision)

- `docs/figures.md`, overground zoom caption, highest universe: corrected "t(13) = 3.54" → "t(13) = 3.53" (Stage A).
  The stored t is 3.534939 (`jacobsen_multiverse_universes.tsv`, universe 21); the figure title shows 3.53.
- `jacobsen_betaphase_stats.txt`, APA mean: **M = 0.52 dB**.
  - Computed by `prepana07` (`src.reference_stats.paired_test`) from the unrounded per-participant ROI values. These
    are recomputed from the stored per-participant ERSP and ROI-weight arrays in
    `datasets/jacobsen/.../d05_ersp/sub-*_ersp_double_stance.npy`, `_ersp_swing.npy` and `_roi_weights.npy`
    (n = 18, the `config.SUBJECTS` set this file reports).
  - Unrounded mean difference 0.515147502610938 dB → 0.52; t 3.9577362660757376; p 0.0010161495821311261.
  - The mean of the 3-decimal diffs printed in the file (0.515167) would also give 0.52.
- The 11 verification and QC logs listed above keep full precision (unchanged).
