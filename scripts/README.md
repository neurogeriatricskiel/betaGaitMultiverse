# Scripts

The analysis is run by numbered stage scripts, in number order, from the repository root. Each
script states its purpose, inputs, outputs, manuscript section and run time in its docstring. The
root `README.md` ("How the scripts and data fit together") has the full table of what each
script reads and writes.

| Stages | Scripts | Notes |
|---|---|---|
| 00 | `00_download_openneuro_dataset.py` | Overground raw data from OpenNeuro (network) |
| 01-04, 06 | `01_prep_gaitevents.py`, `02_raw2ica.py`, `03_ica2clean.py`, `04_clean2gaitcycles.py`, `06_gaitcycles2tfr.py` | Per participant; accept one participant ID; finished participants are skipped on rerun |
| 05 | `05_freeze_gait_anchors.py` | Run by hand once; writes the frozen anchors to `results/<ds>/` |
| 07-09 | `07_plot_betagait.py`, `08_betaphase_stats.py`, `09_build_tables.py` | Group figure, reference statistic, tables |
| 10-14 | `10_create_multiverse.py`, `11_run_multiverse.py`, `12_speccurve.py`, `13_zoom_universes.py`, `14_plot_multiverse_sankey.py` | Multiverse (COMET), specification curve, zoom figure, Sankey diagram of the grid |
| 15 | `15_spca_reference.py` | Spectral PCA node on the reference pipelines (tables, GPM and topography figures); overground variant table `jacobsen_reference_spca_sensitivity.tsv` |
| 16 | `16_run_spca_multiverse.py` | Spectral PCA node on all 27 universes (sPCA-on universes 28-54); detached, resumable, memory-guarded driver |
| 17 | `17_spca_multiverse_tables.py` | 54-universe tables (canonical merged table, sPCA-on file), summary, variance shares, 54-universe specification curves; overground full cohort (n = 18) table and summary |
| drivers | `run_reference_pipeline.py`, `run_multiverse.py` | Run 01-04 and 06-08, and 10-12, in order |

Select the dataset with `BETAGAIT_DATASET=<stepup|jacobsen>` (default `stepup`). Stage 05 is not
part of the driver: the anchors are a frozen calibration input. Stage 09 reads the multiverse
results, so run it after 11.

Supplementary analyses are in `supplementary/` (see `supplementary/README.md`).
