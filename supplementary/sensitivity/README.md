# Sensitivity analyses

Each folder asks whether a result depends on one analysis choice. Scripts sit in the folder,
outputs in its `results/`.

| Folder | Choice tested |
|---|---|
| `averaging_order/` | Averaging order of the ERSP (per cycle in dB, then mean; or mean power, then dB) and its effect on the absolute ERD level; overground GPM figure and beta sub-bands |
| `roi_definition/` | ROI: weights, frontal channels, narrower ROIs, per-channel contrasts |
| `frontal_components/` | Heel-strike-locked activity at Fpz and Cz, and frontal deflections across universes |
| `lowpass40/` | Treadmill raw low-pass 40 Hz vs 60 Hz |
| `warp/` | Overground time-warp anchors |
| `spca/` | Spectral PCA: removing the first spectral principal component (PC1); specificity controls; overground reference outputs without spectral PCA (`*_spca_off.*`) |
