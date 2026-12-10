# Frontal components

Question: what activity is locked to heel strike at frontal (Fpz) and central (Cz) sites, and does
the ROI contrast follow that frontal activity across the multiverse?

| Script | Output (`results/`) | Contents |
|---|---|---|
| `qc_heelstrike_locked.py` (about 2 min per dataset) | `<ds>_heelstrike_locked.txt`, `.png` | Heel-strike-locked 1-40 Hz average at Fpz and Cz, before and after ICA; peak-to-peak amplitudes |
| `qc_multiverse_frontal.py <ds> [n_workers]` (treadmill about 40 min, overground longer) | `<ds>_multiverse_frontal.txt`, `.tsv` | Per universe, from the ICA-corrected branch caches: heel-strike-locked Fpz and Cz peak-to-peak, ROI contrast with the stored ROI, without Fp*/AF* and for the five channels nearest Cz, next to the stored contrast; correlation of each deflection with the stored contrast across universes and within each ASR mode |

Universes share participants, so the correlations across universes are descriptive only.
`qc_multiverse_frontal.py` needs the git-ignored branch caches in `results/multiverse/<ds>/branches/`.
Select the dataset of `qc_heelstrike_locked.py` with `BETAGAIT_DATASET=<stepup|jacobsen>`.
Manuscript: Discussion (movement artefact).
