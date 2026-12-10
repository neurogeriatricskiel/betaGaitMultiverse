# Supplementary analyses

One folder per question. Each script states its purpose, inputs, outputs, manuscript section and
run time in its docstring; each folder README lists the outputs. Numbers are read from the output
files, not from these READMEs.

| Folder | Question |
|---|---|
| `qc/` | Do the saved data match the configuration; what did ICA keep; which overground recordings are duplicates; does the treadmill STAND/CS join matter; can the specification curve be recomputed from per-participant values? Also the step-by-step treadmill QC notebooks |
| `gedai/` | Why GEDAI is not a multiverse node (the gate check) |
| `sensitivity/averaging_order/` | Does the absolute ERSP level depend on the averaging order; the overground gait power modulation (GPM) figure and beta sub-bands |
| `sensitivity/roi_definition/` | Does the double stance - swing contrast depend on the ROI or on frontal channels? |
| `sensitivity/frontal_components/` | What is locked to heel strike at Fpz and Cz, and does the contrast follow frontal activity across universes? |
| `sensitivity/lowpass40/` | Does a 40 Hz instead of 60 Hz low-pass change the treadmill multiverse? |
| `sensitivity/warp/` | Does the overground contrast depend on the time-warp anchors? |
| `legacy_per_cycle/` | Group results of the superseded per-cycle TFR pipeline (kept for comparison) |

Run every script from the repository root, for example

```
BETAGAIT_DATASET=stepup python supplementary/qc/scripts/qc_applied_settings.py
```

Scripts that also list values per participant write the full report to the git-ignored
`archive/participant_level/<dataset>/` and a group copy here (see `results/README.md`,
"Participant-level parts"). Tables with one row per participant are only written to the archive.
