# GEDAI gate

Question: can GEDAI (generalized eigenvalue de-artifacting) be a preprocessing node in the
treadmill multiverse without removing the beta activity the analysis measures?

`qc_gedai_gate.py` fits GEDAI on the gate participants (`GEDAI_GATE_SUBJECTS` in `src/config.py`)
and measures the share of Cz-ROI 13-30 Hz power it removes. Gating measure: walking segment
without its first 20 s, Welch average median, GEDAI fitted on the whole recording, broadband
multiplier 3, mean over the gate participants; limit 15 % (our criterion). Sensitivity rows
(separate fit, multiplier 6, mean Welch, standing segment) are reported but do not gate. The
result decides that GEDAI is not a node (`docs/decisions.md`).

| Output | Contents |
|---|---|
| `results/stepup_gedai_gate_check.txt` | Gate result with every row (column `role`: primary, sensitivity, superseded), gedai version and the hash of `src/nodes/gedai_node.py`. Group part |
| `results/stepup_gedai_gate.png` | Power removed per participant and measure |
| `archive/participant_level/stepup/stepup_gedai_gate.tsv` | One row per participant and measure (participant level only) |

Run (needs the `gedai` extra; about 60 min per participant):

```
python supplementary/gedai/qc_gedai_gate.py [all]
```
