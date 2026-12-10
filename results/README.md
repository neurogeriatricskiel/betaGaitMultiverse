# Results

Group-level results of the main analyses, one folder per dataset: `stepup/` (treadmill) and
`jacobsen/` (overground). Every file is written by a script in `scripts/`; numbers are not edited by
hand. Manuscript sections: M = Methods, R = Results, S = Supplement.

| File (per dataset `<key>`) | Contents | Written by | Used in |
|---|---|---|---|
| `<key>_betaphase_stats.txt` | Reference statistic, double stance vs swing beta (Cz ROI, 13-30 Hz, dB): treadmill t(16) = 5.096, n = 17; overground full cohort t(17) = 3.958, n = 18 (the primary overground statistic is in `jacobsen_duplicate_recordings.txt`). Group part only (see below) | `08_betaphase_stats.py` | R, reference statistic |
| `<key>_multiverse_universes.tsv` | Per universe: decisions, n, mean dB, t, p, 95 % CI (the specification-curve numbers; overground on the primary cohort) | `09_build_tables.py` | R, specification curve |
| `<key>_cohorts.json` | Configured, reference and multiverse cohorts (overground also primary and minimal), subject codes and n | `09_build_tables.py` | M2.1, cohorts |
| `<key>_parameters_used.json` | Every resolved `src.config` value for this dataset (paths relative to the repository root) | `09_build_tables.py` | M2, parameters |
| `<key>_zoom_arrays.npz` | Group ROI ERSP panels of the lowest, median and highest universe (cache of the zoom figure) | `13_zoom_universes.py` | R, zoom figure |
| `group_gait_event_anchors_frozen.json` | Frozen group-median gait-event anchors (LTO, LHS, RTO, % of the cycle); a calibration input, never rewritten by a pipeline run | `05_freeze_gait_anchors.py` (by hand) | M2.6, time warping |
| `jacobsen_duplicate_recordings.txt` (overground only) | The three overground cohorts (FULL n = 18, PRIMARY n = 14, MINIMAL n = 16) with their group statistics; PRIMARY t(13) = 3.506 is the headline overground result. Group part only | `supplementary/qc/scripts/qc_jacobsen_duplicate_audit.py` | M2.1, R |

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
