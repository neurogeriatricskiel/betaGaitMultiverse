# Cohorts

Short cohort flow per dataset. The source of truth is, per dataset,
`results/<dataset>/<dataset>_cohorts.json` (subject lists and n), written by
`scripts/09_build_tables.py` from the stored data. The exclusion table (reason, numbers and
source of every exclusion) and the per-subject counts (`<dataset>_exclusions.tsv`,
`<dataset>_subject_qc.tsv`) are participant level: written by the same script to the git-ignored
`archive/participant_level/<dataset>/` and not distributed; their content is summarised below.

## Treadmill (stepup)

| Stage | n | Change |
|---|---|---|
| Raw dataset (`datasets/stepup/d00_raw/`) | 18 | - |
| Configured (`SUBJECTS`) | 18 | - |
| Reference pipeline and statistic (stages 06-08) | 17 | S21 excluded: AutoReject leaves fewer than 20 clean epochs under ASR off |
| Multiverse (`MULTIVERSE_SUBJECTS`) | 15 | also S10 (ICA: 1 of 38 brain ICs) and S2 (AutoReject fails in some branches) |

Gait cycles used (reference, n = 17): 4792 in total, 281.9 per subject
(264-302).

## Overground (jacobsen, OpenNeuro ds003039 version 1.0.2)

| Stage | n | Change |
|---|---|---|
| Downloaded (`datasets/jacobsen/d00_raw/`) | 19 | - |
| Configured (`SUBJECTS`) | 18 | sub-019 excluded: .fdt truncated at the source |
| Reference pipeline, full statistic (stages 06-08) | 18 | duplicates kept |
| Primary cohort (headline statistic, figures, specification curve) | 14 | drops 007 (= 005), 013 (= 009) and both of 006 / 008 (same EEG, different events) |
| Minimal sensitivity cohort | 16 | drops 007 and 013 only |
| Multiverse | 18 computed | reported on the primary cohort (n = 14, `dedup_diffs`) |

Cohort codes: `COHORT_FULL`, `COHORT_PRIMARY`, `COHORT_MINIMAL` in `src/config_jacobsen.py`.
Cohort rule and group statistics: `results/jacobsen/jacobsen_duplicate_recordings.txt` (group part);
the full duplicate and data-quality audit (`supplementary/qc/scripts/qc_jacobsen_duplicate_audit.py`)
is participant level and not distributed.

Gait cycles used: full cohort 3865 in total, 214.7 per subject (103-281);
primary cohort 3197 in total, 228.4 per subject (202-281).

Demographics: the overground `participants.tsv` gives sex, age (19-32 years)
and handedness (all right-handed); the treadmill `participants.tsv` holds only
the participant IDs. The exact duplicate sub-005 / sub-007 is listed with
different ages (21 and 32) despite identical EEG and events, which points to
a labelling error at the source.
