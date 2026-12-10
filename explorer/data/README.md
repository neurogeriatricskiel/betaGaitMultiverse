# Explorer data (group level only)

The data the explorer page is built from. Group-level values only; no per-participant values.

| File | Contents | Written by |
|---|---|---|
| `bundles/<ds>.json` | Universe table, three zoom maps, reference lines | `build/export.py` |
| `export_<ds>.json` | Cz ERSP and GPM per universe, per-channel band DS - swing and *t*, channel names and 2-D positions | `build/rc_summary.py` |
| `ROI_sensitivity_<ds>.tsv` | ROI-variant mean, *t*, *p* per universe | `build/rc_summary.py` |
| `controls.json` | Recompute controls | `build/rc_summary.py` |

More: [explorer/README.md](../README.md).
