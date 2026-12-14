# Multiverse explorer

`multiverse_explorer.html` is one self-contained page: inline data, CSS and JavaScript, no network
access. Open it in any browser. It shows the 54 universes of both datasets at the group level: the 27
preprocessing universes (high-pass × ASR × ICLabel rule), each with spectral PCA off (universes 1-27)
and with the first spectral principal component removed (PC1 removed, universes 28-54; the twin of
universe *k* is *k* + 27, same participants).

[Interactive multiverse explorer (opens in the browser)](https://neurogeriatricskiel.github.io/betaGaitMultiverse/explorer/multiverse_explorer.html)
(GitHub Pages, branch `main`, root; [source file](multiverse_explorer.html)).

## What is shown

- **Controls per universe:** high-pass, ASR, ICLabel rule and spectral PCA (off / PC1 removed), for universe A and, in
  compare mode, universe B. The default view is unchanged: treadmill, universe 11, spectral PCA off.
  - Overground default (since 2026-12-12): universe 36, the spectral PCA twin of universe 9. Universe 9 is the
    universe nearest to the overground reference (high-pass 0.5 Hz vs the reference's 0.2 Hz; ASR SD 20 and the
    liberal ICLabel rule as in the reference), and the overground reference now applies spectral PCA (PC1 removed),
    so its nearest universe is the PC1-removed twin (+0.08 dB, *t*(13) = 2.46 vs the reference's +0.08 dB,
    *t*(13) = 2.59). It is shown when the overground data are chosen without a universe: the dataset switch (while
    universe A is still the treadmill default) or a hash `#ds=jacobsen` without `u=`.
  - URL hash: `u=` and `cmp=` take universe ids 1-54; `spca=off|pc1` sets universe A's level. Links that name a
    universe keep their view (e.g. `#ds=jacobsen&u=16` still gives u16 with spectral PCA off).
- **Reference card:** the overground card shows the reference with spectral PCA (as in the source study; values from
  `results/jacobsen/jacobsen_duplicate_recordings.txt` and
  `supplementary/sensitivity/spca/results/jacobsen_reference_spca_sensitivity.tsv`) and, below, the stored values
  without spectral PCA from the DATA line. Both notes name the ICLabel rule as "liberal" (P(eye) > 0.9 or
  P(muscle) > 0.9); the DATA line's note said "balanced" until 2026-12-13 and was corrected (text only; the
  overground DATA values now come from the sPCA-off copies in `supplementary/sensitivity/spca/results/`, with the
  same numbers).
- **Headline per universe:** Cz-ROI (linear distance weights) beta (13–30 Hz) ERSP, double stance − swing, dB, as a group mean.
  - Uncorrected one-sample *t*-test with 95% CI.
  - Treadmill *n* = 15; overground *n* = 14, the primary independent-recordings cohort.
  - The same values as `results/<ds>/<ds>_multiverse_universes.tsv` (spectral PCA off) and
    `results/<ds>/<ds>_multiverse_universes_spca.tsv` (PC1 removed); together `<ds>_multiverse_universes_54.tsv`.
- **Overview:** all 54 headline effects as two blocks of 27 tiles (spectral PCA off, PC1 removed), one colour scale.
- **ROI variants:** no-frontal ROI (Fp*/AF* removed), narrow ROI (5 channels nearest Cz), Cz alone (`data/ROI_sensitivity_<ds>.tsv`; universes 28-54 in `data/ROI_sensitivity_spca_<ds>.tsv`).
- **Cz heatmaps** for every universe: group-mean ERSP (dB re standing) or GPM (ERSP minus its gait-cycle mean), 8–40 Hz, 101 gait-cycle bins.
  - Gait events: RHS, LTO, LHS, RTO.
  - Phase strip: DS = double stance; LLS = left leg swing (LTO to LHS; right limb in single support); RLS = right leg swing (RTO to the next RHS; left limb in single support).
- **Topographies:** per-channel group mean of DS − swing in three bands (8–12, 13–30 and 30–40 Hz). The interpolation between channels is for display only.
  - Positions and head outline: the projection and display sphere of the manuscript figures (`src/spatial_filter.py`, centred under Cz).
  - Electrode positions: the standard_1005 template for the treadmill; the dataset's own BIDS positions for the overground.
  - All channels enter every map. Channels below the outline (treadmill: M1, M2; overground: F9, F10, FT9, FT10, TP9, TP10, P9, P10, PO9, PO10, I1, I2) are drawn at their true position outside the outline.
  - Colour outside the outermost electrodes is extrapolated; outline drawn at the head radius. The colour disc is 1.27 × the head radius, as in the figures (`src/spatial_filter.py` `TOPOMAP_COLOUR_EXTENT`).
- **Colour:** by default the manuscript convention: RdBu_r, white = 0, symmetric.
  - Range options: ±98th percentile of |values| per map, the same pooled over the 27 universes with the same
    spectral PCA level, or a fixed ±.
  - viridis and magma can be chosen; they use the 2nd–98th percentile, with the < 5% minority-sign rule.
- **Numbers** in APA style: *M* and *t* to two decimals; *p* to three decimals without the leading zero, shown as "< .001" below .001.
- **References** in the footer (APA 7): the COMET toolbox, Jacobsen et al. (2022), the overground data set (Jacobsen et al., 2025; OpenNeuro ds003039, version 1.0.2), Steegen et al. (2016) and the StepuP protocol (van Leeuwen et al., 2026), with a data-access line.

Only group-level values are embedded: no per-participant values, IDs, file paths or timestamps.

## Files

| Path | Content |
|---|---|
| `multiverse_explorer.html` | The page (6.02 MB) |
| `data/bundles/<ds>.json` | From stored repository files: universe table, three zoom maps, reference lines (`build/export.py`) |
| `data/export_<ds>.json` | Group-level recompute export: Cz ERSP/GPM per universe, per-channel band DS − swing and *t*, channel names, 2-D positions (`build/rc_summary.py`) |
| `data/ROI_sensitivity_<ds>.tsv` | ROI-variant mean, *t*, *p* per universe |
| `data/controls.json` | Recompute controls (all passed) |
| `data/export_spca_<ds>.json`, `data/ROI_sensitivity_spca_<ds>.tsv` | The same for universes 28-54 (spectral PCA on) (`build/rc_spca.py`) |
| `data/controls_spca.json` | Controls of the sPCA-on export (all passed) |
| `build/` | Build, recompute and check scripts (below) |

## How it is built

The page is built from `data/` alone; no branch caches or per-participant data are needed:

```
python explorer/build/build_explorer.py
```

This runs `assemble_v2.py` (the v1 template in `build.py` + bundles + export), `restyle.py`
(styles and the References footer) and `spca.py` (the spectral PCA control: a `DATA_SPCA` line after
the DATA line, merged into DATA when the page loads), and prints the SHA-256 of the page and of its
embedded DATA line. The DATA line, which holds the 27 sPCA-off universes, is not changed by `spca.py`.
On 2026-12-12, with the spectral PCA control, the page SHA-256 was 9ee03ffb… (6.02 MB). With the overground
reference card, the overground default view (u36) and the Seeber et al. (2015) reference (2026-12-12) it is
14d34840… (6.02 MB). The DATA line (68cfedff…) was unchanged by the References footer, its updates, the spectral
PCA control and the overground reference card. On 2026-12-13 the overground reference note in the DATA line was
corrected ("balanced" → "liberal", P(eye) > 0.9 or P(muscle) > 0.9); page 843d7991… (6.02 MB), DATA line
dbc4975d…. Since then `check.py` (with `REF_HTML` = an earlier page) compares the DATA line by its numbers: every
number must be identical (the maximum difference is printed; treadmill 2-D positions exempt), and the text fields
that changed are listed. Against the 14d34840… page: 0 differing numbers, 1 text field (`/jacobsen/reference/note`).

### What needs the local caches

Rebuilding `data/export_<ds>.json` means recomputing the TFR for each participant × universe. That needs:

- the multiverse branch caches `results/multiverse/<ds>/branches/` (24 GB treadmill / 96 GB overground; not distributed; regenerated by `scripts/11_run_multiverse.py`);
- the COMET results file in `results/multiverse/<ds>/comet/results/`.

The scripts are `run_recompute.py`, which drives `rc_job.py` (one participant × universe), then
`rc_group.py`, `rc_positions.py` and `rc_summary.py`. They write index-numbered per-participant
arrays to a local working folder (`EXPLORER_WORK`; default `archive/explorer_work/`, git-ignored);
the index map stays local and the arrays are never distributed. The original run took 4.6 h for
783 jobs.

`python explorer/build/rc_positions.py <ds>` rewrites only the 2-D positions.
`python explorer/build/rc_spca.py` writes the sPCA-on export (universes 28-54) from the same local arrays, using
the fresh float64 arrays of `scripts/16_run_spca_multiverse.py` where they exist (the rule of the 54-universe tables).
Controls: the same code with spectral PCA off reproduces `export_<ds>.json` within its rounding and the 27-row
table within 1e-6; the sPCA-on headline equals `results/<ds>/<ds>_multiverse_universes_spca.tsv` within 1e-6.
`build/export.py` rebuilds the bundles from repository files plus the local COMET results file.

## Checks (2026-12-12; `build/check.py`, headless Edge)

- **Headline numbers:** every universe of both datasets (54 per dataset, 108 views), displayed *M* and *t* vs the
  stored 54-universe table, within 5e-3 (two-decimal display): 54/54 per dataset. The ROI variants are also within 5e-3.
- **p rule:** "< .001" if and only if the stored *p* < .001, otherwise three decimals: 108/108.
- **Rendering:** heatmap and topography drawn for every universe (54/54 per dataset); the spectral PCA level shown
  in the readout matches the universe (54/54 per dataset).
- **URL hash and defaults:** 11/11: no hash gives treadmill u11 (spectral PCA off); `u=11` gives u11;
  `u=11&spca=pc1` gives u38; `u=38` gives u38; compare `cmp=38` shows u38 as B; overground `u=16` gives u16 and
  `u=16&spca=pc1` gives u43; `#ds=jacobsen` gives u36; the dataset switch to overground gives u36 and back gives
  treadmill u11; `#ds=jacobsen&u=16` keeps u16 through a switch to treadmill and back.
- **Old data:** the DATA line equals the page before the spectral PCA control (0 differing values).
- **Anonymity** (`build/anon.py`, page + every file in `data/`): 0 hits.
  - Searched: literal "sub-", treadmill and overground participant-ID formats, drive-letter and home paths, the machine and user names, dates and times, e-mail addresses, URLs other than doi.org links, the code repository and this page's GitHub Pages address, file extensions.
  - Cited authors' names are allowed only inside the References footer.
  - Structure check of the bundles: passed (universe entries hold only u, hp, asr, ic, n, df, mean_db, t, p, ci).
- **Recompute controls:**
  - Per job: the recomputed ROI DS − swing equals the stored per-participant value (783 jobs, max difference 0.0 dB).
  - Per universe: group mean and *t* equal the stored table within 5e-7.
- **Contrast** (SD of map-pixel luminance, 0–255, default colour map): overground u21 heatmap 59.6, treadmill u11 58.1, treadmill u22 GPM 55.5;
  identical to the page before for every old view. Spectral PCA on: treadmill u38 heatmap 44.9, overground u43 GPM 55.0.
  - The treadmill u22 ERSP heatmap (38.0) reads mostly blue: its Cz ERSP is below baseline almost everywhere, which is expected under white = 0.

## History

- **Stored-only page (v1):** built from stored files only.
- **Group-level recompute (v2):** added Cz heatmaps and topographies for all 27 universes.
- **Restyle:** colour scales, heatmap interpolation, phase strip; APA number format; manuscript colour-map default.
- **Topography positions** use the figures' display sphere (only the 64 treadmill channel positions changed; every number unchanged).
- **References footer** added (2026-12-09); DATA line unchanged.
- **StepuP protocol reference** and data-access line added, all references in uniform APA 7 (2026-12-10); DATA line unchanged.
- **Code repository and live-page links** in the footer; footer names the treadmill dataset StepuP (2026-12-10); DATA line unchanged.
- **Spectral PCA control** (2026-12-12): universes 28-54 (PC1 removed) in a separate `DATA_SPCA` line; overview with
  all 54 universes; hash key `spca`; old links keep their view. DATA line unchanged.
