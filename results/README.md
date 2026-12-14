# Results

Group-level results of the main analyses, one folder per dataset: `stepup/` (treadmill) and
`jacobsen/` (overground). Every file is written by a script in `scripts/`; numbers are not edited by
hand. Manuscript sections: M = Methods, R = Results, S = Supplement.

| File (per dataset `<key>`) | Contents | Written by | Used in |
|---|---|---|---|
| `<key>_betaphase_stats.txt` | Reference statistic, double stance vs swing beta (Cz ROI, 13-30 Hz, dB): treadmill t(16) = 5.096, n = 17; overground full cohort t(17) = 3.958, n = 18 (the primary overground statistic is in `jacobsen_duplicate_recordings.txt`). Group part only (see below) | `08_betaphase_stats.py` | R, reference statistic |
| `<key>_multiverse_universes.tsv` | Per universe: decisions, n, mean dB, t, p, 95 % CI (the specification-curve numbers; overground on the primary cohort). The 27 universes with spectral PCA off (u01-u27); unchanged | `09_build_tables.py` | R, specification curve |
| `<key>_multiverse_universes_spca.tsv` | The 27 universes with PC1 removed (u28-u54; the twin of uk is u(k + 27), same participants): same columns plus `spca` | `17_spca_multiverse_tables.py` | R, spectral PCA node |
| `<key>_multiverse_universes_54.tsv` | Canonical 54-row table, column `spca` (`off` / `pc1`); the `off` rows are the lines of `<key>_multiverse_universes.tsv` copied as text (drop `spca` to get the old table back exactly) | `17_spca_multiverse_tables.py` | R, 54-universe specification curve |
| `<key>_multiverse_54_summary.txt` | Contrast and t range, universes with p < .05 and with a positive sign (uncorrected) for sPCA off, sPCA on and all 54; variance shares; checks | `17_spca_multiverse_tables.py` | R, spectral PCA node |
| `jacobsen_multiverse_universes_54_full.tsv` | Overground full cohort (n = 18), 54 universes (sPCA off, PC1 removed): the columns of the 54-row table plus `df`, `p_apa` (APA format, `src/apa.py`), `positive`, `p_below_05` (uncorrected) | `17_spca_multiverse_tables.py` | S, spectral PCA node |
| `jacobsen_multiverse_54_full_summary.txt` | Overground full cohort (n = 18): contrast and t range, universes with p < .05 and positive, for sPCA off, PC1 removed and all 54 (uncorrected); checks | `17_spca_multiverse_tables.py` | S, spectral PCA node |
| `<key>_multiverse_variance_shares.tsv` | Variance decomposition (balanced ANOVA) of the universe group mean and group t: four factors (HP, ASR, IC rule, sPCA) and interactions over 54 universes; three factors within each half | `17_spca_multiverse_tables.py` | R, S |
| `<key>_cohorts.json` | Configured, reference and multiverse cohorts (overground also primary and minimal), subject codes and n | `09_build_tables.py` | M2.1, cohorts |
| `<key>_parameters_used.json` | Every resolved `src.config` value for this dataset (paths relative to the repository root) | `09_build_tables.py` | M2, parameters |
| `<key>_spca_reference.txt` | Reference pipeline with and without spectral PCA (PC1 removed, fit 8-40 Hz): headline, no-frontal and narrow ROI and Cz alone, 13-30 and 20-30 Hz; mean, t, p (uncorrected), k/n; PC1 share | `15_spca_reference.py` | S, spectral PCA |
| `<key>_spca_pc1_loading.tsv` | PC1 frequency loading, 8-40 Hz (group mean, min, max) | `15_spca_reference.py` | S, spectral PCA |
| `<key>_zoom_arrays.npz` | Group ROI ERSP panels of the lowest, median and highest universe (cache of the zoom figure) | `13_zoom_universes.py` | R, zoom figure |
| `group_gait_event_anchors_frozen.json` | Frozen group-median gait-event anchors (LTO, LHS, RTO, % of the cycle); a calibration input, never rewritten by a pipeline run | `05_freeze_gait_anchors.py` (by hand) | M2.6, time warping |
| `jacobsen_duplicate_recordings.txt` (overground only) | The three overground cohorts (FULL n = 18, PRIMARY n = 14, MINIMAL n = 16) with their group statistics; PRIMARY t(13) = 2.589 (spectral PCA, PC1 removed, as in the source study) is the headline overground result; without spectral PCA t(13) = 3.506 (`supplementary/sensitivity/spca/results/jacobsen_duplicate_recordings_spca_off.txt`). Group part only | `supplementary/qc/scripts/qc_jacobsen_duplicate_audit.py` | M2.1, R |

**Participant-level parts.** Reports that also list values per participant are written twice
(`src/participant_split.py`): the full report goes to the git-ignored
`archive/participant_level/<key>/` and is not distributed; the copy here keeps every group line and
replaces each per-participant block by one pointer line. The numbers in both copies are the same lines.
Per-participant tables (subject QC, exclusions, QC summary and flags, applied settings, baseline
windows, per-universe-per-subject contrasts) are only in the archive.

**Not here.** Figures: `figures/`. Supplementary analyses: `supplementary/`. The COMET state, the
ICA branch caches and the earlier 40 Hz treadmill run stay in the git-ignored
`results/multiverse/<key>/` (about 120 GB; see `docs/reproducibility.md`).

Notes

- The overground reference was rerun at 0.2 Hz on 2026-10-13/14 (the first run used 1.0 Hz; see
  `docs/decisions.md`).
- Decisions and their reasons: `docs/decisions.md`; cohorts: `docs/cohorts.md`.
