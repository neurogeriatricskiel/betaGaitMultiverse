# Overground warp anchors

Question: does the overground double stance - swing contrast depend on the time-warp anchors?
Jacobsen et al. (2022) resample each cycle linearly from heel strike to heel strike; the fixed
18 / 50 / 68 % anchors of our overground reference are our choice (`docs/decisions.md`).

`results/warp_sensitivity.tsv`: per cohort (primary, full) and warp variant (a: fixed 18 / 50 / 68 %;
b: group-mean anchors; c: per-participant anchors; d: linear heel strike to heel strike) the n,
mean contrast (dB), t, p, number of participants with a positive contrast and the difference to
variant a. Contrast: linear Cz ROI, 13-30 Hz, mean of per-cycle dB, easy condition.

The table was written by a one-off script that is kept in the local archive and not distributed;
the per-participant table is participant level (`archive/participant_level/jacobsen/`).
