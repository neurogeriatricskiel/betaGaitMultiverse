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
  the differences listed below (2026-08-11), and since 2026-12-12 its
  spectral PCA step (PC1 removed per participant; see "Spectral PCA in the
  overground reference"). The treadmill reference has no spectral PCA.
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
4. **Spectral PCA inputs.** The spectral PCA algorithm is the source
   study's (equivalence tested, see "Spectral PCA in the overground
   reference"), but its inputs differ in four documented ways:
   a. **conditions:** the source fits one decomposition on all four walking
      conditions pooled (single- and dual-task, even and uneven terrain) and
      applies it per condition; we fit on the single-task even-terrain
      walking we analyse, for comparability with the treadmill data (pooled
      fit not pursued, decision 2026-12-12);
   b. **frequency grid:** source 2-60 Hz in 2 Hz steps; ours 8-40 Hz in
      1 Hz steps (8-60 Hz as a sensitivity row);
   c. **averaging order:** the source averages amplitude over cycles before
      the log; ours is the per-cycle log ratio averaged (see "ERSP, baseline
      and averaging order");
   d. **cycle points:** source 100, ours 101.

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
  reference without spectral PCA gives t(13) = 3.506, +0.570 dB).
- **The overground reference is not a multiverse universe.** Its 0.2 Hz
  high-pass is not a grid level (0.5 / 1 / 2 Hz), ICA is fitted on a 2 Hz
  copy, and cycles are warped to the fixed 18/50/68 % latencies. Its ASR (SD 20,
  burst correction, STAND calibration) is the multiverse "sd20" node and its
  IC rule (P(eye) > 0.9 or P(muscle) > 0.9) is the multiverse "liberal" rule.
  Nearest universes:
  9 (HP 0.5 Hz, +0.569 dB) and 18 (HP 1.0 Hz, +0.545 dB); the reference
  without spectral PCA gives +0.570 dB, above 24 of the 27 universes (range
  +0.24 to +0.59 dB). With spectral PCA (the reference since 2026-12-12) the
  comparison is with the sPCA-on twins: 36 (twin of 9, +0.082 dB,
  t(13) = 2.46, p = .029) and 45 (twin of 18, +0.054 dB); the reference gives
  +0.085 dB, above 15 of the 27 sPCA-on universes (range +0.054 to
  +0.151 dB). The explorer opens the overground view on universe 36.
- **Baseline:** `start_standing` -> `end_standing` (240 s for all 18; last 2 s
  trimmed, 238 s used), for both ASR calibration and ERSP normalisation; it
  replaced a fixed `start_restEEG` + 120 s window (2026-08-11).
- **IC-rule provenance (2026-12-07).** The reference rule excludes an IC if
  P(eye) > 0.9 or P(muscle) > 0.9 (`src/ica_utils.py`,
  `select_ics_jacobsen_paper_rule`). Jacobsen et al. (2022) state only the eye
  criterion ("components exceeding a 90% probability of representing eye
  movement or blinking artifacts were rejected"; muscle is handled there by
  spectral PCA, which our overground reference applies since 2026-12-12,
  after the ICLabel rule). Jacobsen et al. (2020)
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
  heel-strike-to-heel-strike resampling (spectral PCA off: t(13) 3.506-3.529;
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
  - the double-stance - swing contrast barely changes (spectral PCA off, as
    in all averaging-order checks): primary t(13) = 3.51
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
- **Beta sub-bands** (`jacobsen_gpm_band_check.txt`, spectral PCA off): primary
  20-30 Hz t(13) = 3.68 and 13-20 Hz t(13) = 3.20 vs 13-30 Hz t(13) = 3.51.
  With spectral PCA (the overground reference): 20-30 Hz -0.075 dB,
  t(13) = -1.57, p = .141 vs 13-30 Hz +0.085 dB, t(13) = 2.59, p = .022.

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

## Spectral PCA node (2026-12-11)

- **Node:** "spectral PCA", levels "off" and "PC1 removed" (`src/nodes/spca_node.py`; config
  `SPCA_NODE`).
  - **Fit:** one fit per participant (and per universe), on the warped all-channel ERSP (dB re
    standing). The matrix fitted is the ERSP averaged over the 101 cycle points; channels are the
    observations, frequencies the features.
  - **Covariance and decomposition:** covariance centred per frequency, not scaled;
    eigenvectors sorted by descending eigenvalue.
  - **Projection:** PC1 removed at every cycle point; no mean re-added.
  - **Order in the pipeline:** applied after the TFR, so the 27 preprocessing universes are not
    changed. The source study applies a spectral PCA before its GPM figures (Jacobsen et al.,
    2022; see "Differences from the source study").
  - **Labels:** PC1 is described as the first spectral principal component, not as artefact.
- **Fit grid 8-40 Hz for the node everywhere** (reference pipelines and multiverse; decided
  2026-12-11). The headline changes by less than 0.05 dB between the 8-40 and 8-60 Hz fits:
  - treadmill ROI 13-30 Hz: +0.024 vs +0.053 dB (n = 17);
  - overground primary ROI 13-30 Hz: +0.085 vs +0.106 dB (n = 14);
  - largest change: Cz alone, overground, -0.037 dB.
- **Finding, dependence on the fit range:** with PC1 removed, the overground primary ROI 13-30 Hz
  contrast is +0.085 dB, t(13) = 2.59, p = .022 (shown as p = .023 in the Part 0 grid check) on
  the 8-40 Hz fit, and +0.106 dB, t(13) = 1.70, p = .112 on the 8-60 Hz fit.
  - The mean barely changes, but the inference does, because the across-participant spread
    shrinks.
  - The treadmill inference does not change between fits.
  - The 8-60 Hz reference results are kept as a sensitivity table
    (`supplementary/sensitivity/spca/results/<ds>_spca_reference_fit8-60.txt`).
  - All tests are uncorrected.
- **Reference results** (`results/<ds>/<ds>_spca_reference.txt`, fit 8-40 Hz; one-sample t-tests,
  two-sided, uncorrected). ROI 13-30 Hz, off -> PC1 removed:
  - treadmill: +1.660 dB, t(16) = 5.10 -> +0.024 dB, t(16) = 0.43, p = .676;
  - overground primary: +0.570 dB, t(13) = 3.51 -> +0.085 dB, t(13) = 2.59, p = .022;
  - overground full: +0.515 dB, t(17) = 3.96 -> +0.091 dB, t(17) = 3.44, p = .003.
  - At 20-30 Hz the contrast is negative after PC1 removal in both overground cohorts and not
    significant, e.g. primary -0.075 dB, t(13) = -1.57, p = .141.
  - The sPCA-off values equal the stored reference values (per participant within 1e-6 dB; ROI
    tables at their stored precision).
- **PC1 share** of the across-channel spectral covariance (8-40 Hz fit): median 90.7 % (range
  77.8-95.8 %) treadmill, 86.4 % (69.6-96.5 %) overground.
  - PC1 frequency loading: falls with frequency in the treadmill data (mean 0.27 at 8 Hz, 0.11 at
    40 Hz); rises with frequency in the overground data (0.04 at 8 Hz, 0.24 at 40 Hz)
    (`results/<ds>/<ds>_spca_pc1_loading.tsv`).
- **Specificity** (`supplementary/sensitivity/spca/`; reference pipelines, ROI 13-30 Hz):
  - None of 1,000 random frequency directions removes as much as PC1, and PC2 removes 1-24 %.
  - PC1 of another participant removes almost as much as the participant's own (treadmill 95 vs
    99 %; overground primary 84 vs 85 %).
  - PC1 is close to the flat (all-frequency) direction (median |cos| 0.92-0.94). Removing the
    flat direction itself removes 97 % (treadmill) and 107 % (overground primary).
  - The reduction therefore reflects the removal of the broadband, gait-locked part of the
    modulation that is shared across frequencies, rather than a participant-specific spectral
    shape.
- **Multiverse:** the 27 universes u01-u27 are the spectral-PCA-off half. The sPCA-on twin of uk
  is u(k + 27). The 27-row tables stay unchanged; the sPCA-on rows and a merged 54-row table are
  added.
  - Failure rule: a non-finite input or fit stops the run; no participant is dropped, so both
    halves have the same participants in every universe.
  - **Compute** (`scripts/16_run_spca_multiverse.py`, 2026-12-11): the node is applied to each
    participant's all-channel multiverse ERSP (continuous TFR, 8-40 Hz, group anchors; the code
    path of the multiverse). Stored float32 ERSP arrays of the earlier explorer recomputation
    were reused; the 108 missing arrays (four overground participants outside the primary
    cohort x 27) and a pilot and control set were computed fresh in float64.
  - **Controls:** every fresh job equals the stored per-participant COMET value (difference 0.0);
    fresh float64 vs stored float32 ERSP within 9.5e-7 dB (ROI contrast within 2e-9 dB) for 3
    seeded random universes per dataset; treadmill u11 equals the treadmill reference within
    1.2e-5 dB per ERSP value (both start from separately written single-precision recordings;
    tolerance 1e-4 dB) and 9e-10 dB in the ROI contrast; n per universe identical in both halves
    (treadmill 15, overground primary 14); no non-finite value. Group-level reports:
    `supplementary/sensitivity/spca/results/`; run reports kept locally.
  - **Results** (`results/<ds>/<ds>_multiverse_54_summary.txt`, `<ds>_multiverse_universes_54.tsv`;
    one-sample t-tests, two-sided, uncorrected for the 54 universes):
    - treadmill (n = 15): sPCA off +0.349 to +1.755 dB, 27 / 27 p < .05; PC1 removed -0.026 to
      +0.183 dB, t(14) = -0.74 to 4.07, 6 / 27 p < .05, 22 / 27 positive; all 54: 33 / 54
      p < .05, 49 / 54 positive;
    - overground primary (n = 14): sPCA off +0.236 to +0.588 dB, 27 / 27 p < .05; PC1 removed
      +0.054 to +0.151 dB, t(13) = 1.19 to 3.14, 12 / 27 p < .05, 27 / 27 positive; all 54:
      39 / 54 p < .05, 54 / 54 positive;
    - overground full cohort (n = 18; `results/jacobsen/jacobsen_multiverse_universes_54_full.tsv`,
      `jacobsen_multiverse_54_full_summary.txt`): sPCA off +0.221 to +0.547 dB, 27 / 27 p < .05;
      PC1 removed +0.061 to +0.132 dB, t(17) = 1.58 to 4.21, 24 / 27 p < .05, 27 / 27 positive;
      all 54: 51 / 54 p < .05, 54 / 54 positive. The sPCA-off half equals the earlier n = 18
      universe values (max difference 4.4e-16).
  - **Variance shares** (`results/<ds>/<ds>_multiverse_variance_shares.tsv`;
    `src/variance_decomposition.py`, the method of the verification check below, unchanged;
    54 universes, factors HP, ASR, IC rule, sPCA): spectral PCA carries most of the variance of
    the universe results in both datasets: group mean sPCA 0.68 (ASR x sPCA 0.18, ASR 0.13)
    treadmill, sPCA 0.81 (IC x sPCA 0.08, IC 0.05) overground; group t sPCA 0.80 (ASR 0.11)
    treadmill, sPCA 0.62 (ASR 0.13) overground. With sPCA fixed to off the three-factor shares
    equal the earlier ones (difference at most 2e-16).
  - **Flat-direction QC** (diagnostic, not a node;
    `supplementary/sensitivity/spca/results/<ds>_spca_flat_qc.tsv`): across the 27 universes the
    flat direction removes 96-107 % of the sPCA-off contrast on the treadmill and 105-119 %
    overground; PC1 removes a median 96 % and 79 %.
  - **Figures:** `figures/<ds>_speccurve_54.png` (spectral PCA row group added); the Sankey shows
    the fourth decision (`figures/multiverse_sankey.png`, "3 × 3 × 3 × 2 = 54 universes"). The
    27-universe specification curves and the zoom figures are unchanged (no universe changed).
    The GPM figures with and without sPCA use the 2 % clipping rule per dataset over both panels
    (`GPM_SPCA_VLIM` in `src/plot_style.py`): treadmill ±1.5 dB (0.65 % of the figure clipped:
    sPCA-off panel 1.29 %, PC1-removed panel 0.00 %; ±1 dB would clip 3.41 %), overground ±1 dB,
    the scale of the existing GPM figure (0.41 %: 0.81 % and 0.00 %).

## Spectral PCA in the overground reference (2026-12-12)

- **What is applied:** the overground reference removes the first spectral principal component
  per participant before every reduction (ROI, phase means, topographies, GPM), with the node's
  default fit (`apply_spca_node`, single-task even-terrain walking, 8-40 Hz in 1 Hz steps).
  Switch: `SPCA_REFERENCE = {"jacobsen": True, "stepup": False}` and `SPCA_REFERENCE_FIT` in
  `src/config.py` (next to `SPCA_NODE`); loaders in `src/reference_input.py`. The treadmill
  reference keeps no spectral PCA (its outputs are hash-identical to before), and the 54-universe
  multiverse is unchanged.
- **Why:** the overground reference reproduces the source study's pipeline, and the source study
  applies this step (Jacobsen et al., 2022, Methods, following Seeber et al., 2015). The source
  methods are described in the Methods of Jacobsen et al. (2022) and implemented in the source
  study's published analysis code (function `specPCAdenoising.m`).
- **Equivalence with the source code:** `tests/test_spca_source_equivalence.py` ports
  `specPCAdenoising.m` line by line (covariance of the cycle-mean ERSP, eigen-decomposition sorted
  by descending eigenvalue, per-cycle-point projection with PC1 dropped, GPM = corrected ERSP
  minus its cycle mean) and compares it with `src/nodes/spca_node.py` on random data, with an
  externally fitted decomposition (the source's pooled-style call), and on a stored overground
  participant. Over all 14 primary participants the largest difference is 1.9e-14 dB (ERSP) and
  1.5e-14 dB (GPM). The algorithm is equivalent; only the inputs differ.
- **Differences that remain:** the four input differences listed under "Differences from the
  source study" (item 4: pooled conditions, 2-60 Hz in 2 Hz steps, amplitude averaged before the
  log, 100 vs 101 cycle points). The pooled-condition fit was not pursued (decision 2026-12-12:
  single-task, even-terrain walking only, for comparability with the treadmill data).
- **Results** (one-sample t-tests, two-sided, uncorrected; primary cohort n = 14, linear Cz ROI):
  - 13-30 Hz: without spectral PCA +0.570 dB, t(13) = 3.51, p = .004 (12 / 14 positive); with
    spectral PCA +0.085 dB, t(13) = 2.59, p = .022 (11 / 14);
  - 20-30 Hz: without +0.499 dB, t(13) = 3.68, p = .003 (12 / 14); with -0.075 dB,
    t(13) = -1.57, p = .141 (5 / 14);
  - other cohorts, 13-30 Hz with spectral PCA: full n = 18 +0.091 dB, t(17) = 3.44, p = .003
    (without: +0.515 dB, t(17) = 3.96); minimal n = 16 +0.080 dB, t(15) = 2.81, p = .013
    (without: +0.513 dB, t(15) = 3.49);
  - fit 8-60 Hz (sensitivity): +0.106 dB, t(13) = 1.70, p = .112 at 13-30 Hz.
- **Files:** every overground reference output is regenerated with spectral PCA (reference figure,
  beta-phase statistics, duplicate-recordings report, GPM figure, channel contrast and its
  topography, ROI sensitivity). The same outputs without spectral PCA are kept in
  `supplementary/sensitivity/spca/results/jacobsen_*_spca_off.*` (byte-identical to the previous
  reference outputs); the variant table (off / 8-40 Hz / 8-60 Hz x 13-30 / 20-30 Hz x four ROIs)
  is `supplementary/sensitivity/spca/results/jacobsen_reference_spca_sensitivity.tsv`. A
  source-order row (amplitude averaged before the log) is not included: source-order ERSPs are not
  stored per participant.
- **Kept without spectral PCA by design:** the averaging-order checks, the GPM band check, the
  log-averaging bias simulation, the warp sensitivity, the ICA audit and the inputs of
  `scripts/15_spca_reference.py` (which compares off and on itself).
- **Reference:** Seeber, M., Scherer, R., Wagner, J., Solis-Escalante, T., & Müller-Putz, G. R.
  (2015). High and low gamma EEG oscillations in central sensorimotor areas are conversely modulated
  during the human gait cycle. *NeuroImage*, *112*, 318-326.
  https://doi.org/10.1016/j.neuroimage.2015.03.045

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
- **Spectral PCA (source-study step, not in the treadmill reference), treadmill:** with sPCA the group Cz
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
