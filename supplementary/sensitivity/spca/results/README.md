# Spectral PCA results

Written by `qc_spca_specificity.py`:
- `<ds>_spca_specificity.txt`
- `<ds>_spca_random_null.tsv`

Written by `scripts/16_run_spca_multiverse.py` (one row per universe, sPCA-off numbering 1-27):
- `<ds>_spca_flat_qc.tsv`: flat-direction removal (equal weight on every frequency) as a QC
  column, not a node. ROI 13-30 Hz contrast and t with the flat direction removed, beside the
  sPCA-off and PC1-removed values, and the share of the sPCA-off contrast each removes.
  Overground: primary cohort (n = 14).
- `<ds>_spca_pc1_share_universes.tsv`: variance explained by PC1 per universe (median, minimum
  and maximum over participants).

`<ds>_spca_reference_fit8-60.txt` is written by `scripts/15_spca_reference.py` (8-60 Hz fit
sensitivity table).

Overground reference without spectral PCA (sensitivity copies; the scripts of the reference
outputs run with `BETAGAIT_REFERENCE_SPCA=off`): `jacobsen_betaersp_gait_spca_off.png`,
`jacobsen_betaphase_stats_spca_off.txt`, `jacobsen_duplicate_recordings_spca_off.txt`,
`jacobsen_gpm_gait_spca_off.png`, `jacobsen_channel_contrast_spca_off.tsv`,
`jacobsen_contrast_topography_spca_off.png`, `jacobsen_freq_profile_fpz_cz_spca_off.png`,
`jacobsen_roi_channel_sensitivity_spca_off.txt`, `jacobsen_roi_sensitivity_spca_off.tsv`.
`jacobsen_reference_spca_sensitivity.tsv` (variant table: off, 8-40 Hz fit, 8-60 Hz fit) is
written by `scripts/15_spca_reference.py`. See `../README.md`.

All values are group level. The tests are uncorrected.

More: [supplementary/sensitivity/spca/README.md](../README.md).
