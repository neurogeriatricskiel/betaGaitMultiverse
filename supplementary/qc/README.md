# Quality control

Scripts in `scripts/`, group outputs in `results/`, notebooks in `notebooks/`. Manuscript
sections: M = Methods, R = Results, S = Supplement, D = Discussion.

## Scripts and outputs

| Script | Contents | Output | Used in |
|---|---|---|---|
| `qc_applied_settings.py` | Per participant and setting: configured vs applied high-pass, low-pass, sampling rate, 50 Hz notch, ASR, ICA method, variance and fit-data high-pass (`ica.info["highpass"]`), match flag | `archive/participant_level/<ds>/<ds>_applied_settings.tsv` (participant level only) | M2.3-2.4 |
| `qc_baseline_window.py` | Per participant: standing and walking recording lengths and the baseline window used | `archive/participant_level/<ds>/<ds>_baseline_window.tsv` (participant level only) | M2.5 |
| `qc_ica_audit.py` | ICLabel recomputed from the saved ICA and compared with the saved exclusions; removed components by class; retained components with P(eye) or P(muscle) > 0.3; Fpz 13-30 Hz walking variance kept after ICA; reference statistic without the flagged participant | `results/<ds>_ica_audit.txt` (group part) | D, frontal channels and ICA |
| `qc_jacobsen_duplicate_audit.py` | Overground only. Duplicate recordings and the three cohorts (FULL, PRIMARY, MINIMAL) with their statistics; file hashes, S3 ETag check, load integrity and EEGLAB metadata (Checks 1-4). Downloads file metadata from OpenNeuro | group statistics: `results/jacobsen/jacobsen_duplicate_recordings.txt`; full audit and data-quality audit: participant level | M2.1, R |
| `qc_join_transient.py` | Treadmill only. STAND/CS join (files concatenated before the high-pass): variance near the join, cycles near walking onset, contrast without the first 20 s of walking, bad channels with the join masked, join epochs among the ICA-fit epochs | `results/stepup_join_transient.txt` (group part); per-participant table participant level | M2.3 |
| `qc_universe_subject_contrasts.py` | One row per universe and participant: decisions, beta difference (dB), cohort flags. Recomputing n, mean, t, p and CI from it reproduces the specification curve | `archive/participant_level/<ds>/<ds>_universe_subject_contrasts.tsv` (participant level only) | R, specification curve |

The cohort codes (FULL, PRIMARY, MINIMAL) are in `src/config_jacobsen.py`; `tests/test_cohorts.py`
checks them against the duplicate report.

## Notebooks

| Notebook | Contents |
|---|---|
| `notebooks/qc_step_by_step_treadmill.ipynb` | Treadmill preprocessing step by step for one participant: raw, filters, bad channels, ASR, ICA, cycles, ERSP |
| `notebooks/qc_step_by_step_treadmill_frontal.ipynb` | Frontal channels in the treadmill data: Fpz vs Cz before and after ICA, heel-strike-locked averages, ROI weights |

The notebooks read `datasets/stepup/` (not distributed). They show single-participant examples
(S7; S14 and S7 in the frontal notebook); tables over all participants are printed as group
summaries, and their per-participant versions are written to `archive/participant_level/stepup/`.
Rerun them with `jupyter nbconvert --to notebook --execute --inplace <notebook>`; the frontal
notebook also needs local diagnostic caches (`results/diag_treadmill_qc/part_e/`) that are not
distributed, so its stored outputs come from the original run.

## Notes

- Bad channels interpolated per participant are printed by `02_raw2ica.py` but not stored
  ("not recorded" in the subject QC table).
- Decisions and their reasons: `docs/decisions.md`; cohorts: `docs/cohorts.md`.
