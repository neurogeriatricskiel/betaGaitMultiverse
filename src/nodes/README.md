# Decision nodes

Preprocessing steps that are decision nodes of the multiverse.

- `asr_node.py`: ASR (Artifact Subspace Reconstruction) node.
- `spca_node.py`: spectral PCA node (post-TFR; levels "off" and "PC1 removed"); fit grid 8-40 Hz, one fit per participant.
- `gedai_node.py`: GEDAI node; evaluated by `supplementary/gedai/qc_gedai_gate.py` and not used as a node.

More: [src/README.md](../README.md).
