# Figures

Every figure in this folder (main text) and in `supplementary/*/results/` (supplement),
the script that draws it, its n and its fixed colour range, followed by the
captions. Regenerating a figure from the stored data gives a byte-identical
PNG. Treadmill = StepuP (key `stepup`); overground = the overground walking data of
Jacobsen et al. (2022), OpenNeuro ds003039 version 1.0.2 (key `jacobsen`).

| File | Script | n | Colour range (clipped) | Axis limits |
|---|---|---|---|---|
| `figures/stepup_betaersp_gait.png` | `07_plot_betagait.py` | 17 subjects | heatmap ±3 dB (1.08 %); topographies ±6 dB (0.52 %) | beta trace -4.5 to 2.5 dB |
| `figures/jacobsen_betaersp_gait.png` | `07_plot_betagait.py` | 14 subjects (primary); spectral PCA PC1 removed | heatmap ±2.5 dB (0.00 %); topographies ±1.5 dB (0.00 %) | beta trace -1.5 to 0.5 dB |
| `figures/stepup_speccurve.png` | `12_speccurve.py` | 15 subjects per universe; 27 universes (spectral PCA off) | - | -0.5 to 3.5 dB |
| `figures/jacobsen_speccurve.png` | `12_speccurve.py` | 14 subjects per universe (primary); 27 universes (spectral PCA off) | - | -0.25 to 1.25 dB |
| `figures/stepup_speccurve_54.png` | `17_spca_multiverse_tables.py` | 15 subjects per universe; 54 universes | - | -0.5 to 3.5 dB |
| `figures/jacobsen_speccurve_54.png` | `17_spca_multiverse_tables.py` | 14 subjects per universe (primary); 54 universes | - | -0.25 to 1.25 dB |
| `figures/stepup_multiverse_zoom.png` | `13_zoom_universes.py` | 15 subjects | ±5 dB (0.00 %) | beta trace -4.5 to 2.5 dB |
| `figures/jacobsen_multiverse_zoom.png` | `13_zoom_universes.py` | 14 subjects (primary) | ±3.5 dB (0.00 %) | beta trace -3.5 to 0.5 dB |
| `figures/multiverse_sankey.png` (.svg, .pdf) | `14_plot_multiverse_sankey.py` | 54 universes (design; both datasets) | - | - |
| `figures/stepup_gpm_spca.png` | `15_spca_reference.py` | 17 subjects | ±1.5 dB (0.65 % of the figure: spectral PCA off panel 1.29 %, PC1 removed panel 0.00 %) | GPM trace -0.75 to 0.75 dB |
| `figures/jacobsen_gpm_spca.png` | `15_spca_reference.py` | 14 subjects (primary) | ±1 dB (0.41 % of the figure: spectral PCA off panel 0.81 %, PC1 removed panel 0.00 %) | GPM trace -0.75 to 0.75 dB |
| `figures/stepup_topo_spca.png` | `15_spca_reference.py` | 17 subjects | ±3.97 dB, largest channel value (0.00 %) | - |
| `figures/jacobsen_topo_spca.png` | `15_spca_reference.py` | 14 subjects (primary) | ±1.95 dB, largest channel value (0.00 %) | - |
| `supplementary/sensitivity/averaging_order/results/jacobsen_gpm_gait.png` | `plot_gpm_supplement.py` | 14 subjects (primary); spectral PCA PC1 removed | ±1 dB (0.00 %) | GPM trace -0.75 to 0.75 dB |
| `supplementary/sensitivity/roi_definition/results/stepup_roi_filter_topo.png` | `plot_roi_filter_topo.py` | 64 channels | Reds, 0 to max weight | - |
| `supplementary/sensitivity/roi_definition/results/jacobsen_roi_filter_topo.png` | `plot_roi_filter_topo.py` | 64 channels | Reds, 0 to max weight | - |
| `supplementary/sensitivity/lowpass40/results/stepup_speccurve_lowpass40.png` | `lowpass40_supplement.py` | 14-15 subjects per universe | - | -0.5 to 3.5 dB |
| `supplementary/sensitivity/lowpass40/results/stepup_multiverse_lowpass40_vs_60.tsv` (table) | `lowpass40_supplement.py` | 27 universes | - | - |
| `supplementary/sensitivity/roi_definition/results/stepup_contrast_topography.png` | `qc_roi_channel_sensitivity.py` | 17 subjects | ±3.97 dB (largest channel value, unclipped) | - |
| `supplementary/sensitivity/roi_definition/results/jacobsen_contrast_topography.png` | `qc_roi_channel_sensitivity.py` | 14 subjects (primary); spectral PCA PC1 removed | ±0.33 dB (largest channel value, unclipped) | - |
| `supplementary/sensitivity/spca/results/jacobsen_*_spca_off.*` (figures and tables) | same scripts with `BETAGAIT_REFERENCE_SPCA=off` | 14 subjects (primary; duplicate audit and beta-phase stats also 18) | as the overground rows before spectral PCA: reference figure heatmap ±3 dB (0.32 %), topographies ±3 dB (1.04 %), trace -3.5 to 0.5 dB; GPM ±1 dB (0.25 %); contrast topography ±1.89 dB (unclipped) | - |
| `supplementary/sensitivity/spca/results/jacobsen_reference_spca_sensitivity.tsv` (table) | `15_spca_reference.py` | 14 subjects (primary) | - | - |
| `supplementary/sensitivity/roi_definition/results/<dataset>_roi_sensitivity.tsv` (table) | `qc_roi_channel_sensitivity.py` | 17 / 14 subjects | - | - |
| `supplementary/sensitivity/frontal_components/results/<dataset>_multiverse_frontal.tsv` (table) | `qc_multiverse_frontal.py` | 27 universes, 15 / 14 subjects | - | - |

QC plot (not a manuscript figure): `supplementary/sensitivity/averaging_order/results/jacobsen_gpm_averaging_order.png`
(`supplementary/sensitivity/averaging_order/qc_averaging_order.py`; redraw from the stored maps with
`qc_averaging_order.py jacobsen --replot`). Overground GPM, Cz ROI, primary cohort (n = 14), 8-60 Hz.
Left: our data, log-then-average (our order). Middle: our data, average-then-log (the source study's
averaging order applied to our data). Right: difference (source order minus our order). Both maps are
our data (single-task, even-terrain walking); neither is taken from the source paper. Per-subject QC plots are written under
`datasets/<dataset>/` and are git-ignored.

## Common style

All figures use `src/plot_style.py`. Beta band = 13-30 Hz. ROI = linear
Cz-centred spatial filter (`src/spatial_filter.py`): weight
`w_i = 1 - d_i / d_max`, normalised to sum 1, where `d_i` is the 3D distance
from channel *i* to Cz. ERSP values are dB relative to a standing
(quiet-stance) baseline in both datasets. Gait events: RHS / LHS = right /
left heel strike, LTO / RTO = left / right toe-off; phase bar: DS = double
stance, LLS = left leg swing (LTO to LHS; right limb in single support), RLS = right leg
swing (RTO to the next RHS; left limb in single support).

ERSP heatmaps and beta topographies use RdBu_r, zero-centred: white = 0 dB =
standing baseline, blue = below baseline (ERD), red = above (ERS). Each figure
has one fixed symmetric colour range shared by all its heatmap panels, a
colourbar labelled "ERSP (dB re standing baseline)" with true dB ticks, and the
range stated under the title. The range is the smallest of ±{2, 2.5, 3, 3.5, 4,
5, 6} dB that clips at most 2 % of the figure's pixels (GPM: ±{0.5, 1, 1.5, 2}
dB, since the stored GPM spans only -0.87 to +0.82 dB). The reference figures' three
topographies have their own colour bar ("Beta ERSP (dB re standing
baseline)") and range, chosen by the same rule over their 3 x 64 channel
values (`TOPO_VLIM` in `src/plot_style.py`); both ranges are stated under the
title ("Heatmap scale ±X dB, Topography scale ±Y dB"):

| Figure | Heatmap | Topographies | Topography values clipped at ±2 / 2.5 / 3 / 3.5 / 4 / 5 / 6 dB |
|---|---|---|---|
| Treadmill reference | ±3 dB (1.08 %) | ±6 dB (0.52 %) | 19.79 / 9.38 / 6.77 / 5.21 / 4.17 / 3.12 / 0.52 % |
| Overground reference, spectral PCA off (sensitivity copy) | ±3 dB (0.32 %) | ±3 dB (1.04 %) | 34.90 / 11.98 / 1.04 / 0 / 0 / 0 / 0 % |
| Overground reference, spectral PCA PC1 removed | ±2.5 dB (0.00 %) | ±1.5 dB (0.00 %) | see below |

Heatmap pixels clipped at ±2 / 2.5 / 3 / 3.5 / 4 / 5 / 6 dB: treadmill 11.81 / 3.98 / 1.08 / 0.49 / 0.28 / 0 / 0 %,
overground 25.28 / 11.12 / 0.32 / 0 / 0 / 0 / 0 %. For the treadmill topographies ±6 dB is the
smallest candidate that meets the 2 % rule; the one clipped value is in the
double-stance map (Fz +7.02 dB). The overground reference with spectral PCA
spans much less (group map -2.41 to +1.43 dB; topography values -1.20 to
-0.22 dB), so its ranges are chosen by the same 2 % rule from ±{0.5, 1, 1.5,
2, 2.5, 3} dB (`REFERENCE_SPCA_VLIM` in `src/plot_style.py`): heatmap ±2.5 dB
(±2 dB would clip 5.8 %), topographies ±1.5 dB (±1 dB would clip 15.6 %),
beta trace -1.5 to 0.5 dB.

p values printed on figures follow APA format: three decimals without a leading
zero ("p = .004"), "p < .001" below .001 (`src/apa.py`, via `plot_style.format_p`);
the exact values are in the statistics files. Beta-band lines (13 and 30 Hz, dashed)
and gait-event lines (dotted) are black with a white outline. Beta-trace
y-limits are fixed per dataset and shared by that dataset's reference and zoom
figures; each includes 0 dB as a dashed line. Titles: "<Treadmill|Overground>
walking: <content> (n = N)", with n computed from the data.

## Captions

### Treadmill reference ERSP and topographies
`figures/stepup_betaersp_gait.png`

Group-average (n = 17) ERSP, 8-60 Hz, at the Cz linear ROI across the
normalised gait cycle (0-100 %, RHS to RHS). Gait events are marked at the
frozen group anchors the ERSP arrays were warped to (LTO 10.0 %, LHS 50.0 %,
RTO 59.8 %), with the DS / LLS / DS / RLS phase bar beneath. Under the heatmap,
the beta-band (13-30 Hz) ROI trace. Right: beta topographies for the whole
cycle, swing only and double stance only, with their own colour bar. Heatmap
colour range ±3 dB (1.08 % clipped); topography range ±6 dB (0.52 % of
channel values clipped). The treadmill beta ERSP spans both signs: ERS above baseline
around double stance, ERD below baseline during swing.
Head outline schematic; electrode positions: standard_1005 template (not digitised); channels below the outline (M1, M2) are drawn at their true position outside the outline. Colour outside the outermost electrodes is extrapolated; outline drawn at the head radius.

### Overground reference ERSP and topographies
`figures/jacobsen_betaersp_gait.png`

Same construction on the overground primary independent-recordings cohort
(n = 14; drops sub-006 / 007 / 008 / 013; `COHORT_PRIMARY` in `src/config_jacobsen.py`,
the cohort of the primary statistic t(13) = 2.59, p = .022, +0.085 dB in `results/jacobsen/jacobsen_duplicate_recordings.txt`). 0.2-60 Hz band-pass. Gait events at our fixed warp anchors
(LTO 18 %, LHS 50 %, RTO 68 %; not stated in the source paper, see
`docs/decisions.md`). Spectral PCA as in the source study: per participant,
the first spectral principal component (fit 8-40 Hz on the cycle-mean ERSP,
channels x frequencies) is removed before all reductions (`SPCA_REFERENCE` in
`src/config.py`; see `docs/decisions.md`); the map therefore spans 8-40 Hz.
Heatmap ±2.5 dB, topographies ±1.5 dB, with separate colour bars; beta trace
-1.5 to 0.5 dB; nothing clipped. The overground beta ERSP stays below the
standing baseline, so the panels are mostly blue: the double-stance vs swing
effect here is a modulation of ERD depth, not an ERD / ERS sign change. This
absolute level depends on the averaging order (see `docs/decisions.md`).
The same figure without spectral PCA (8-60 Hz, heatmap and topographies ±3 dB,
t(13) = 3.51, p = .004, +0.57 dB):
`supplementary/sensitivity/spca/results/jacobsen_betaersp_gait_spca_off.png`.
Head outline schematic; electrode positions: the dataset's electrodes.tsv positions (idealised, on a sphere; not individually digitised); channels below the outline (F9, F10, FT9, FT10, TP9, TP10, P9, P10, PO9, PO10, I1, I2) are drawn at their true position outside the outline. Colour outside the outermost electrodes is extrapolated; outline drawn at the head radius.

### Treadmill specification curve
`figures/stepup_speccurve.png`

The 27 universes with spectral PCA off (u01-u27; the sPCA-off half of the 54-universe multiverse,
see below), i.e. all 27 preprocessing universes (high-pass 0.5 / 1.0 / 2.0 Hz x ASR off / SD 3 / SD 20 x IC
selection conservative / balanced / liberal), n = 15 subjects per universe
(`MULTIVERSE_SUBJECTS`, excludes S2, S10, S21; a smaller cohort than the
n = 17 reference cohort). Top: one point per universe, sorted by the
group-mean per-subject beta contrast (double stance - swing, dB); grey band =
t-based 95 % CI across subjects, drawn as in comet's specification curve
(cubic interpolating spline through each universe's bounds): at each universe
it equals the stored CI, between universes it is interpolation only (dips at
most 0.015 dB below, and rises at most 0.029 dB above, the neighbouring
bounds); green = p < .05,
one-sample t-test of the per-subject contrasts against 0, uncorrected for the
27 universes (27 / 27 universes). Bottom: decision values of each universe,
rows ordered as in Table 2.1. Fixed y-limits -0.5 to 3.5 dB. Per-universe values:
`results/stepup/stepup_multiverse_universes.tsv` (per-subject values are participant level and not distributed).

### Overground specification curve
`figures/jacobsen_speccurve.png`

Same code, size, grid and construction on the overground primary cohort
(n = 14; the pkl's `dedup_diffs` field); the 27 universes with spectral PCA off. 27 / 27 universes p < .05,
uncorrected. Smoothed CI band as above (between universes at most 0.009 dB below
and 0.005 dB above the neighbouring bounds). Fixed y-limits -0.25 to 1.25 dB. Per-universe values:
`results/jacobsen/jacobsen_multiverse_universes.tsv`.

### Treadmill specification curve, 54 universes (spectral PCA node)
`figures/stepup_speccurve_54.png`

The 27 preprocessing universes, each with spectral PCA off (u01-u27, values of the 27-universe
curve) and with the first spectral principal component removed (u28-u54; the twin of uk is
u(k + 27), same participants), n = 15 per universe. Same code, size, construction and y-limits
(-0.5 to 3.5 dB) as the 27-universe curve; the bottom panel adds the row group "Spectral PCA"
(off / PC1 removed). Green = p < .05, one-sample t-test against 0, uncorrected for the 54
universes. Spectral PCA off: 27 / 27 universes p < .05. PC1 removed: contrast −0.026 to
+0.183 dB, t(14) = −0.74 to 4.07, 6 / 27 universes p < .05, 22 / 27 positive. All 54: 33 / 54
p < .05, 49 / 54 positive. Smoothed CI band as above (between universes at most 0.015 dB below
and 0.029 dB above the neighbouring bounds). Per-universe values:
`results/stepup/stepup_multiverse_universes_54.tsv`; summary and variance shares:
`results/stepup/stepup_multiverse_54_summary.txt`.

### Overground specification curve, 54 universes (spectral PCA node)
`figures/jacobsen_speccurve_54.png`

Same construction on the overground primary cohort (n = 14 per universe), y-limits -0.25 to
1.25 dB. Spectral PCA off: 27 / 27 universes p < .05. PC1 removed: contrast +0.054 to
+0.151 dB, t(13) = 1.19 to 3.14, 12 / 27 universes p < .05, 27 / 27 positive. All 54: 39 / 54
p < .05, 54 / 54 positive (uncorrected). Smoothed CI band between universes at most 0.010 dB
below and 0.007 dB above the neighbouring bounds. Per-universe values:
`results/jacobsen/jacobsen_multiverse_universes_54.tsv`; summary:
`results/jacobsen/jacobsen_multiverse_54_summary.txt`.

### Treadmill multiverse zoom: lowest / median / highest universe
`figures/stepup_multiverse_zoom.png`

Group-average ROI ERSP (8-40 Hz, the multiverse TFR range) for three of the 27
treadmill universes, n = 15: the lowest-, median- (14th of 27) and
highest-ranked by group-mean double-stance - swing beta contrast. Lowest:
HP 2.0 Hz, ASR SD 3, IC conservative (+0.35 dB, t(14) = 5.11, p < .001);
median: HP 0.5 Hz, ASR SD 20, IC conservative (+1.24 dB, t(14) = 6.50,
p < .001); highest: HP 0.5 Hz, ASR off, IC balanced (+1.76 dB,
t(14) = 5.17, p < .001; exact p 1.4e-05 and 1.43e-04 in
`stepup_multiverse_universes.tsv`). Under each heatmap, the beta (13-30 Hz) ROI trace
on a shared y-axis (-4.5 to 2.5 dB). One colour range (±5 dB). Gait events at
the frozen group anchors used by the multiverse (LTO 10.0 %, LHS 50.0 %,
RTO 59.8 %). Panel arrays are cached in
`results/stepup/stepup_zoom_arrays.npz`.

### Overground multiverse zoom: lowest / median / highest universe
`figures/jacobsen_multiverse_zoom.png`

Same construction on the overground primary cohort (n = 14). Lowest:
HP 1.0 Hz, ASR SD 20, IC conservative (+0.24 dB, t(13) = 3.06, p = .009);
median: HP 1.0 Hz, ASR SD 3, IC liberal (+0.40 dB, t(13) = 4.38,
p < .001); highest: HP 2.0 Hz, ASR off, IC liberal (+0.59 dB,
t(13) = 3.53, p = .004). Values equal the specification curve's. Colour
range ±3.5 dB; beta-trace y-limits -3.5 to 0.5 dB. Gait events at the frozen
group anchors used by the multiverse (LTO 16.0 %, LHS 50.3 %, RTO 66.0 %),
which differ from the fixed 18 / 50 / 68 % of the overground reference figure.
Panel arrays are cached in
`results/jacobsen/jacobsen_zoom_arrays.npz`.

### Multiverse design: the 54 universes
`figures/multiverse_sankey.png` (also `.svg`, `.pdf`; `scripts/14_plot_multiverse_sankey.py`)

The 3 × 3 × 3 × 2 = 54 universes as a Sankey (alluvial) diagram: high-pass cutoff
(0.5 / 1 / 2 Hz) → ASR (off / SD 20 / SD 3) → ICLabel rule (conservative / balanced / liberal) →
spectral PCA (off / PC1 removed), nodes ordered mild to strict from top to bottom. The first three
decisions are the 27 preprocessing universes; spectral PCA is applied after the time-frequency
transform to each of them. Each left-to-right path is one universe. A ribbon between decisions
with a and b options carries 54 / (a b) universes: 6 between the first three columns (all the
same width) and 9 into the spectral PCA column. The same grid is used in both datasets. Drawn from
the configured grid (`MULTIVERSE_GRID` and `SPCA_NODE` in `src/config.py`); it shows the design,
no results. This figure replaces COMET's default node graph of the multiverse (node colours of
the first three decisions as there; Set2 orange for spectral PCA).

### Spectral PCA on the reference pipelines: gait power modulation at Cz
`figures/stepup_gpm_spca.png`, `figures/jacobsen_gpm_spca.png` (`scripts/15_spca_reference.py`)

Gait power modulation (GPM = ERSP minus each frequency's mean over the gait cycle, as in the
supplementary GPM figure below) at channel Cz, group mean of the reference cohorts (treadmill
n = 17, overground primary n = 14), 8-40 Hz (the spectral PCA fit grid). Left: spectral PCA off;
right: first spectral principal component removed (`src/nodes/spca_node.py`; one fit per
participant). Layout of the supplementary GPM figure; beta-band GPM trace under each heatmap
(y-limits -0.75 to 0.75 dB; the treadmill spectral PCA off trace exceeds them around both double
stance phases). Colour range per dataset by the 2 % rule over both panels (candidates ±0.5 / 1 /
1.5 / 2 dB): treadmill ±1.5 dB, overground ±1 dB (the scale of the existing GPM figure).
Clipped pixels: treadmill 0.65 % of the figure (spectral PCA off panel 1.29 %, PC1 removed panel
0.00 %; at ±1 dB it would be 3.41 %); overground 0.41 % of the figure (spectral PCA off panel
0.81 %, PC1 removed panel 0.00 %). Statistics: `results/<dataset>/<dataset>_spca_reference.txt`.

### Spectral PCA on the reference pipelines: double stance - swing topographies
`figures/stepup_topo_spca.png`, `figures/jacobsen_topo_spca.png` (`scripts/15_spca_reference.py`)

Group-mean double stance minus swing ERSP per channel (reference cohorts, treadmill n = 17,
overground primary n = 14), 13-30 Hz (left) and 20-30 Hz (right), spectral PCA off (top) and PC1
removed (bottom). One shared colour scale per dataset for all four maps: the largest absolute
channel value of the four, so nothing is clipped (treadmill ±3.97 dB, overground ±1.95 dB).
RdBu_r, white = 0 dB. Skirt and outline as in the reference topographies (`topomap_kwargs`).

### Supplementary: overground gait power modulation (GPM)
`supplementary/sensitivity/averaging_order/results/jacobsen_gpm_gait.png`

Gait power modulation as defined in the source study (Jacobsen et al., 2022), for
comparison with their GPM panel: GPM(f, t) = ERSP(f, t) - mean_t ERSP(f, t),
the standing-baselined ERSP minus its own mean over the gait cycle at each
frequency, per subject and channel, then averaged across subjects (n = 14,
primary cohort). Each frequency row averages to 0 dB over the cycle, so GPM
shows only the within-cycle modulation, not the overall ERD level. The
double-stance - swing contrast is unchanged by the subtraction (recomputed
from the GPM arrays: t(13) = 2.589, p = .022, +0.085 dB, identical to the
primary result). Left: linear ROI centred on Cz; right: single channel Cz, as
in the source. RdBu_r zero-centred, white = 0 dB = cycle mean, colourbar
"GPM (dB)", one shared range ±1 dB. Beta-band GPM trace under each heatmap
(y-limits -0.75 to 0.75 dB). Gait events at the fixed warp latencies
(18 / 50 / 68 %). Spectral PCA applied as in the source pipeline (PC1
removed, fit 8-40 Hz per participant), so the map spans 8-40 Hz; the source
panels start at 2 Hz but our TFR starts at 8 Hz; nothing is clipped. Without
spectral PCA (8-60 Hz, t(13) = 3.506, p = .004, +0.570 dB; the narrow 50 Hz
row there reflects the line-noise notch filter):
`supplementary/sensitivity/spca/results/jacobsen_gpm_gait_spca_off.png`.

### Supplementary: ROI spatial-filter weight topographies
`supplementary/sensitivity/roi_definition/results/stepup_roi_filter_topo.png`,
`supplementary/sensitivity/roi_definition/results/jacobsen_roi_filter_topo.png`

Methods figure (not a result): the linear Cz-centred ROI weight applied to
every channel before the beta-ERSP reduction; weights fall linearly with
distance from Cz and reach 0 at the farthest channel. Sequential "Reds"
(weights are non-negative), colourbar "ROI weight". Here n counts channels:
the weights are identical for every subject of a dataset (same positions) but
differ between datasets because the position sources differ.
Treadmill: positions from the standard_1005 template; 64 EEG channels (the
STATUS and "Counter 2power24" trigger channels, typed EEG in channels.tsv, are
dropped on loading). M1 and M2 have template positions and enter the average
reference and the ICA; M1 is the farthest channel from Cz (19.3 cm) and gets
weight 0, M2 (19.2 cm) 0.00008. Highest weights: Cz 0.036, then C1, CPz, FCz,
C2 (0.029, about 3.8 cm).
Overground: positions from each recording's electrodes.tsv; 64 EEG channels
(3 accelerometer channels dropped). FT9, TP9, FT10 and TP10 are the farthest
channels from Cz (15.9 cm, tied) and get weight 0. Highest weights: Cz 0.054,
then CPz 0.042, C1 and C2 0.041.
Head outline schematic; electrode positions: standard_1005 template (treadmill, not digitised) / the dataset's electrodes.tsv positions (overground, idealised, on a sphere); channels below the outline (treadmill: M1, M2; overground: F9, F10, FT9, FT10, TP9, TP10, P9, P10, PO9, PO10, I1, I2) are drawn at their true position outside the outline. Colour outside the outermost electrodes is extrapolated; outline drawn at the head radius.

### Supplementary: treadmill multiverse with a 40 Hz low-pass (per-cycle TFR)
`supplementary/sensitivity/lowpass40/results/stepup_speccurve_lowpass40.png`,
`supplementary/sensitivity/lowpass40/results/stepup_multiverse_lowpass40_vs_60.tsv`

The treadmill multiverse was first run with a 40 Hz raw low-pass (archived,
read-only, git-ignored `results/multiverse/stepup_40hz_archive/`); the reported run uses
60 Hz. Same 27-universe grid and per-subject contrast. The 40 Hz run used the
earlier per-cycle TFR and was not recomputed; the 60 Hz run uses the
continuous-data TFR, so the two differ in TFR method as well as low-pass, and
the figure title and the table's column names say which TFR each run used.
The specification curve
is drawn with the main figure's code (smoothed CI band; between universes
within 0.021 dB below and 0.009 dB above the neighbouring bounds) and y-limits
(-0.5 to 3.5 dB); n = 15 in
26 universes and 14 in universe 6 (HP 0.5 Hz, ASR SD 3, IC liberal). The table
gives, per universe, the mean contrast (dB), t, p and n at 60 Hz and at 40 Hz;
its 60 Hz columns equal the main specification curve.

### Supplementary: beta contrast per channel
`supplementary/sensitivity/roi_definition/results/stepup_contrast_topography.png`,
`supplementary/sensitivity/roi_definition/results/jacobsen_contrast_topography.png`

Group-mean double stance minus swing beta (13-30 Hz) ERSP at every channel,
from the stored per-subject phase maps of the reference cohort (treadmill
n = 17, overground primary n = 14); the linear ROI applied to these channel
values gives the reference statistic exactly. RdBu_r, white = 0 dB; the
colour limit is the largest absolute channel value, so nothing is clipped
(treadmill ±3.97 dB, overground ±0.33 dB, stated on the figure). Overground
with spectral PCA (PC1 removed, fit 8-40 Hz per participant), as the
overground reference; without it:
`supplementary/sensitivity/spca/results/jacobsen_contrast_topography_spca_off.png`
(±1.89 dB). The map is
interpolated over the colour disc (`extrapolate="head"`, as in the reference figures).
Head outline schematic; electrode positions: standard_1005 template (treadmill, not digitised) / the dataset's electrodes.tsv positions (overground, idealised, on a sphere); channels below the outline (treadmill: M1, M2; overground: F9, F10, FT9, FT10, TP9, TP10, P9, P10, PO9, PO10, I1, I2) are drawn at their true position outside the outline. Colour outside the outermost electrodes is extrapolated; outline drawn at the head radius.
Treadmill: positive at every channel, largest frontally (Fz +3.97 dB, then
F1, F2, Fpz, AF3, AF4, all above +3.4 dB) and smallest over central
channels (C3 to C4, CPz: +0.61 to +0.94 dB; Cz +0.66 dB). Overground: positive at 61 of 64 channels (PO3, CP3, PO4 slightly negative, down to -0.02 dB), largest at inferior and lateral channels (PO10 +0.33 dB,
I1, I2, FT9); central channels (C3 to C4, CPz) +0.03 to +0.17 dB (Cz +0.17 dB). Per-channel values, t and
contributions to the ROI contrast: `supplementary/sensitivity/roi_definition/results/<dataset>_channel_contrast.tsv`.

### Supplementary table: ROI sensitivity
`supplementary/sensitivity/roi_definition/results/stepup_roi_sensitivity.tsv`,
`supplementary/sensitivity/roi_definition/results/jacobsen_roi_sensitivity.tsv`

Paired double stance vs swing test (one-sample t of the per-subject ROI
contrast; t, df, p, mean dB) for four ROIs, weights renormalised to sum 1:
the stored linear Cz ROI; without Fp*/AF*; without Fp*/AF*, F7/F8, FT*, T*
and TP*; and the five channels nearest Cz with equal weights (treadmill Cz,
C1, CPz, FCz, C2; overground Cz, CPz, C1, C2, FC2). `n_channels` counts the
channels with non-zero weight (the farthest channels already have weight 0).
Treadmill t(16) = 5.10 / 5.01 / 5.03 / 4.52 (+1.66 / +1.55 / +1.55 /
+1.01 dB); overground (spectral PCA PC1 removed) t(13) = 2.59 / 2.44 /
2.31 / 2.09 (+0.08 / +0.08 / +0.07 / +0.11 dB); without spectral PCA
(`supplementary/sensitivity/spca/results/jacobsen_roi_sensitivity_spca_off.tsv`)
t(13) = 3.51 / 3.51 / 3.48 / 3.33 (+0.57 / +0.56 / +0.55 / +0.52 dB).

### Table: frontal signal and ROI variants across the multiverse
`supplementary/sensitivity/frontal_components/results/<dataset>_multiverse_frontal.tsv`

One row per universe (27; treadmill n = 15, overground primary n = 14),
sorted by the stored contrast: high-pass, ASR, IC rule; group heel-strike-
locked peak-to-peak deflection (1-40 Hz, 0-400 ms after heel strike, baseline
-200 to 0 ms) at Fpz and Cz; double stance vs swing beta contrast (dB, t, p)
with the linear Cz ROI, without Fp*/AF*, and for the five channels nearest Cz
(equal weights); and the stored contrast. Computed from each universe's
float32 ICA-corrected cache; with the continuous TFR the stored results are
computed from the same caches, so per-subject contrasts equal the stored
ones (max difference 0.000 dB; stated in the file header).

### Supplementary: GEDAI gate
`supplementary/gedai/results/stepup_gedai_gate.png` (`supplementary/gedai/qc_gedai_gate.py`,
`src/gedai_figure.py`)

Treadmill, gate participants S1, S9, S14. Left: Welch power spectrum
(median average, log scale) of the linear Cz ROI, 5-40 Hz, walking segment
without its first 20 s (join-free), before (grey) and after (blue) GEDAI
fitted on the whole recording (primary fit, broadband multiplier 3); beta
13-30 Hz shaded. Right: % of Cz-ROI 13-30 Hz power removed per participant,
primary fit (dark) and GEDAI fitted on the walking recording alone
(separate fit, sensitivity; light); dashed line = 15 % limit (our criterion,
not from the literature). The gate is the mean of the primary bars. The
superseded whole-recording figure (mean Welch, inflated by the STAND/CS join
transient) is not shown. A reduction in beta power does not by itself
separate artifact from neural activity.
