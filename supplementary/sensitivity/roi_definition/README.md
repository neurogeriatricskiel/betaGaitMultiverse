# ROI definition

Question: does the double stance - swing contrast depend on how the Cz ROI is defined, and how
much do frontal channels (Fp*, AF*) contribute?

| Script | Output (`results/`) | Contents |
|---|---|---|
| `qc_roi_channel_sensitivity.py` (< 1 min per dataset) | `<ds>_roi_channel_sensitivity.txt` | ROI weight of Fp*/AF*; per-channel contrast and contribution to the ROI contrast; reference statistic without Fp*/AF*, without frontal and lateral channels, and for a narrow 5-channel ROI |
| | `<ds>_channel_contrast.tsv` | Per channel: weight, distance to Cz, mean contrast, t, p, contribution |
| | `<ds>_roi_sensitivity.tsv` | Statistic per ROI variant |
| | `<ds>_contrast_topography.png`, `<ds>_freq_profile_fpz_cz.png` | Contrast topography; ERSP by frequency at Fpz and Cz |
| `plot_roi_filter_topo.py` | `<ds>_roi_filter_topo.png` | ROI filter weights on the scalp |

Overground outputs use the overground reference with spectral PCA (PC1 removed, fit 8-40 Hz per
participant); the versions without it are in `../spca/results/` (`*_spca_off.*`, written with
`BETAGAIT_REFERENCE_SPCA=off`). The ROI-filter weight figures do not depend on it.
Select the dataset with `BETAGAIT_DATASET=<stepup|jacobsen>`. Manuscript: Supplement (ROI
sensitivity), Discussion (frontal channels). The explorer's ROI panel reads `<ds>_roi_sensitivity.tsv`
through `explorer/data/ROI_sensitivity_<ds>.tsv`.
