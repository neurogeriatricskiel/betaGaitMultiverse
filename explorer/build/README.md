# Explorer build, recompute and check scripts

Scripts that build `explorer/multiverse_explorer.html` from `explorer/data/` and check it.

- Build: `build_explorer.py` runs `assemble_v2.py` (template in `build.py`, bundles, export), `restyle.py` and then
  `spca.py` (spectral PCA control, universes 28-54; adds a `DATA_SPCA` line and leaves the `DATA` line unchanged; overground reference card with spectral PCA and the overground default view, universe 36).
- Data: `export.py` writes `data/bundles/<ds>.json` from stored repository files; `run_recompute.py`, `rc_job.py`, `rc_group.py` and `rc_summary.py` recompute the group-level export (needs local branch caches); `rc_positions.py` writes the 2-D channel positions; `rc_spca.py` writes the sPCA-on export from the same local arrays plus the fresh arrays of `scripts/16_run_spca_multiverse.py`.
- Checks: `check.py` (headless Edge; with `REF_HTML` set it compares the DATA line with an earlier page: all numbers
  identical, maximum difference printed, changed text fields listed) and `anon.py` (anonymity).
- Helpers: `paths.py`, `run_guarded.py` (memory rule).

More: [explorer/README.md](../README.md).
