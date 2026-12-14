# Reproducibility

## What is distributed

- **Code:** `src/`, `scripts/`, `supplementary/` (scripts), `explorer/build/`, `tests/`.
- **Group results:** `results/<ds>/` (reference statistic, per-universe table, cohorts, parameters
  used, zoom-figure cache, frozen gait-event anchors), `figures/`, the group outputs in
  `supplementary/*/results/`, and the explorer page with its group-level data (`explorer/`;
  [interactive multiverse explorer (opens in the browser)](https://neurogeriatricskiel.github.io/betaGaitMultiverse/explorer/multiverse_explorer.html),
  [source file](../explorer/multiverse_explorer.html)).
- **Configuration and environment:** `src/config*.py`, `docs/parameters.md` (generated),
  `pyproject.toml`, `uv.lock`, `docs/environment_used.txt`.

## What is not distributed

| What | Where (local) | Why | How to get it |
|---|---|---|---|
| Overground raw data | `datasets/jacobsen/d00_raw/` | Distributed by OpenNeuro | `scripts/00_download_openneuro_dataset.py` (ds003039, version 1.0.2) |
| Treadmill raw data | `datasets/stepup/d00_raw/` | The StepuP dataset is not publicly available; it will be released once the project is completed | - |
| Preprocessed data, gait segments, ERSP arrays, per-participant QC records | `datasets/<ds>/d00_qc` … `d05_ersp` | Per participant; large | Stages 01-06 |
| Multiverse state and branch caches | `results/multiverse/<ds>/comet/`, `branches/` | About 24 GB treadmill and 96 GB overground | Stages 10-11 |
| Earlier 40 Hz treadmill multiverse | `results/multiverse/stepup_40hz_archive/` | Superseded run, kept for the low-pass supplement | Not regenerated |
| Per-participant tables and the full versions of split reports | `archive/participant_level/<ds>/` | Participant level | The scripts write them there |

The data folders and the archive are git-ignored, and `tests/test_repo_structure.py` checks that
no participant-level file is distributed.

## What can be rerun with which inputs

| Inputs available | What can be rerun |
|---|---|
| This repository only | Tests, the Sankey figure (`14`), the explorer page (`explorer/build/build_explorer.py`), `docs/parameters.md` |
| + the multiverse results files (`comet/results/`) | Specification curves (`12`), the 40 Hz comparison (also needs the 40 Hz run), per-universe-per-participant contrasts |
| + the branch caches | Zoom figures (`13`; the stored `results/<ds>/<ds>_zoom_arrays.npz` replots without them), frontal components across universes, the explorer recompute |
| + `datasets/<ds>/` | Every stage (stage 09 reads the per-participant QC records and the multiverse results) and every supplementary analysis (`qc_jacobsen_duplicate_audit.py` also reads the OpenNeuro listing) |

## Checks that the results are reproducible

- **Determinism:** AutoReject and ICA use `RANDOM_STATE = 42`; the gait-event anchors are frozen
  (`results/<ds>/group_gait_event_anchors_frozen.json`) or fixed in the configuration. Rerunning
  stages 01-06 for one participant reproduced the stored outputs bit for bit; stage 06 in an
  environment built from `uv.lock` gave bit-identical ERSP arrays (2026-10-16).
- **Restructure (2026-12):** every file moved to its new folder was hash-identical after the move.
  Regenerating the tables, figures and QC reports from the stored data and caches gave identical
  bytes for every numeric output, apart from changes listed with their reason in the restructure
  record (path strings in the parameter files, figure metadata, and one QC report that had quoted
  an outdated statistic).
- **Explorer:** rebuilding the page from `explorer/data/` is byte-identical; its displayed numbers
  match the stored tables (`explorer/README.md`).
- **Spectral PCA in the overground reference (2026-12-12):** the node equals the source study's
  `specPCAdenoising.m` within 1.9e-14 dB (`tests/test_spca_source_equivalence.py`). The overground
  reference outputs are regenerated with it; rerunning the same scripts with
  `BETAGAIT_REFERENCE_SPCA=off` writes the `*_spca_off.*` copies in
  `supplementary/sensitivity/spca/results/`, byte-identical to the earlier reference outputs.
  All treadmill outputs were hash-identical after the change.
- **Scripts:** `tests/test_script_smoke.py` imports every script and resolves every input it names.

## Environment

Python 3.13 with the pins in `pyproject.toml` (see the root README, Install). Runtimes and memory
notes are in the root README ("Runtimes") and in each script's docstring.
