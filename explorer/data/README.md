# Explorer data (group level only)

The data the explorer page is built from. Group-level values only; no per-participant values.

| File | Contents | Written by |
|---|---|---|
| `bundles/<ds>.json` | Universe table, three zoom maps, reference lines | `build/export.py` |
| `export_<ds>.json` | Cz ERSP and GPM per universe, per-channel band DS - swing and *t*, channel names and 2-D positions | `build/rc_summary.py` |
| `ROI_sensitivity_<ds>.tsv` | ROI-variant mean, *t*, *p* per universe | `build/rc_summary.py` |
| `controls.json` | Recompute controls | `build/rc_summary.py` |
| `export_spca_<ds>.json` | The same for the 27 universes with spectral PCA on (universes 28-54) | `build/rc_spca.py` |
| `ROI_sensitivity_spca_<ds>.tsv` | ROI-variant mean, *t*, *p* per sPCA-on universe | `build/rc_spca.py` |
| `controls_spca.json` | Controls of the sPCA-on export (sPCA-off code path reproduces `export_<ds>.json`; headline equals the stored sPCA-on table) | `build/rc_spca.py` |

More: [explorer/README.md](../README.md).
