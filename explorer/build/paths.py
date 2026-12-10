"""Locations used by the explorer scripts (explorer/build/).

ROOT  repository root
DOCS  explorer/            the published page (multiverse_explorer.html) and README.md
DATA  explorer/data/       group-level inputs of the page: bundles/<ds>.json, export_<ds>.json,
                                ROI_sensitivity_<ds>.tsv, controls.json
WORK  local working folder, not in the repository (env EXPLORER_WORK; default archive/explorer_work/, gitignored): the
      per-participant recompute arrays (recompute/<ds>/iNN/uKK.npz, index_map.json), group arrays
      (recompute/<ds>/group/), logs, checks and screenshots. Needed only to recompute the export.
"""

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "explorer"
DATA = DOCS / "data"
WORK = Path(os.environ.get("EXPLORER_WORK", ROOT / "archive" / "explorer_work"))
RC = WORK / "recompute"
HTML = DOCS / "multiverse_explorer.html"
