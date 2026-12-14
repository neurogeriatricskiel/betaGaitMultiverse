# Multiverse analysis of beta activity during gait

Does beta power (13-30 Hz) differ between double stance and
swing during walking, and does the answer survive defensible changes to EEG
preprocessing? This repository computes the per-subject double-stance - swing
beta contrast in two independent datasets (treadmill and overground walking)
with a fixed reference pipeline per dataset, and repeats it over the same
54-universe multiverse in both (Steegen et al., 2016; Clayson et al., 2021): 27 preprocessing
universes (high-pass x ASR x IC rule), each with spectral PCA off (u01-u27) and with the first
spectral principal component removed after the time-frequency transform (u28-u54; 3 x 3 x 3 x 2).
Statements about "the 27 universes" refer to the sPCA-off half.

Reference pipelines: the overground reference reproduces the source study's
pipeline including its spectral PCA step (first spectral principal component
removed per participant, as in the source study; Jacobsen et al., 2022;
Seeber et al., 2015); the treadmill reference has no spectral PCA
(`SPCA_REFERENCE` in `src/config.py`; `docs/decisions.md`).

Main results: treadmill t(16) = 5.10 (n = 17); overground primary cohort
(n = 14 independent recordings) +0.085 dB, t(13) = 2.59, p = .022 with spectral
PCA (13-30 Hz; at 20-30 Hz -0.075 dB, t(13) = -1.57, p = .141), and +0.570 dB,
t(13) = 3.51 without it
(`supplementary/sensitivity/spca/results/jacobsen_reference_spca_sensitivity.tsv`);
27 / 27 universes p < .05 in each dataset with spectral PCA off. With PC1 removed: 6 / 27 universes p < .05 treadmill
(22 / 27 positive), 12 / 27 overground (27 / 27 positive); all 54: 33 / 54 and 39 / 54
(one-sample t-tests, uncorrected). Summaries: `results/<key>/<key>_multiverse_54_summary.txt`.
Overground full cohort (n = 18): 27 / 27 with spectral PCA off, 24 / 27 with PC1 removed
(`results/jacobsen/jacobsen_multiverse_54_full_summary.txt`).

An interactive page shows all 54 universes of both datasets at the group level:
[Interactive multiverse explorer (opens in the browser)](https://neurogeriatricskiel.github.io/betaGaitMultiverse/explorer/multiverse_explorer.html)
([source file](explorer/multiverse_explorer.html); see [`explorer/README.md`](explorer/README.md)).

## Datasets

| Key | Label | Source | Access | Format, events |
|---|---|---|---|---|
| `stepup` | treadmill | StepuP: treadmill walking, separate standing (STAND) and constant-speed walking (CS) recordings; StepuP protocol: van Leeuwen et al. (2026) | not public (see Data access) | BIDS BrainVision; gait events detected from optical motion capture |
| `jacobsen` | overground | Overground walking data of Jacobsen et al. (2022): OpenNeuro [ds003039](https://openneuro.org/datasets/ds003039) version 1.0.2 (Jacobsen et al., 2025, dataset): outdoor walking, steady even-terrain segment | public; `python scripts/00_download_openneuro_dataset.py` | BIDS EEGLAB; gait events from the dataset's events.tsv |

**Data access.** Treadmill: The StepuP dataset is not publicly available. It will be released once the project is completed. This repository contains group-level results only; participant-level files are not distributed. Overground: public OpenNeuro dataset ds003039, version 1.0.2 (Jacobsen et al., 2025), downloaded by `scripts/00_download_openneuro_dataset.py`.

Place the raw data in `datasets/<key>/d00_raw/` (BIDS root). Every later stage
writes to `datasets/<key>/d01_...` to `d05_...` and `d00_qc/`; `datasets/` is
git-ignored. Overground caveats: three duplicate-recording groups at the
source (handled by the primary cohort) and sub-019 truncated at the source;
see `docs/cohorts.md`.

## Install

Python 3.13 and [uv](https://github.com/astral-sh/uv):

```bash
uv venv --python 3.13
.venv\Scripts\activate          # Windows; macOS/Linux: source .venv/bin/activate
uv pip install -e .             # runtime dependencies, exact versions (pyproject.toml)
uv pip install -e ".[dev]"      # + pytest, ruff
uv pip install -e ".[gedai]"    # + gedai, only for supplementary/gedai/qc_gedai_gate.py
```

`uv.lock` records the full resolved environment. `docs/environment_used.txt`
is the `uv pip freeze` of the environment that produced every stored result:
the direct dependencies equal the pins in `pyproject.toml`; some transitive
packages are older than in `uv.lock`. Stage 06 rerun for S1 and sub-001 in an
environment built from `uv.lock` gives bit-identical ERSP arrays (2026-10-16).
`docs/reproducibility.md` lists what can be rerun from this repository alone and what needs the data.

## How to run

The active dataset is set with `BETAGAIT_DATASET=stepup` (default) or
`BETAGAIT_DATASET=jacobsen`. Other environment variables: `BETAGAIT_USE_ASR`
overrides the reference ASR setting (default per dataset: treadmill off,
overground SD 20); `BETAGAIT_DATASETS_DIR` points all data inputs and outputs
to another folder (used to rerun a stage for one subject without touching
`datasets/`).

Scripts are numbered in run order. `05_freeze_gait_anchors.py` is run by hand only
(it asks before overwriting the frozen anchors in `results/<key>/`), so the reference
pipeline driver runs 01-04 and 06-08.

```bash
# 0. Overground raw data
python scripts/00_download_openneuro_dataset.py

# 1. Reference pipeline, per dataset (01-04, 06-08; stages 02-06 accept one subject ID)
BETAGAIT_DATASET=stepup   python scripts/run_reference_pipeline.py
BETAGAIT_DATASET=jacobsen python scripts/run_reference_pipeline.py

# 2. Tables of the main results
BETAGAIT_DATASET=<key> python scripts/09_build_tables.py

# 3. Multiverse, per dataset
BETAGAIT_DATASET=<key> python scripts/run_multiverse.py         # 10-12 (--force restarts)
BETAGAIT_DATASET=<key> python scripts/13_zoom_universes.py
python scripts/14_plot_multiverse_sankey.py                    # design figure, both datasets

# 3b. Spectral PCA node (reference pipelines; sPCA-on half u28-u54; 54-universe tables)
BETAGAIT_DATASET=<key> python scripts/15_spca_reference.py
python scripts/16_run_spca_multiverse.py drive [--reuse-dir DIR]    # heavy; detached, resumable
python scripts/16_run_spca_multiverse.py summarise <key> [--reuse-dir DIR]
python scripts/17_spca_multiverse_tables.py                    # both datasets

# 4. Supplementary analyses (one script per question; see supplementary/README.md)
python supplementary/sensitivity/averaging_order/plot_gpm_supplement.py           # overground only
BETAGAIT_DATASET=<key> python supplementary/sensitivity/roi_definition/plot_roi_filter_topo.py
python supplementary/sensitivity/lowpass40/lowpass40_supplement.py                # treadmill only
BETAGAIT_DATASET=<key> python supplementary/qc/scripts/qc_applied_settings.py
BETAGAIT_DATASET=<key> python supplementary/qc/scripts/qc_baseline_window.py
BETAGAIT_DATASET=<key> python supplementary/qc/scripts/qc_universe_subject_contrasts.py
BETAGAIT_DATASET=<key> python supplementary/qc/scripts/qc_ica_audit.py
python supplementary/qc/scripts/qc_jacobsen_duplicate_audit.py                    # overground cohorts
python supplementary/qc/scripts/qc_join_transient.py                              # treadmill
python supplementary/sensitivity/averaging_order/qc_averaging_order.py [stepup]   # default overground
python supplementary/sensitivity/averaging_order/qc_log_averaging_bias.py
python supplementary/sensitivity/averaging_order/qc_gpm_band_check.py
BETAGAIT_DATASET=<key> python supplementary/sensitivity/roi_definition/qc_roi_channel_sensitivity.py
BETAGAIT_DATASET=<key> python supplementary/sensitivity/frontal_components/qc_heelstrike_locked.py
python supplementary/sensitivity/frontal_components/qc_multiverse_frontal.py <key> [n_workers]
python supplementary/gedai/qc_gedai_gate.py [all]                                 # treadmill; needs the gedai extra
```

**Runtimes** (one Windows workstation): treadmill stage 02 about 5 min per
subject; overground stage 02 1.5-2 h per subject (run `02_raw2ica <subject>`,
one subject per process); stages 03-06 a few minutes per subject; multiverse
about 16 h treadmill, longer overground; `13_zoom_universes` 40-45 min per dataset on
the first run, seconds afterwards (cached panel arrays);
`qc_averaging_order.py` about 25 min per dataset; `qc_log_averaging_bias.py` about
10 min; `qc_ica_audit.py` about 15 s per treadmill and 1 min per overground subject;
`qc_join_transient.py` about 30 min; `16_run_spca_multiverse.py` about 20 s per universe x
participant (891 TFR jobs for both datasets, about 5 h; with stored ERSP arrays reused, the
remaining jobs only); `qc_multiverse_frontal.py` about 40 min treadmill with 4
workers, longer overground; `qc_gedai_gate.py` about 60 min per subject; everything else
under a few minutes.

**Determinism:** AutoReject and ICA use `RANDOM_STATE = 42`; gait-event
anchors are frozen files (treadmill reference and both multiverses) or fixed
values (overground reference, 18 / 50 / 68 %). Rerunning stages 01-06 for one subject reproduces the
stored outputs bit for bit, and regenerating any figure from the stored data
gives a byte-identical PNG. Intermediate `.fif` files are float32 (MNE
default); see `docs/decisions.md`.

## Repository map

Every folder has a README.md.

| Folder | Contents |
|---|---|
| [`scripts/`](scripts/) | Numbered stage scripts 00-14 and the two drivers |
| [`src/`](src/) | Analysis code imported by the scripts; [`src/config.py`](src/config.py) holds every parameter and path; [`nodes/`](src/nodes/) |
| [`figures/`](figures/) | Main-text figures and the multiverse Sankey; the README holds the captions and figure -> script -> data |
| [`results/`](results/) | Group-level results per dataset: [`stepup/`](results/stepup/), [`jacobsen/`](results/jacobsen/) |
| [`supplementary/`](supplementary/) | Supplementary analyses: [`qc/`](supplementary/qc/), [`gedai/`](supplementary/gedai/), [`sensitivity/<topic>/`](supplementary/sensitivity/), [`legacy_per_cycle/`](supplementary/legacy_per_cycle/) |
| [`explorer/`](explorer/) | Interactive multiverse page ([opens in the browser](https://neurogeriatricskiel.github.io/betaGaitMultiverse/explorer/multiverse_explorer.html); [source file](explorer/multiverse_explorer.html)), its group-level [`data/`](explorer/data/) and [`build/`](explorer/build/) scripts |
| [`docs/`](docs/) | Decisions, parameters, cohorts, reproducibility guide, environment, [`literature/`](docs/literature/) |
| [`tests/`](tests/) | pytest |

Local only (git-ignored, not distributed): `datasets/` (raw and processed data),
`results/multiverse/` (COMET state, ICA branch caches, 40 Hz treadmill run) and `archive/`
(participant-level outputs and local records).

Per-participant outputs (one row or line per participant) are written to
`archive/participant_level/<key>/` (`src.config.DIR_PARTICIPANT`), which is git-ignored.
Text reports that mix group and participant lines are written twice
(`src/participant_split.py`): the full report to the archive and a public copy in which each
per-participant block is replaced by one pointer line; every number in the public copy is
copied from the full report.

## How the scripts and data fit together

`DATASET` stands for `stepup` (treadmill) or `jacobsen` (overground) in every
path below.

```mermaid
flowchart TD
    CFG["src/config.py, config_stepup.py,<br/>config_jacobsen.py: all parameters and paths"]:::cfg
    DL["scripts/00_download_openneuro_dataset.py<br/>overground only"]:::script
    RAW[("datasets/DATASET/d00_raw<br/>BIDS EEG, events, electrodes, motion")]:::data
    DL --> RAW
    CFG -.-> REF
    CFG -.-> MV

    subgraph REF["Reference pipeline<br/>scripts/run_reference_pipeline.py"]
        P1["01_prep_gaitevents<br/>gait events"]:::events
        D1[("d01_gaitevents<br/>events.tsv, cycles.tsv")]:::data
        P2["02_raw2ica<br/>preprocessing, AutoReject, ICA fit"]:::eeg
        D2[("d02_prep<br/>concat_raw.fif, preica_clean_epo.fif, ica.fif")]:::data
        P3["03_ica2clean<br/>ICLabel, apply ICA"]:::eeg
        D3[("d03_clean<br/>desc-icaClean_concat_raw.fif, clean-ica.fif")]:::data
        P4["04_clean2gaitcycles<br/>cut gait cycles"]:::analysis
        D4[("d04_gaitepochs<br/>gait_segments.npy, cycles_kept.tsv")]:::data
        P5["06_gaitcycles2tfr<br/>TFR, time warp, ERSP"]:::analysis
        D5[("d05_ersp, d05_roi_topo<br/>ersp_beta, double_stance, swing,<br/>roi_weights .npy")]:::data
        P6["07_plot_betagait<br/>group figure"]:::analysis
        P7["08_betaphase_stats<br/>group statistic"]:::analysis
        P1 --> D1
        P2 --> D2 --> P3 --> D3
        D3 --> P4
        D1 --> P4
        P4 --> D4 --> P5 --> D5
        D3 --> P5
        D5 --> P6
        D5 --> P7
    end
    RAW --> P1
    RAW --> P2

    FZ["scripts/05_freeze_gait_anchors.py<br/>run by hand"]:::analysis
    ANCH[("results/DATASET<br/>group_gait_event_anchors_frozen.json")]:::data
    D4 --> FZ --> ANCH
    ANCH -.->|"treadmill only"| P5
    CFG -.->|"overground: fixed 18 / 50 / 68 %"| P5

    FIG1(["figures<br/>DATASET_betaersp_gait.png"]):::result
    ST(["results/DATASET<br/>DATASET_betaphase_stats.txt"]):::result
    P6 --> FIG1
    P7 --> ST

    subgraph MV["Multiverse<br/>scripts/run_multiverse.py"]
        M1["10_create_multiverse<br/>create 27 universe scripts"]:::mv
        C1[("comet/<br/>scripts/universe_*.py, multiverse_summary.csv,<br/>results/forking_paths.pkl")]:::data
        M2["11_run_multiverse<br/>run the 27 preprocessing universes<br/>src/multiverse_pipeline.py"]:::mv
        BR[("branches/, git-ignored<br/>ICA and preprocessed data<br/>per subject and branch")]:::data
        RES[("comet/results<br/>multiverse_results.pkl")]:::data
        M3["12_speccurve<br/>specification curve"]:::mv
        M1 --> C1 --> M2
        M2 --> BR
        M2 --> RES
        RES --> M3
    end
    RAW --> M2
    D1 --> M2
    ANCH -->|"both datasets"| M2

    FIG2(["figures<br/>DATASET_speccurve.png"]):::result
    M3 --> FIG2
    M4["13_zoom_universes<br/>zoom: lowest, median, highest"]:::mv
    ZA[("results/DATASET<br/>DATASET_zoom_arrays.npz")]:::data
    FIG3(["figures<br/>DATASET_multiverse_zoom.png"]):::result
    RES --> M4
    BR --> M4
    ANCH --> M4
    D1 --> M4
    M4 --> ZA
    M4 --> FIG3
    SK["14_plot_multiverse_sankey<br/>design of the 54 universes"]:::mv
    FIG4(["figures<br/>multiverse_sankey.png / .svg / .pdf"]):::result
    CFG -.-> SK --> FIG4
    S16["16_run_spca_multiverse<br/>spectral PCA on, u28-u54<br/>src/nodes/spca_node.py"]:::mv
    S17["17_spca_multiverse_tables<br/>54-universe tables, variance shares"]:::mv
    FIG5(["figures, results/DATASET<br/>DATASET_speccurve_54.png,<br/>DATASET_multiverse_universes_54.tsv"]):::result
    BR --> S16
    RES --> S16
    S16 --> S17 --> FIG5

    QC0[("datasets/DATASET/d00_qc<br/>per-subject QC json")]:::data
    QCB["scripts/09_build_tables.py"]:::qc
    QCT(["results/DATASET<br/>cohorts, parameters, universes"]):::result
    REF -->|"QC json per stage"| QC0
    QC0 --> QCB --> QCT
    RES --> QCB

    QCX["supplementary/ scripts<br/>QC, GEDAI gate, sensitivity analyses"]:::qc
    QCXO(["supplementary/*/results<br/>group reports, tables, figures"]):::result
    RAW --> QCX
    D3 --> QCX
    D5 --> QCX
    RES --> QCX
    BR --> QCX
    QCX --> QCXO

    classDef cfg fill:#f5f5f0,stroke:#5B7C8D,color:#1B2A33
    classDef script fill:#ffffff,stroke:#5B7C8D,color:#1B2A33
    classDef events fill:#6B4C8A,stroke:#4a3560,color:#ffffff
    classDef eeg fill:#0E5A6B,stroke:#093d49,color:#ffffff
    classDef analysis fill:#27478C,stroke:#1a3163,color:#ffffff
    classDef mv fill:#F2A541,stroke:#b87a1f,color:#1B2A33
    classDef qc fill:#5B7C8D,stroke:#3f5866,color:#ffffff
    classDef data fill:#EAF3F5,stroke:#8FB8C4,color:#1B2A33
    classDef result fill:#E3F1E7,stroke:#3a8a5a,color:#1B2A33
```

Rectangles are scripts, cylinders are data on disk, rounded boxes are results
used in the manuscript. Colours: plum is gait events, teal is EEG
preprocessing, navy is gait-cycle analysis, amber is the multiverse, grey is QC
and configuration. File names in the boxes omit the `sub-<ID>_` prefix.

### Reference pipeline

| # | Script | Reads | Writes | Folder |
|---|---|---|---|---|
| 00 | `00_download_openneuro_dataset.py` | OpenNeuro ds003039 (network) | Overground raw data (BIDS) | `datasets/jacobsen/d00_raw` |
| 01 | `01_prep_gaitevents.py` | Raw gait events: motion capture (treadmill), `events.tsv` (overground) | `events.tsv`, `cycles.tsv` (one row per stride: RHS, LTO, LHS, RTO); gait QC plots (treadmill); `gait_events_qc.json` | `datasets/DATASET/d01_gaitevents`, `d00_qc` |
| 02 | `02_raw2ica.py` | `d00_raw` | `concat_raw.fif` (standing and walking, filtered, bad channels interpolated, ASR as configured, average reference), `preica_clean_epo.fif` (AutoReject epochs), `ica.fif`, montage and IC plots; `preprocessing_qc.json` | `d02_prep`, `d00_qc` |
| 03 | `03_ica2clean.py` | `d02_prep` | Preprocessed data after ICLabel selection and ICA (`desc-icaClean_concat_raw.fif`), `clean-ica.fif`; `ica_qc.json` | `d03_clean`, `d00_qc` |
| 04 | `04_clean2gaitcycles.py` | `d03_clean`, `d01_gaitevents/cycles.tsv` | Gait-cycle segments RHS to RHS (`gait_segments.npy`, `gait_sfreq.npy`), `cycles_kept.tsv`; `gait_epochs_qc.json` | `d04_gaitepochs`, `d00_qc` |
| 05, by hand | `05_freeze_gait_anchors.py` | `d04_gaitepochs/cycles_kept.tsv` | `group_gait_event_anchors_frozen.json` | `results/DATASET` |
| 06 | `06_gaitcycles2tfr.py` | `d04_gaitepochs`, standing segment from `d03_clean`, warp anchors (treadmill: frozen file; overground: fixed 18 / 50 / 68 % from the configuration) | `ersp_beta.npy`, `ersp_double_stance.npy`, `ersp_swing.npy`, `roi_weights.npy`; ROI weight plot; `ersp_qc.json` | `d05_ersp`, `d05_roi_topo`, `d00_qc` |
| 07 | `07_plot_betagait.py` | `d05_ersp`, `d04_gaitepochs/cycles_kept.tsv`, `d03_clean` (channel positions); overground primary cohort; overground with spectral PCA (`SPCA_REFERENCE`) | `DATASET_betaersp_gait.png` | `figures` |
| 08 | `08_betaphase_stats.py` | `d05_ersp` (double stance, swing, ROI weights; overground: full ERSP with spectral PCA) | `DATASET_betaphase_stats.txt` (group part; full report participant level) | `results/DATASET` |
| 09 | `09_build_tables.py` | `d00_qc`, file headers, `multiverse_results.pkl` | Cohorts, parameters used, per-universe statistics (group); subject QC, exclusions, QC flags (participant level) | `results/DATASET`; `archive/participant_level/DATASET` |
| - | `run_reference_pipeline.py` | - | Runs 01-04 and 06-08 in order; finished subjects are skipped on rerun | - |

### Multiverse

| # | Script | Reads | Writes | Folder |
|---|---|---|---|---|
| 10 | `10_create_multiverse.py` | Grid and cohorts in `src/config.py` | 27 `universe_*.py`, `multiverse_summary.csv`, `forking_paths.pkl` | `results/multiverse/DATASET/comet/scripts`, `comet`, `comet/results` (git-ignored) |
| 11 | `11_run_multiverse.py` | Universe scripts, `d00_raw`, `d01_gaitevents/cycles.tsv`, frozen anchors (both datasets) | ICA and preprocessed data per subject and branch; `multiverse_results.pkl` | `results/multiverse/DATASET/branches`, `comet/results` (git-ignored) |
| 12 | `12_speccurve.py` | `multiverse_results.pkl` | `DATASET_speccurve.png` | `figures` |
| 13 | `13_zoom_universes.py` | `multiverse_results.pkl`, branch data, `cycles.tsv`, frozen anchors (both datasets) | `DATASET_multiverse_zoom.png`, `DATASET_zoom_arrays.npz` (replots in seconds) | `figures`, `results/DATASET` |
| 14 | `14_plot_multiverse_sankey.py` | `MULTIVERSE_GRID` in `src/config.py` | `multiverse_sankey.png`, `.svg`, `.pdf` (replaces COMET's default node graph) | `figures` |
| 15 | `15_spca_reference.py` | `d05_ersp` (ERSP, phase maps, ROI weights), `d03_clean` headers, stored ROI tables | `DATASET_spca_reference.txt`, `DATASET_spca_pc1_loading.tsv`; `DATASET_gpm_spca.png`, `DATASET_topo_spca.png`; 8-60 Hz fit table (supplement) | `results/DATASET`, `figures`, `supplementary/sensitivity/spca/results` |
| 16 | `16_run_spca_multiverse.py` | `multiverse_results.pkl`, branch data, `cycles.tsv`, frozen anchors (both datasets); stored multiverse ERSP arrays when reused | sPCA-on universes 28-54 (group tables); flat-direction QC and PC1 share per universe (supplement); per-participant contrasts (participant level); float64 arrays and run log (work folder) | `supplementary/sensitivity/spca/results`; `archive/participant_level/DATASET`; `archive/sPCA` (git-ignored) |
| 17 | `17_spca_multiverse_tables.py` | Stored 27-row tables; per-participant sPCA-off and sPCA-on contrasts (participant level) | `DATASET_multiverse_universes_spca.tsv`, `DATASET_multiverse_universes_54.tsv` (canonical), `DATASET_multiverse_54_summary.txt`, `DATASET_multiverse_variance_shares.tsv`; overground full cohort (n = 18) `jacobsen_multiverse_universes_54_full.tsv`, `jacobsen_multiverse_54_full_summary.txt`; `DATASET_speccurve_54.png` | `results/DATASET`, `figures` |
| - | `run_multiverse.py` | - | Runs 10-12 in order | - |

### Supplementary analyses

Each folder has a README with the question, the script, the outputs and the manuscript section.

| Script | Question it answers | Output folder |
|---|---|---|
| `qc_applied_settings.py` | Do the saved data match the configuration? | `archive/participant_level/DATASET` (per participant) |
| `qc_baseline_window.py` | How long are the standing and walking segments, and which baseline was used? | `archive/participant_level/DATASET` (per participant) |
| `qc_ica_audit.py` | What did ICA keep at Fpz? | `supplementary/qc/results` (group part) |
| `qc_jacobsen_duplicate_audit.py` | Which overground recordings are duplicates? | `results/jacobsen` (group statistics); full audit participant level |
| `qc_join_transient.py` | Does the filter transient at the treadmill STAND/CS join affect the result? | `supplementary/qc/results` (group part) |
| `qc_universe_subject_contrasts.py` | Can the specification curve be recomputed from per-subject values? | `archive/participant_level/DATASET` (per participant) |
| `qc_gedai_gate.py` | Why was GEDAI not used as a node? | `supplementary/gedai/results` |
| `qc_averaging_order.py`, `qc_log_averaging_bias.py` | Does the absolute ERSP level depend on the averaging order? | `supplementary/sensitivity/averaging_order/results` |
| `qc_gpm_band_check.py` | Is the overground GPM effect in all beta sub-bands? | `supplementary/sensitivity/averaging_order/results` |
| `plot_gpm_supplement.py` | Overground gait power modulation figure | `supplementary/sensitivity/averaging_order/results` |
| `qc_roi_channel_sensitivity.py` | Does the contrast depend on the ROI or on frontal channels? | `supplementary/sensitivity/roi_definition/results` |
| `plot_roi_filter_topo.py` | ROI filter weights figure | `supplementary/sensitivity/roi_definition/results` |
| `qc_heelstrike_locked.py`, `qc_multiverse_frontal.py` | What is locked to heel strike, and does the contrast track frontal activity across universes? | `supplementary/sensitivity/frontal_components/results` |
| `lowpass40_supplement.py` | Does a 40 Hz low-pass change the treadmill multiverse? | `supplementary/sensitivity/lowpass40/results` |

`supplementary/sensitivity/warp/` holds the warp-anchor sensitivity table (group part), and
`supplementary/legacy_per_cycle/` the group results of the superseded per-cycle TFR pipeline; see their READMEs.

### Multiverse explorer (see `explorer/README.md`)

| Script | What it does | Output |
|---|---|---|
| `build_explorer.py` (runs `assemble_v2.py`, `restyle.py`; template `build.py`) | Builds the explorer page from the group-level data only | `explorer/multiverse_explorer.html` |
| `export.py` | Group-level bundles from stored results | `explorer/data/bundles/DATASET.json` |
| `run_recompute.py` (runs `rc_job.py`, `rc_group.py`, `rc_positions.py`, `rc_summary.py`) | Recomputes the per-universe Cz ERSP / GPM and channel maps; needs the branch caches (not distributed) | `explorer/data/export_DATASET.json`, `ROI_sensitivity_DATASET.tsv`, `controls.json` |
| `check.py`, `anon.py` | Number, p-format, size and contrast checks (headless Edge); anonymity scan | local checks folder |
| `paths.py`, `run_guarded.py` | Locations; memory-guarded runner | - |

All in `explorer/build/`.

## Modules in src/

| Module | Purpose | Used by |
|---|---|---|
| `config.py` | Every shared parameter, grouped by Methods section, and every output folder (`DIR_*`); `python -m src.config [--markdown]` | all |
| `config_stepup.py`, `config_jacobsen.py` | Per-dataset settings (subjects, filters, ASR, events; overground cohorts) | `config.py` |
| `paths.py` | Per-dataset data folders (`get_dataset_dirs`) | all stages |
| `participant_split.py` | Write a report twice: full (participant level, archive) and public (group lines) | stage 08, QC |
| `resume.py`, `stage_runner.py` | Skip a stage whose outputs are newer than its inputs; subject loop and command line | stages 01-06 |
| `pipeline_steps.py` | Load and annotate raw data, filter, ASR, re-reference, AutoReject, ICA fit and application | stages 02-03, multiverse |
| `preprocessing.py` | Drop channels without valid data | `pipeline_steps.py` |
| `nodes/asr_node.py`, `nodes/gedai_node.py` | ASR decision node; GEDAI node (evaluated, not used) | `pipeline_steps.py` |
| `nodes/spca_node.py` | Spectral PCA node (first spectral principal component removed after the TFR; levels off / PC1 removed) | `supplementary/sensitivity/spca/qc_spca_specificity.py`, `scripts/15_spca_reference.py`, `scripts/16_run_spca_multiverse.py` |
| `ica_utils.py` | ICLabel rules and IC topography plots | stages 02-03, multiverse |
| `applied_settings.py` | Check that the saved files carry the configured settings | 02_raw2ica, `qc_applied_settings.py` |
| `gait_events.py` | Gait events per subject (motion capture or events.tsv) | 01_prep_gaitevents |
| `gait_cycles.py` | Gait-event detection, cycle extraction and gait QC | 01_prep_gaitevents, `gait_events.py` |
| `gait_segments.py` | Cut and save gait-cycle EEG segments | 04_clean2gaitcycles |
| `continuous_tfr.py` | Continuous-segment Morlet TFR (default `TFR_MODE`): walking segment +/- 3 s, cut per cycle; standing baseline | stage 06, multiverse, QC |
| `cycle_tfr.py` | Per-cycle Morlet TFR (`TFR_MODE=per_cycle`), edge crop, event indices, standing segment | stage 06, multiverse, QC |
| `ersp.py` | Warp anchors, time warp, phase windows, beta band | stages 06-08, multiverse |
| `spatial_filter.py` | Linear Cz-ROI weights; topography geometry | stages 06-08, multiverse |
| `reference_ersp.py` | Per-subject reference ERSP: baseline, warp, phase averages, QC | 06_gaitcycles2tfr |
| `reference_stats.py` | Per-subject phase beta values; paired t-test | 08_betaphase_stats, `duplicate_audit.py` |
| `reference_figure.py` | Group ERSP figure | 07_plot_betagait |
| `reference_input.py` | Reference ERSP and phase maps with or without spectral PCA (`SPCA_REFERENCE`); paths of the sPCA-off sensitivity copies | 07, 08, `reference_stats.py`, `roi_diagnostics.py`, `gpm.py`, `duplicate_audit.py`, `qc_roi_channel_sensitivity.py`, `plot_gpm_supplement.py` |
| `gpm.py` | Gait power modulation (cycle mean removed) | plot_gpm_supplement, QC |
| `multiverse_pipeline.py` | One subject through one multiverse branch; cached universe ERSP | universe scripts (10-11), `multiverse_zoom.py` |
| `multiverse_results.py` | Read the combined COMET results; per-universe statistics | 09, 12-13, lowpass40 supplement, QC |
| `spec_curve.py` | Specification-curve figure (optional spectral PCA row group) | 12_speccurve, 17_spca_multiverse_tables, lowpass40_supplement |
| `variance_decomposition.py` | Balanced-ANOVA variance shares over the decision nodes | 17_spca_multiverse_tables |
| `multiverse_zoom.py` | Lowest / median / highest universe figure | 13_zoom_universes |
| `multiverse_frontal.py` | Frontal diagnostics per universe | `qc_multiverse_frontal.py` |
| `qc.py` | Per-subject QC records, QC flags, overground cohort loaders | all stages, QC |
| `qc_tables.py` | Reviewer QC tables of one dataset | `09_build_tables.py` |
| `duplicate_audit.py` | Overground raw-data and duplicate-recording audit | `qc_jacobsen_duplicate_audit.py` |
| `averaging_order.py` | ERSP under our vs the source study's averaging order | `qc_averaging_order.py`, `qc_log_averaging_bias.py` |
| `roi_diagnostics.py` | Channel-level beta contrast, ROI sensitivity variants, ICA back-projection, heel-strike-locked averages | `qc_roi_channel_sensitivity.py`, `qc_ica_audit.py`, `qc_heelstrike_locked.py` |
| `gedai_figure.py` | Supplementary GEDAI gate figure (spectra before / after, % beta removed) | `qc_gedai_gate.py` |
| `roi_figures.py` | Contrast topography, frequency profile and heel-strike plots | the same three QC scripts |
| `plot_style.py` | Shared figure style | all figures |

## Where things are

- **Parameters:** `src/config.py` (shared, grouped by Methods section) and
  `src/config_stepup.py` / `src/config_jacobsen.py`; scripts read everything
  from `src.config`. `python -m src.config` prints both datasets side by side;
  `docs/parameters.md` is generated with `python -m src.config --markdown`.
- **Decisions and reasons, differences from the source study:** `docs/decisions.md`.
- **Figures** (file, script, n, colour range, captions): `figures/README.md`.
- **Results tables and statistics:** `results/README.md`.
- **Supplementary analyses:** `supplementary/README.md` and the README in each subfolder.
- **Cohorts:** `docs/cohorts.md`. Per-subject QC jsons stay in `datasets/<key>/d00_qc/`.
- **Reproducibility:** `docs/reproducibility.md`.

## Tests and style

```bash
python -m pytest            # synthetic data, stored group results, script smoke test; about 4 min
ruff check . && ruff format --check .
```

Ruff rules E, F, I, B, UP, N and D (numpy docstrings) are enabled. `tests/README.md` lists the tests.

## Limitations

- Overground: turns within the outdoor route cannot be detected or excluded;
  the effective number of independent recordings is 14 to 16 (duplicates at
  the source).
- The overground absolute ERD level depends on the averaging order; the
  double-stance - swing contrast does not (`docs/decisions.md`).
- The overground reference's spectral PCA is the source study's algorithm, but
  fitted on single-task even-terrain walking only, 8-40 Hz in 1 Hz steps, on the
  log-then-average ERSP with 101 cycle points (the source pools four walking
  conditions, 2-60 Hz in 2 Hz steps, averages amplitude before the log, 100
  points). The overground inference depends on the fit range (8-60 Hz fit:
  t(13) = 1.70, p = .112).
- Bad channels interpolated per subject are printed but not stored.
- Two treadmill exclusion checks (S21, S2) were run with scripts that were not
  preserved; their outputs are kept and cited in the participant-level exclusions table.
- GEDAI was evaluated on three treadmill participants and not included
  (`docs/decisions.md`). The first gate figure (96.3 %, mean Welch over the
  whole recording) is superseded because a join transient inflated it;
  corrected values (join-free segments, median Welch, whole and separate
  fits) are in `supplementary/gedai/results/stepup_gedai_gate_check.txt`
  (`supplementary/gedai/qc_gedai_gate.py`): primary mean 59.1 % (range 35.8-80.2),
  separate fit 47.2 % (14.9-81.8), both above the 15 % limit. The 15 % limit is
  our own criterion; a beta reduction does not separate artifact from neural
  activity.
- The treadmill STAND and CS recordings are joined before filtering, which
  leaves a transient of up to 4 s at the join (0 s in S15, 1-4 s in the other 16). It does not change the reference
  contrast (t(16) = 5.033, +1.663 dB without cycles in the first 20 s of
  walking; stored t(16) = 5.096, +1.660 dB), but it changes the bad-channel set in 16 / 17 subjects
  (`supplementary/qc/scripts/qc_join_transient.py`, `docs/decisions.md`).

## Open items

- `LICENSE` is a placeholder; `CITATION.cff` has placeholders for title, authors, version, archive DOI and licence.

## References

- Burkhardt, M., & Gießing, C. (2026). The Comet Toolbox: Improving robustness in network neuroscience through multiverse analysis. *Imaging Neuroscience*, *4*, IMAG.a.1122. https://doi.org/10.1162/imag.a.1122
- Chang, C.-Y., Hsu, S.-H., Pion-Tonachini, L., & Jung, T.-P. (2020). Evaluation of Artifact Subspace Reconstruction for automatic artifact components removal in multi-channel EEG recordings. *IEEE Transactions on Biomedical Engineering, 67*(4), 1114-1121.
- Clayson, P. E., Carbine, K. A., Baldwin, S. A., & Larson, M. J. (2021). Methodological reporting behavior, sample sizes, and statistical power in studies of event-related potentials. *Psychophysiology, 58*(2), e13437.
- Delorme, A. (2023). EEG is better left alone. *Scientific Reports, 13*, 2372.
- Grandchamp, R., & Delorme, A. (2011). Single-trial normalization for event-related spectral decomposition reduces sensitivity to noisy trials. *Frontiers in Psychology, 2*, 236.
- Gwin, J. T., Gramann, K., Makeig, S., & Ferris, D. P. (2011). Electrocortical activity is coupled to gait cycle phase during treadmill walking. *NeuroImage, 54*(2), 1289-1296.
- Jacobsen, N. S. J., Blum, S., Scanlon, J. E. M., Witt, K., & Debener, S. (2022). Mobile electroencephalography captures differences of walking over even and uneven terrain but not of single and dual-task gait. *Frontiers in Sports and Active Living*, *4*, 945341. https://doi.org/10.3389/fspor.2022.945341
- Jacobsen, N. S. J., Blum, S., Witt, K., & Debener, S. (2021). A walk in the park? Characterizing gait-related artifacts in mobile EEG recordings. *European Journal of Neuroscience, 54*(12), 8421-8440. https://doi.org/10.1111/ejn.14965 (published online 2020; cited as 2020 in the code comments)
- Jacobsen, N., Blum, S., Witt, K., Debener, S., & Scanlon, J. (2025). *Free walking study* (Version 1.0.2) [Data set]. OpenNeuro. https://doi.org/10.18112/openneuro.ds003039.v1.0.2
- Klug, M., & Gramann, K. (2021). Identifying key factors for improving ICA-based decomposition of EEG data in mobile and stationary experiments. *European Journal of Neuroscience, 54*(12), 8406-8420.
- Mullen, T. R., et al. (2015). Real-time neuroimaging and cognitive monitoring using wearable dry EEG. *IEEE Transactions on Biomedical Engineering, 62*(11), 2553-2567.
- Pion-Tonachini, L., Kreutz-Delgado, K., & Makeig, S. (2019). ICLabel: An automated electroencephalographic independent component classifier, dataset, and feature benchmark. *NeuroImage, 198*, 181-197.
- Seeber, M., Scherer, R., Wagner, J., Solis-Escalante, T., & Müller-Putz, G. R. (2015). High and low gamma EEG oscillations in central sensorimotor areas are conversely modulated during the human gait cycle. *NeuroImage*, *112*, 318-326. https://doi.org/10.1016/j.neuroimage.2015.03.045
- Steegen, S., Tuerlinckx, F., Gelman, A., & Vanpaemel, W. (2016). Increasing transparency through a multiverse analysis. *Perspectives on Psychological Science*, *11*(5), 702–712. https://doi.org/10.1177/1745691616658637
- van Leeuwen, A. M., Welzel, J., D’Ascanio, I., Lang, C., Vinod, V., Görrisen, P., Geritz, J., Hansen, C., Gazit, E., Tov, S. S., Prusak, R., Casadei, I., Contri, A., Tampellini, F., Pellicciari, L., Lopane, G., Buonaura, G. C., Palmerini, L., Zahid, N., . . . van Dieën, J. H. (2026). Steps against the burden of Parkinson's disease (StepuP): Protocol of a randomized controlled trial elucidating the biomechanical and neurophysiological mechanisms of a speed dependent treadmill training intervention. *PLOS ONE*, *21*(6), e0348957. https://doi.org/10.1371/journal.pone.0348957
