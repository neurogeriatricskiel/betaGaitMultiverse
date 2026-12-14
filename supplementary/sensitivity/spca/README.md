# Spectral PCA (sPCA)

Question: how much of the double stance − swing contrast is removed when the first spectral
principal component (PC1) is removed, and is that reduction specific to PC1?

The node is `src/nodes/spca_node.py` (decision node "spectral PCA", levels "off" and "PC1
removed").
- **Fit:** one fit per participant, on the warped all-channel ERSP (dB re standing).
- **Matrix fitted:** the ERSP averaged over the gait cycle; channels are the observations,
  frequencies the features.
- **Covariance:** centred per frequency, not scaled.
- **Grid:** 8–40 Hz, 1 Hz steps.
- **Projection:** PC1 removed at every cycle point; no mean re-added.

All tests are one-sample *t*-tests against 0, two-sided and **uncorrected**.

| File | Content |
|---|---|
| `qc_spca_specificity.py` | Specificity controls on the reference pipelines (fit grid 8–40 Hz); light, under 1 min per dataset |
| `results/<ds>_spca_specificity.txt` | Group-level contrast after each control, reduction and share of the contrast removed |
| `results/<ds>_spca_random_null.tsv` | Group reduction (dB) for each of the 1,000 random directions (null distribution) |
| `results/<ds>_spca_reference_fit8-60.txt` | Sensitivity: the reference table of `scripts/15_spca_reference.py` with the node fitted on 8-60 Hz instead of 8-40 Hz (same ROIs, bands and cohorts) |
| `results/<ds>_spca_flat_qc.tsv` | QC diagnostic, not a node: per universe, the ROI 13-30 Hz contrast and t with the frequency-flat direction removed instead of PC1, and the share of the sPCA-off contrast removed by each (`scripts/16_run_spca_multiverse.py`) |
| `results/<ds>_spca_pc1_share_universes.tsv` | Per universe: variance explained by PC1 (median, minimum, maximum over participants) |

The main reference table (fit 8-40 Hz) is `results/<ds>/<ds>_spca_reference.txt`; figures
`figures/<ds>_gpm_spca.png` and `figures/<ds>_topo_spca.png`. The 54-universe multiverse
(spectral PCA off / PC1 removed on each of the 27 preprocessing universes) is in
`results/<ds>/<ds>_multiverse_universes_54.tsv` and `<ds>_multiverse_54_summary.txt`
(`scripts/16_run_spca_multiverse.py`, `scripts/17_spca_multiverse_tables.py`).

## Multiverse (u28-u54)

Every universe of the 27 is repeated with PC1 removed, on exactly its participants (treadmill
n = 15, overground primary n = 14). Controls of the run (local report): fresh float64 recomputation
of 3 random universes per dataset equals the stored arrays (ERSP within 9.5e-7 dB, ROI contrast
within 2e-9 dB); every recomputed participant equals the stored per-participant value; no
non-finite value. Flat-direction QC: across the 27 universes the flat direction removes 96-107 %
of the sPCA-off contrast on the treadmill (PC1: median 96 %) and 105-119 % overground (PC1:
median 79 %; with the flat direction removed the overground contrast is negative in all 27
universes). PC1 variance explained, median per universe: 61-92 % treadmill, 54-87 % overground.

## Fit range

The node uses the 8-40 Hz grid, the multiverse TFR range. On the reference pipelines the
headline changes by less than 0.05 dB between the 8-40 and 8-60 Hz fits. The overground primary
ROI 13-30 Hz contrast with PC1 removed is:
- 8-40 Hz fit: +0.085 dB, *t*(13) = 2.59, *p* = .022;
- 8-60 Hz fit: +0.106 dB, *t*(13) = 1.70, *p* = .112.

The inference depends on the fit range (`docs/decisions.md`).

Run: `python supplementary/sensitivity/spca/qc_spca_specificity.py <stepup|jacobsen>`.

## Overground reference with and without spectral PCA (2026-12-12)

The overground reference applies spectral PCA as in the source study (PC1 removed, fit 8-40 Hz
per participant; `SPCA_REFERENCE` in `src/config.py`); the treadmill reference does not. The
sPCA algorithm equals the source function (`tests/test_spca_source_equivalence.py`); the input
differences are listed in `docs/decisions.md`. The overground reference outputs without spectral
PCA are kept here as a sensitivity copy, written by the same scripts with
`BETAGAIT_REFERENCE_SPCA=off` (each name ends in `_spca_off`; byte-identical to the reference
outputs before spectral PCA was applied):

| File | Same as (with spectral PCA) |
|---|---|
| `results/jacobsen_betaersp_gait_spca_off.png` | `figures/jacobsen_betaersp_gait.png` |
| `results/jacobsen_betaphase_stats_spca_off.txt` | `results/jacobsen/jacobsen_betaphase_stats.txt` |
| `results/jacobsen_duplicate_recordings_spca_off.txt` | `results/jacobsen/jacobsen_duplicate_recordings.txt` |
| `results/jacobsen_gpm_gait_spca_off.png` | `supplementary/sensitivity/averaging_order/results/jacobsen_gpm_gait.png` |
| `results/jacobsen_channel_contrast_spca_off.tsv`, `results/jacobsen_contrast_topography_spca_off.png`, `results/jacobsen_freq_profile_fpz_cz_spca_off.png`, `results/jacobsen_roi_channel_sensitivity_spca_off.txt`, `results/jacobsen_roi_sensitivity_spca_off.tsv` | the files of the same name in `supplementary/sensitivity/roi_definition/results/` |
| `results/jacobsen_reference_spca_sensitivity.tsv` | variant table: spectral PCA off, PC1 removed with the 8-40 Hz fit (the reference) and with the 8-60 Hz fit; 13-30 and 20-30 Hz; headline, no-frontal and narrow ROI and Cz alone; primary cohort (n = 14); written by `scripts/15_spca_reference.py` |

Primary cohort, linear Cz ROI: 13-30 Hz +0.570 dB, *t*(13) = 3.51, *p* = .004 without and
+0.085 dB, *t*(13) = 2.59, *p* = .022 with spectral PCA; 20-30 Hz +0.499 dB, *t*(13) = 3.68,
*p* = .003 without and -0.075 dB, *t*(13) = -1.57, *p* = .141 with. A row with the source
study's averaging order is not included (those ERSPs are not stored per participant), nor a fit
pooled over the four walking conditions (not pursued by decision).

## Specificity controls

Each control removes one frequency-space direction per participant instead of PC1:

| Control | Direction removed |
|---|---|
| (1) | PC1: the node |
| (2) | PC2 |
| (3) | 1,000 random unit directions (seed 42, `src.config.RANDOM_STATE`), one per draw for all participants |
| (4a) | Another participant's PC1: cyclic shift *k* = 1, and the range over all shifts |
| (4b) | PC1 fitted with the frequency values permuted independently within each channel (100 draws) |
| (4c) | The participant's own PC1, removed from only the cycle-mean part or from only the GPM part |

Notes on the controls:
- **(4b):** one permutation shared by all channels would only permute the covariance and return PC1
  itself. That is why each channel is permuted on its own.
- **(4c):** the double stance − swing contrast does not depend on the cycle mean, so removing PC1
  from the cycle mean alone gives no reduction by construction.
- **Added reference line:** the flat direction (equal weight on every frequency) removed instead
  of PC1. Removing it subtracts each participant's 8–40 Hz mean contrast from every frequency, so
  its reduction is the same in every band.

Per-participant values (contrast under each control, PC1 share) are participant level:
`archive/participant_level/<ds>/<ds>_spca_specificity_subjects.tsv`, not distributed.

More: [supplementary/sensitivity/README.md](../README.md).
