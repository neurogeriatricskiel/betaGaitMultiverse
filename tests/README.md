# Tests

```
python -m pytest
```

Most tests use synthetic data or the stored group results and need nothing else. Tests that
need the data folders (`datasets/`) or the multiverse caches skip when those are absent.

| File | Tests | What it checks |
|---|---|---|
| `test_apa.py` | 6 | APA number formatting (`src/apa.py`) |
| `test_caption_numbers.py` | 5 | Numbers in the figure captions (`figures/README.md`) agree with the stored tables (channel contrast with and without spectral PCA; overground ROI sensitivity with and without spectral PCA and the variant table; the 54-universe specification curves vs the 54-row tables); GPM sPCA colour scale and per-panel clipping vs `GPM_SPCA_VLIM`; the overground full-cohort (n = 18) table vs its summary and `docs/decisions.md` |
| `test_cohorts.py` | 3 | Overground cohort codes in `src/config_jacobsen.py` agree with the duplicate-recording report |
| `test_config.py` | 10 | Manuscript parameters (Methods) as resolved by `src.config`, both datasets |
| `test_continuous_tfr.py` | 6 | Continuous-segment TFR on synthetic data; the per-cycle path reproduces the stored arrays on real data |
| `test_ersp.py` | 4 | Time warp, phase masks and the double stance - swing contrast |
| `test_gait_cycles.py` | 3 | Gait events from a synthetic BIDS events table |
| `test_gedai_gate.py` | 3 | The GEDAI gate uses only the primary rows |
| `test_paths.py` | 2 | Per-dataset folders resolve and do not collide |
| `test_raw2ica_filter.py` | 1 | `02_raw2ica.py` passes the configured band-pass to the filter |
| `test_readme_scripts.py` | 1 | Every script in `scripts/` appears in a README table |
| `test_repo_structure.py` | 6 | Participant-level files are not distributed; split reports carry only their group part; `archive/` and `datasets/` are ignored; no names of unrelated code bases; every script path named in the documentation exists |
| `test_spca_source_equivalence.py` | 3 | The spectral PCA node equals a line-by-line port of the source study's `specPCAdenoising.m` (random data; externally fitted decomposition; a stored overground participant, needs `datasets/`), tolerance 1e-12 dB |
| `test_spca_node.py` | 7 | Spectral PCA node: identity with nothing removed, idempotent projection that removes exactly PC1, determinism and sign invariance, levels and fit grid; reproduces the earlier stored reference numbers (needs `datasets/`) |
| `test_script_smoke.py` | 1 per script | Every script imports, and every input it names exists (about 3 min; data inputs skip when `datasets/` is absent) |

Style: `ruff check .` and `ruff format --check .` (rules E, F, I, B, UP, N, D; settings in
`pyproject.toml`).
