## Docs check: origin of the overground reference IC rule (no changes made)

*Record of the check as made. The code and docstrings quoted below were reworded afterwards to state the
provenance (P(eye) > 0.9 as in Jacobsen et al. 2022; muscle criterion of undocumented origin); the rule itself is
unchanged. Current wording: `src/ica_utils.py` (`select_ics_jacobsen_paper_rule`) and `docs/decisions.md`.*

### What our code and docs say

- **Code.** `src/ica_utils.py:212-216`, function `select_ics_jacobsen_paper_rule`:
  > "Select ICs to exclude with Jacobsen et al.'s paper-exact ICLabel rule. Exclude a component if P(eye) > 0.9 OR P(muscle) > 0.9."

  The implementation is at `src/ica_utils.py:237-239`.
- **Where it is wired in.**
  - `scripts/02_raw2ica.py:49-50`:
    > "Overground only: the source study's ICLabel rule, P(eye) > 0.9 or P(muscle) > 0.9 (the same operation as the multiverse "liberal" rule)."
  - `scripts/03_ica2clean.py:34` applies it for jacobsen.
- **Introduced in** commit `14cf6f5` (2026-08-11, "Refactor ICA artifact rejection..."). The commit message says:
  > "artifact rejection based on paper criteria (P(eye) > 0.9 OR P(muscle) > 0.9)"

  The original docstring called it "Jacobsen et al.'s own paper-exact ICLabel artifact-rejection rule".
- **docs/decisions.md:31-33**, under "Matching the source study without change":
  > "ICLabel rule P(eye) > 0.9 or P(muscle) > 0.9"
- **docs/decisions.md:70:**
  > "its eye/muscle rule is the multiverse "liberal" rule"
- **docs/parameters.md:24:**
  > "eye/muscle P > 0.9 (= liberal)"

### What the source papers say (from our own literature extraction)

- **Jacobsen et al. (2022)**, row "Mobile electroencephalography captures differences of walking over even and uneven terrain..." in `docs/literature/decision_nodes_literature.csv`:
  > "Afterward, all ICs were automatically classified using IClabel (72) (version 1.3), and components exceeding a 90% probability of representing eye movement or blinking artifacts were rejected."

  The extracted threshold field reads "reject IC if P(eye movement or blinking) > 0.9". `docs/literature/defensible_nodes_literature.md:34` agrees: "Jacobsen et al. (2022) uses the same 90% eye/blink criterion".
- **Jacobsen et al. (2020)**, "A walk in the park?", the same dataset's earlier paper (same csv):
  > "reject IC if P(eye, muscle, heart, line noise, channel noise) > 0.9"

### Verdict

- **Eye part:** supported by the 2022 paper's text.
- **Muscle part (P(muscle) > 0.9):** not in the 2022 paper's text as recorded in our own extraction. In 2022, muscle is handled by sPCA, which our overground reference applies since 2026-12-12 (after the ICLabel rule; `docs/decisions.md`).
  - Our code and docs give no source for the muscle clause beyond the label "paper-exact".
  - The authors' code (`gaitEEG_task_terrain`) is not on this machine, so it cannot be checked whether their code adds muscle.
  - Other parameters in `src/config_jacobsen.py` quote the authors' MATLAB variable names, `ICA_bandpass_fmin` (`:123`) and `gait_event_newLat` (`:135`). So their code was read for some settings, but nothing in our repo ties the IC rule to it.
  - The 2020 paper does reject muscle, together with heart, line noise and channel noise.
- **Conclusion:** the rule as implemented is the 2022 eye criterion plus a muscle criterion of undocumented origin. Calling it "paper-exact" is not supported by the 2022 text.
