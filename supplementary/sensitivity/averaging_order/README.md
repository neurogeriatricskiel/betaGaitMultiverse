# Averaging order

Question: does the absolute beta ERSP level (how negative the walking ERD is) depend on whether
cycles are averaged in dB (our order) or in power before the dB conversion (the source study's
order)? The double stance - swing contrast is computed under both orders. "Source" in the outputs
means the source study's averaging order applied to our data; no value is taken from the source
paper.

| Script | Output (`results/`) | Contents |
|---|---|---|
| `qc_averaging_order.py [jacobsen\|stepup]` (about 25 min per dataset) | `<ds>_ersp_averaging_order.txt` (group part); overground also `jacobsen_gpm_averaging_order.txt`, `.npz`, `.png` | Group-map range, mean, % negative and maximum per order; number of participants whose mean beta ERSP changes sign; contrast t per order. Overground: group GPM of our data under both orders (pixel correlation, amplitude ratio); the figure is redrawn from the stored `.npz` with `qc_averaging_order.py jacobsen --replot` |
| `qc_log_averaging_bias.py` (overground; about 10 min) | `jacobsen_log_averaging_bias.txt` | Stationary noise (white and 1/f, 20 seeds) through the pipeline's baseline and per-cycle steps: the log-averaging bias expected under each order |
| `qc_gpm_band_check.py` (overground; < 1 min) | `jacobsen_gpm_band_check.txt` | GPM peak, trough and double stance - swing in beta sub-bands (ROI and Cz); paired t per band |
| `plot_gpm_supplement.py` (overground) | `jacobsen_gpm_gait.png` | Overground gait power modulation figure, with spectral PCA as the overground reference (8-40 Hz); without it: `../spca/results/jacobsen_gpm_gait_spca_off.png` |

The per-participant lines of the averaging-order reports are in `archive/participant_level/<ds>/`.
Manuscript: Discussion (absolute ERD level, comparison with the source study).
