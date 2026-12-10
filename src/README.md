# src

The analysis library. Scripts import from here; no module writes results on import.

- **Configuration:** `config.py` holds every shared parameter, grouped by Methods section, and
  every output folder (`DIR_*`); `config_stepup.py` and `config_jacobsen.py` hold the
  per-dataset settings (participants, filters, ASR, events; overground cohort codes). The dataset
  is chosen with `BETAGAIT_DATASET` before the first import. `python -m src.config` prints both
  datasets side by side; `python -m src.config --markdown` writes `docs/parameters.md`.
- **Folders:** `paths.py` (per-dataset data folders), `participant_split.py` (reports written
  as a full participant-level copy in the archive and a group copy in the repository).
- **Nodes:** `nodes/asr_node.py` (ASR decision node), `nodes/gedai_node.py` (GEDAI node; evaluated,
  not used).

The root `README.md` ("Modules in src/") lists every module with its purpose and the scripts
that use it.
