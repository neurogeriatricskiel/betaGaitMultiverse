# Analysis decisions

Current decisions and the reason for each, with the date it was made or last
changed. Superseded decisions and their history are in git; this file
describes only what the code and the stored results do now. Parameter values
are in `docs/parameters.md` (generated from `src/config.py`).

## Two datasets, two reference pipelines, one multiverse

- **Treadmill** (StepuP, key `stepup`): reference pipeline built from our
  own defensible choices.
- **Overground** (the overground walking data of Jacobsen et al. (2022), OpenNeuro ds003039
  version 1.0.2, key `jacobsen`):
  reference pipeline that reproduces the source study's preprocessing, with
  the four differences listed below (2026-08-11).
- The same 27-universe multiverse (high-pass x ASR x IC rule) runs on both.
  Robustness is shown by the effect holding across the same systematic
  multiverse in each dataset, not by forcing one pipeline onto both.

## Differences from the source study (overground reference)

1. **ICA:** Extended Infomax instead of AMICA (no maintained Python AMICA).
2. **Line noise:** 50 Hz notch filter instead of Zapline-plus (MATLAB only).
3. **ASR:** standard burst correction at SD 20 (asrpy) instead of the source
   study's channel-rejection-only call (FlatlineCriterion 5,
   ChannelCriterion 0.8, LineNoiseCriterion 4, burst correction off). There
   is no Python port of EEGLAB `clean_rawdata` channel rejection; decided
   2026-08-10 not to approximate it by hand.
4. **No spectral PCA** step (the source pipeline applies one before its GPM
   figures).

Matching the source study without change: 250 Hz resampling, 60 Hz low-pass,
average reference, ICA fitted on a 2 Hz high-passed copy of the data with the
weights applied to the 0.2 Hz data. ICLabel rule: P(eye) > 0.9 (as in
Jacobsen et al. 2022) or P(muscle) > 0.9 (muscle criterion as in Jacobsen et
al. 2020's list; origin in our code undocumented; = multiverse 'liberal'); see
"IC-rule provenance" below. The fixed warp anchors 18 / 50 / 68 % are our
choice, not the paper's (see Gait events and time warping).

## Treadmill reference

- **ASR off (as run, 2026-08-09).** The preprocessing QC jsons of all 17 reference
  participants have `use_asr: false` (the excluded S21's json is from an earlier ASR SD 20
  run); t(16) = 5.10 is the ASR-off result. Since 2026-10-12,
  `REFERENCE_USE_ASR` per dataset is the default of `src.config.USE_ASR`;
  `BETAGAIT_USE_ASR` is only an explicit override.
- **High-pass 1.0 Hz, low-pass 60 Hz, balanced IC rule (P(brain) > 0.7).**
  These are the decision values of universe 11; the reference differs from
  universe 11 in cohort (n = 17 vs 15), TFR range (8-60 vs 8-40 Hz; no effect
  on the 13-30 Hz contrast) and float32 storage (below).
- **ICA fitted on the analysis data** (1.0 Hz; `ica.info["highpass"]` = 1.0 for
  all 17 saved ICAs, 2026-10-15). Only the overground reference fits ICA on a
  separate high-passed copy.
- **S21 excluded** (AutoReject leaves fewer than the 20 clean epochs the ICA
  fit needs under ASR off; numbers in the participant-level `stepup_exclusions.tsv`).

## Overground reference

- **High-pass 0.2 Hz (rerun 2026-10-13/14).** The first run used 1.0 Hz
  because 02_raw2ica passed a literal 1.0 Hz for both datasets. A pre-ICA
  comparison gave different signals for all 18 subjects and different bad
  channels for 9, so stages 2-7 were rerun at 0.2 Hz. 02_raw2ica now applies
  each dataset's `REFERENCE_HIGHPASS_HZ` (`tests/test_raw2ica_filter.py`)
  and stops if the saved raw, ICA or QC json differ from the configuration
  (`src/applied_settings.py`; `jacobsen_applied_settings.tsv`: 0 mismatches
  in 180 checks). Old vs new per subject and cohort:
  `jacobsen_highpass_1Hz_vs_0p2Hz.tsv` (per-cycle TFR at the time: primary
  t(13) 3.538 -> 3.501, +0.577 -> +0.582 dB; the current continuous-TFR
  reference gives t(13) = 3.506, +0.570 dB).
- **The overground reference is not a multiverse universe.** Its 0.2 Hz
  high-pass is not a grid level (0.5 / 1 / 2 Hz), ICA is fitted on a 2 Hz
  copy, and cycles are warped to the fixed 18/50/68 % latencies. Its ASR (SD 20,
  burst correction, STAND calibration) is the multiverse "sd20" node and its
  IC rule (P(eye) > 0.9 or P(muscle) > 0.9) is the multiverse "liberal" rule.
  Nearest universes:
  9 (HP 0.5 Hz, +0.569 dB) and 18 (HP 1.0 Hz, +0.545 dB); the reference
  gives +0.570 dB, above 24 of the 27 universes (range +0.24 to +0.59 dB).
- **Baseline:** `start_standing` -> `end_standing` (240 s for all 18; last 2 s
  trimmed, 238 s used), for both ASR calibration and ERSP normalisation; it
  replaced a fixed `start_restEEG` + 120 s window (2026-08-11).
- **IC-rule provenance (2026-12-07).** The reference rule excludes an IC if
  P(eye) > 0.9 or P(muscle) > 0.9 (`src/ica_utils.py`,
  `select_ics_jacobsen_paper_rule`). Jacobsen et al. (2022) state only the eye
  criterion ("components exceeding a 90% probability of representing eye
  movement or blinking artifacts were rejected"; muscle is handled there by
  spectral PCA, which our reference does not apply). Jacobsen et al. (2020)
  reject eye, muscle, heart, line-noise and channel-noise components at 0.9.
  The muscle criterion was added in commit 14cf6f5 (2026-08-11) without a
  stated source, and the authors' code is not available here to check it.
  An eye-only rule is not one of the multiverse levels (conservative,
  balanced, liberal). Details: `docs/ic_rule_provenance.md`.

## Duplicate recordings and cohorts (overground)

SHA-256 hashing and the OpenNeuro S3 ETags show three duplicate groups in
ds003039 as distributed: sub-005 = sub-007 and sub-009 = sub-013 (identical EEG
and events), and sub-006 / sub-008 (identical EEG, different events.tsv). All
18 subjects are processed; duplication is handled only when statistics are
reported:

- **Primary (n = 14):** drops one of each exact pair (007, 013) and both
  members of the inconsistent pair (006, 008). This is the headline result
  and the cohort of the overground figures and specification curve.
- **Full (n = 18)** and **minimal (n = 16;** drops 007 and 013 only) are
  sensitivity variants.

Cohort codes: `COHORT_FULL`, `COHORT_PRIMARY`, `COHORT_MINIMAL` in `src/config_jacobsen.py`
(checked against the audit by `tests/test_cohorts.py`). Group statistics of the three cohorts:
`results/jacobsen/jacobsen_duplicate_recordings.txt` (group part of the report written by
`supplementary/qc/scripts/qc_jacobsen_duplicate_audit.py`; the full audit is participant level and
not distributed); cohort flow in `docs/cohorts.md`.

## Gait events and time warping

- Cycles are RHS to RHS, warped on all four events (RHS, LTO, LHS, RTO) so a
  given percentage means the same gait phase in every stride. Double stance:
  RHS -> LTO and LHS -> RTO; swing: LTO -> LHS and RTO -> RHS.
- **Frozen group-median anchors** (`group_gait_event_anchors_frozen.json`,
  frozen 2026-08-07; written only by `scripts/05_freeze_gait_anchors.py`, run by
  hand): treadmill 10.00 / 50.00 / 59.81 %, overground 15.98 / 50.28 / 65.98 %.
  Used by the treadmill reference and both multiverses. The treadmill values
  were pooled from the cycle tables of the earlier ASR SD 20 run (17 subjects
  including S21, without S2; 4,822 cycles); the current tables (with S2,
  without S21; 4,792 cycles) give 10.09 / 50.00 / 60.00 % (2026-10-15). The
  frozen values are kept so the stored ERSP and multiverse results stay
  comparable. Sensitivity (scratch rerun of stages 5-7 with the recomputed
  anchors, 2026-10-16, per-cycle TFR; not repeated with the continuous TFR):
  t(16) = 5.098, p < .001, mean difference +1.928 dB (stored at the time
  5.129, +1.949 dB; current stored result t(16) = 5.096, +1.660 dB); largest
  per-subject change S10, -0.058 dB; S2 moves from +0.001 to -0.010 dB.
  Anchor timings come from gait events, which do not depend on EEG preprocessing; ASR only
  changes which cycles survive.
- **Overground reference** uses fixed anchors 18 / 50 / 68 %.
- **The fixed 18 / 50 / 68 % anchors are not stated in Jacobsen et al. (2022)**
  (2026-12-04). The paper resamples each cycle linearly to 100 samples
  (heel strike to heel strike, no event anchoring). The anchors are our
  choice. On the primary cohort the DS - swing contrast changes by at most
  0.005 dB between fixed, group-mean and subject anchors and linear
  heel-strike-to-heel-strike resampling (t(13) 3.506-3.529;
  `supplementary/sensitivity/warp/results/warp_sensitivity.tsv`).
- **Overground gait events** come from the dataset's events.tsv (foot-worn
  accelerometers, `src/config_jacobsen.py`), not from motion capture. The
  `timing_provenance` text in
  `results/jacobsen/group_gait_event_anchors_frozen.json` says
  "motion-capture-detected"; that is wrong for the overground set, but the
  frozen file is left unchanged (hash-locked). Only the treadmill events are
  from optical motion capture.

## ERSP, baseline and averaging order

- **Standing baseline only** for both datasets (2026-08-11): dB re mean power
  of the standing segment (2 s epochs, linear mean, last 2 s trimmed). The
  double-stance - swing contrast is invariant to any per-subject,
  per-frequency constant, so gait power modulation (GPM, ERSP minus its
  cycle mean) gives the same contrast; GPM appears only as a supplementary
  figure for comparison with the source study.
- **Averaging order: mean over cycles of 10*log10(P / P_standing)** (log then
  average; Makeig 1993, Delorme & Makeig 2004). Kept (2026-09-16). The source
  study averages magnitude first and then takes the log. On the 0.2 Hz data
  (`jacobsen_ersp_averaging_order.txt`, continuous TFR, 2026-12-01):
  - the group beta map is entirely below baseline in our order (mean
    -2.05 dB, primary) and entirely above it under the source study's
    averaging order applied to our data (+0.81 dB); 13 of 14 primary
    subjects change sign;
  - the double-stance - swing contrast barely changes: primary t(13) = 3.51
    (ours) vs 3.47 (source study's averaging order applied to our data),
    full t(17) = 3.96 vs 3.92. No value in these files is taken from the
    source paper.
  - Stationary-noise simulation (`jacobsen_log_averaging_bias.txt`): with no
    true change, our order gives -2.45 to -2.54 dB, the expected log-averaging
    bias 10*log10(e) x (-0.5772) = -2.51 dB; the source study's averaging order
    gives about 0 dB.
  - Consequence for the manuscript: the double-stance - swing contrast is the
    robust finding; the absolute ERD / ERS level of overground walking depends
    on the estimator and is reported with that caveat.
  - Also checked (2026-09-16, on the earlier 1.0 Hz data) and ruled out as
    causes of the all-negative overground map: beta band 13-30 vs 20-30 Hz,
    and power vs magnitude baseline convention.
- **Beta sub-bands** (`jacobsen_gpm_band_check.txt`): primary 20-30 Hz
  t(13) = 3.68 and 13-20 Hz t(13) = 3.20 vs 13-30 Hz t(13) = 3.51.

## Channels and ROI

- **Treadmill:** 64 EEG channels analysed. The BIDS channels.tsv also types
  the STATUS and "Counter 2power24" trigger channels as EEG; they are dropped
  on loading. M1 / M2 have standard_1005 positions and enter the average
  reference and ICA; M1 is the farthest channel from Cz (19.25 cm, ROI
  weight 0), M2 has weight 0.00008.
- **Overground:** 64 EEG channels (+3 accelerometer channels, dropped);
  positions from each recording's electrodes.tsv. FT9 / TP9 / FT10 / TP10 are
  the farthest channels from Cz (15.85 cm) and get weight 0.
- **ROI:** linear distance weights centred on Cz, w_i = 1 - d_i / d_max,
  normalised to sum 1.
- **Topography display (head sphere):** the treadmill positions are the
  standard_1005 template (not digitised), whose head-frame origin lies at ear
  level 2.8 cm behind Cz, so topographies are projected on a sphere centred
  under Cz (x, y of Cz, z = 0, r = 0.095 m) under a schematic head outline;
  for the overground positions (a 0.095 m sphere around the origin) this is
  the previous sphere, unchanged. Display only: ROI weights, ERSPs and
  statistics use the 3-D positions and never this sphere
  (`src/spatial_filter.py` `topomap_kwargs`; the geometry diagnostic report is archived
  outside the repository).
- **Topography colour extent (display only):** every topography fills a colour
  disc of 1.27 x the head radius (`TOPOMAP_COLOUR_EXTENT`), with outline, nose
  and ears drawn on top at the head radius, as before the sphere change. Before
  it, MNE sized the disc as 1.01 x the outermost channel (1.169 treadmill, 1.270
  overground; measured in the old group figures 1.164 and 1.263); under the
  Cz-centred sphere M1/M2 sit at 1.237 R, so 1.169 no longer contains them. 1.27
  is the smallest disc holding every channel of both datasets (1.257 R, TP9/FT9/
  TP10/FT10) plus MNE's 1 % margin.

## Multiverse

- **Grid (Table 2.1):** high-pass 0.5 / 1 / 2 Hz; ASR off / SD 3 / SD 20;
  IC rule conservative (keep P(brain) > 0.9) / balanced (> 0.7) / liberal
  (reject P(muscle) or P(eye) > 0.9). Fixed: low-pass 60 Hz, TFR 8-40 Hz,
  average reference, Extended Infomax, frozen group anchors.
- **ICA cached per (high-pass, ASR) branch** (9 branches); the three IC rules
  reuse it. The ICA is fitted on that universe's data (no separate high-passed
  copy) in both datasets.
- **Cohorts:** treadmill n = 15 (`MULTIVERSE_SUBJECTS`; excludes S21, S10
  with 1 of 38 brain ICs, and S2, whose AutoReject fails in some branches);
  overground: all 18 computed, specification curve on the primary n = 14
  (`dedup_diffs`).
- **Statistics per universe:** one-sample t-test of the per-subject contrasts
  against 0 (two-sided, uncorrected for the 27 universes), t-based 95 % CI.
  27 / 27 universes p < .05 in both datasets.
- **Variance decomposition** (eta squared of the per-universe t, 2026-09-16;
  per-cycle TFR results, not rerun with the continuous TFR):
  treadmill ASR 0.53, IC rule 0.13, high-pass 0.03 (ASR dominant); overground
  IC rule 0.38, ASR 0.34, high-pass 0.10 (no single dominant node). Only the
  within-dataset ranking is comparable, not the values across datasets.
- **Low-pass 40 Hz (archived run):** the treadmill multiverse was first run
  with a 40 Hz low-pass. It is kept read-only and reported as a sensitivity
  table and specification curve (`supplementary/sensitivity/lowpass40/results/`);
  n = 15 in 26 universes and 14 in one.
- **GEDAI not included:** evaluated as a candidate node on three treadmill
  participants (S1, S9, S14) and not included. The first gate figure (96.3 %
  of Cz-ROI 13-30 Hz power removed, mean Welch over the whole recording) is
  superseded: a filter transient at the STAND/CS join inflated the
  whole-recording "before" power (14x in S1, 49x in S9;
  `supplementary/qc/scripts/qc_join_transient.py`). Corrected values are in
  `supplementary/gedai/results/stepup_gedai_gate_check.txt` (segments without
  20 s at the join, median Welch, GEDAI fitted on the whole recording and
  on each segment alone). Primary (walking without its first 20 s, whole
  fit, broadband multiplier 3): mean 59.1 % (range 35.8-80.2; S1 61.2,
  S9 35.8, S14 80.2), above the 15 % limit, so GEDAI fails the gate.
  Separate fit 47.2 % (14.9-81.8), multiplier 6 58.9 %, mean Welch 61.1 %;
  all give the same decision. Standing without its last 20 s: 33.5 %
  (removal at rest, not compared with the limit). The 15 % limit is our own
  criterion, not taken from the literature. A reduction in beta power does
  not by itself separate artifact from neural activity. Kept only as a
  documented methods check (`src/nodes/gedai_node.py`,
  `supplementary/gedai/qc_gedai_gate.py`, `stepup_gedai_gate_check.txt`).
- **Treadmill STAND/CS join kept** (2026-11-04,
  `supplementary/qc/scripts/qc_join_transient.py`, `stepup_join_transient.txt`): the two
  recordings are concatenated before filtering, which leaves a filter transient of
  up to 4 s at the join (0 s in S15, 1-4 s in the other 16) (per-second Cz-ROI variance above 3x the
  surrounding minute in 16 / 17 subjects, up to 20,000x). Removing the cycles that start within 20 s of walk
  onset leaves the reference contrast unchanged: t(16) = 5.033,
  p < .001, +1.663 dB (stored t(16) = 5.096, +1.660 dB); largest
  per-subject change +0.059 dB (S17). In the 0.5 Hz universes of the two
  cached subjects with the largest join ratio (S18, S12) the change is at
  most 0.016 dB (per-cycle TFR; not recomputed). The epoch containing the join is dropped ("BAD boundary")
  before the ICA fit in 17 / 17 subjects. Bad-channel detection is affected:
  with +/-5 s masked at the join the bad-channel set changes in 16 / 17
  subjects. This is reported as a limitation; the stored results are not
  rerun.

## Verification checks (Part D, 2026-12)

Read-only checks on stored files and caches; the report and its tables are kept locally and are
not distributed (they hold per-participant values).
- **Multiverse n = 15 vs reference n = 17 (treadmill):** the multiverse lacks S2 (AutoReject leaves
  < 20 clean epochs in 2 of 9 branches) and S10 (ICA with 1 of 38 brain ICs); `MULTIVERSE_SUBJECTS`
  in `src/config_stepup.py`. The reference statistic on the same 15 participants is +1.687 dB,
  t(14) = 4.91, inside the multiverse range. Recomputed universe statistics equal
  `results/<key>/<key>_multiverse_universes.tsv` (max difference 4.9e-7).
- **Variance decomposition (continuous-TFR multiverse, Cz-ROI 13-30 Hz):** treadmill group mean
  ASR 0.97 of the sum of squares (group t: ASR 0.74); overground group mean IC rule 0.66, ASR 0.18
  (group t: ASR 0.66, IC rule 0.18). At subject level the treadmill subject x ASR share (0.25)
  is as large as the ASR share (0.23).
- **Spectral PCA (source-study step, not in our reference), treadmill:** with sPCA the group Cz
  13-30 Hz DS - swing falls from +0.664 dB (t = 2.77) to +0.032 dB (t = 0.35); sPCA with no
  component rejected reproduces the stored ERSP (max difference 4.6e-14 dB).
- **Kept ICs (two treadmill participants):** in both, two frontal-loaded, brain-labelled kept ICs
  carry most of the preprocessed variance and most of the frontal DS - swing (leave-one-out drop
  up to +3.30 dB). No independent reproduction check of the single-IC back-projections was run.
- **ROI composition:** Fp*/AF* carry 13.0 % of the treadmill ROI contrast (7.0 % of the weight),
  8.7 % overground; the no-frontal and narrow ROIs stay positive with p < .05 in every universe
  (treadmill).

## Public repository layout (2026-12)

- Per-participant outputs (one row or line per participant) are written to the git-ignored
  `archive/participant_level/<key>/` (`DIR_PARTICIPANT` in `src/config.py`) and are not
  distributed. Text reports that mix group and participant lines are written twice by
  `src/participant_split.py`: the full report to the archive and a public copy in which each
  per-participant block is one pointer line. Lines are copied, never recomputed, so every number
  in a public copy equals the full report.
- Subject code lists (`SUBJECTS`, `MULTIVERSE_SUBJECTS`, the overground cohorts) stay public in the
  configuration and in `results/<key>/<key>_cohorts.json`; they carry no per-participant values.
- The frozen gait-event anchors moved from `datasets/<key>/d05_ersp/` to `results/<key>/`
  (content unchanged, SHA-256 identical); `src.paths.get_dataset_dirs` returns their folder as
  `"anchors"`.
- The per-cycle TFR results are kept as group-level files in `supplementary/legacy_per_cycle/`
  (superseded by the continuous TFR; quoted in this file where a per-cycle value is cited).

## Storage, determinism and reproducibility

- AutoReject and ICA use `RANDOM_STATE = 42`. Rerunning stages 1-5 for S1 and
  stages 3-5 for sub-001 reproduces the stored files bit for bit (2026-10-15).
- The reference pipeline saves intermediate `.fif` files as float32 (MNE
  default) and reloads them stage by stage; the multiverse stays in float64 in
  memory. In a pre-flight with matching settings this gave a ~0.9 % difference
  in t (2026-08-08); accepted as immaterial, not fixed.
- `run_ica` requires `fit_params` (Extended Infomax is passed everywhere).

## Known limitations

- Overground: turns within the outdoor walking bout cannot be detected or
  excluded (no heading or turn markers in ds003039).
- Bad channels interpolated per subject are printed by 02_raw2ica but not
  stored.
- The scripts behind the treadmill S21 AutoReject recheck and the S2 branch
  check were not preserved; their outputs are in `datasets/stepup/d00_qc/` and
  quoted in the participant-level `stepup_exclusions.tsv`.
- The stored universe scripts predate the `subjects_ok` field (treadmill) and
  `dedup_diffs` was added to the overground results afterwards; regenerating
  the universe scripts does not reproduce the stored pkl format exactly.
