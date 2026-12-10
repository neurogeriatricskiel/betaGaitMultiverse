# Explorer build, recompute and check scripts

Scripts that build `explorer/multiverse_explorer.html` from `explorer/data/` and check it.

- Build: `build_explorer.py` runs `assemble_v2.py` (template in `build.py`, bundles, export) and then `restyle.py`.
- Data: `export.py` writes `data/bundles/<ds>.json` from stored repository files; `run_recompute.py`, `rc_job.py`, `rc_group.py` and `rc_summary.py` recompute the group-level export (needs local branch caches); `rc_positions.py` writes the 2-D channel positions.
- Checks: `check.py` (headless Edge) and `anon.py` (anonymity).
- Helpers: `paths.py`, `run_guarded.py` (memory rule).

More: [explorer/README.md](../README.md).
