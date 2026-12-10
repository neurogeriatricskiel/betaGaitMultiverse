"""Restyle of the multiverse explorer (rendering only), colour-map pass (copy of scripts_style/restyle.py).

Colour-map pass (2026-12-09): "auto" = the manuscript convention (matplotlib RdBu_r, blue negative, red positive,
white = 0) for ERSP, GPM and topographies, symmetric range +/-p98(|values|) (per map) or pooled over the 27 universes
(shared); the < 5 % minority-sign rule applies only to viridis / magma. Phase-strip labels use the manuscript
abbreviations (DS, LLS, RLS; src/plot_style.py phase_bars). Output path: env OUT_HTML (default the explorer HTML);
input (v2 page whose DATA line is copied): env IN_HTML (default multiverse_explorer_v2_before_style.html).
Stage B (2026-12-09): topography disc = the figures' mask rule (src.spatial_filter.topomap_outlines): a circle reaching
the outermost channel (M1, M2, A1, A2 excluded), never smaller than the head circle; positions from the export
(rc_positions.positions_json, display sphere centred under Cz); caption note on the head outline.
Pre-patch look (2026-12-09): colour disc = src.spatial_filter.TOPOMAP_COLOUR_EXTENT x the head radius (the figures'
shared setting, read at build time), head outline, nose and ears drawn on top at the head radius.

Input : explorer/multiverse_explorer_v2_before_style.html (copy of v2 made before restyling)
Output: explorer/multiverse_explorer.html
The embedded data line (`const DATA = ...;`) is copied byte for byte from the input; only CSS, markup and rendering code
change. Colour maps (viridis, magma, RdBu) are written inline as 64-step tables taken from matplotlib at build time;
the page has no external files.
"""
import hashlib
import json
from pathlib import Path

from matplotlib import colormaps

import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import HTML, ROOT, WORK  # noqa: E402

sys.path.insert(0, str(ROOT))
from src.spatial_filter import TOPOMAP_COLOUR_EXTENT  # noqa: E402
import os as _os
src = Path(_os.environ.get("IN_HTML", WORK / "multiverse_explorer_v2.html")).read_text(encoding="utf-8")
data_line = next(l for l in src.splitlines() if l.startswith("const DATA = "))


def table(name, n=64):
    c = colormaps[name]
    return [[int(round(255 * v)) for v in c(i / (n - 1))[:3]] for i in range(n)]


CMAPS = {"viridis": table("viridis"), "magma": table("magma"), "bwr": table("RdBu_r")}

TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Beta gait multiverse explorer</title>
<style>
:root { --surface:#ffffff; --panel:#f8f8f7; --ink:#1b1b1b; --ink2:#5f5f5f; --ink3:#8a8a8a; --line:#e3e3e0; --accent:#2b6cb0;
        --ds:#E69F00; --sw:#56B4E9; --font: system-ui,-apple-system,"Segoe UI",Roboto,sans-serif; }
* { box-sizing:border-box; }
body { margin:0; font:14px/1.45 var(--font); color:var(--ink); background:var(--surface); }
header { padding:18px 28px 12px; border-bottom:1px solid var(--line); }
h1 { font-size:20px; margin:0 0 4px; font-weight:650; }
.sub { color:var(--ink2); font-size:13px; max-width:1100px; }
main { padding:16px 28px 28px; max-width:1560px; }
.bar { display:flex; flex-wrap:wrap; gap:20px; align-items:flex-end; margin:0 0 16px; }
.ctl label, .lab { display:block; font-size:12px; color:var(--ink2); margin-bottom:4px; }
.seg { display:inline-flex; border:1px solid var(--line); border-radius:6px; overflow:hidden; background:var(--surface); }
.seg button { border:0; background:transparent; padding:5px 11px; font:inherit; font-size:13px; color:var(--ink); cursor:pointer; border-right:1px solid var(--line); }
.seg button:last-child { border-right:0; }
.seg button.on { background:var(--accent); color:#fff; }
.seg button:focus-visible, select:focus-visible, input:focus-visible { outline:2px solid var(--ink); outline-offset:-2px; }
select, input[type=number] { font:inherit; font-size:13px; padding:4px 6px; border:1px solid var(--line); border-radius:6px; background:var(--surface); color:var(--ink); }
input[type=number] { width:64px; }
.fixedbox { display:inline-flex; align-items:center; gap:4px; margin-left:8px; font-size:13px; color:var(--ink2); }
.fixedbox.off { opacity:0.4; }
.grid2 { display:grid; grid-template-columns:480px minmax(0,1fr); gap:20px; align-items:start; }
.card { background:var(--panel); border:1px solid var(--line); border-radius:10px; padding:14px 16px; }
.card + .card, .stack > .card + .card { margin-top:16px; }
.card h2 { font-size:15px; margin:0 0 2px; font-weight:620; }
.card .cap { color:var(--ink2); font-size:12.5px; margin:0 0 10px; }
.ov { border-collapse:separate; border-spacing:3px; }
.ov th { font-weight:500; color:var(--ink2); font-size:11.5px; padding:2px; white-space:nowrap; }
.ov td { padding:0; }
.cell { display:flex; gap:2px; }
.tile { width:42px; height:42px; border-radius:5px; display:flex; flex-direction:column; align-items:center; justify-content:center;
        font-size:10.5px; cursor:pointer; position:relative; transition:transform .08s; }
.tile:hover { transform:scale(1.06); }
.tile .v { font-weight:600; font-size:11px; }
.tile.selA { box-shadow:0 0 0 2px var(--surface), 0 0 0 4px #1b1b1b; z-index:1; }
.tile.selB { box-shadow:0 0 0 2px var(--surface), 0 0 0 4px #E69F00; z-index:1; }
.tile .tag { position:absolute; top:0; right:2px; font-size:9px; }
.legend { font-size:12px; color:var(--ink2); margin-top:8px; }
.readouts { display:grid; grid-template-columns:1fr; gap:16px; }
.readouts.two { grid-template-columns:1fr 1fr; }
.readouts > .card { margin-top:0; min-width:0; }
.ro table { border-collapse:collapse; font-variant-numeric:tabular-nums; font-size:13.5px; }
.ro td { padding:2px 12px 2px 0; vertical-align:top; }
.ro td:first-child { color:var(--ink2); }
.badge { display:inline-block; font-size:11px; padding:1px 7px; border-radius:10px; background:#1b1b1b; color:#fff; margin-left:6px; vertical-align:2px; }
.badge.b { background:#E69F00; color:#1b1b1b; }
.fig { position:relative; }
.fig canvas { display:block; max-width:100%; height:auto; }
.fig + .fig { margin-top:18px; }
.topos .fig + .fig { margin-top:0; }
.fig .ftitle { font-size:13px; font-weight:600; margin:0 0 4px; }
.note { color:var(--ink2); font-size:12.5px; margin:6px 0 0; }
.phaselegend { display:flex; flex-wrap:wrap; gap:14px; align-items:center; font-size:12px; color:var(--ink2); margin-top:8px; }
.sw { display:inline-block; width:14px; height:10px; border-radius:2px; vertical-align:-1px; margin-right:5px; }
.topos { display:grid; grid-template-columns:1fr; gap:16px; }
.topos.two { grid-template-columns:1fr 1fr; }
#tip { position:fixed; pointer-events:none; background:#1b1b1b; color:#fff; font-size:12px; padding:4px 8px; border-radius:4px; display:none; z-index:5; font-variant-numeric:tabular-nums; }
footer { border-top:1px solid var(--line); padding:14px 28px 28px; color:var(--ink2); font-size:12.5px; }
footer p { margin:3px 0; max-width:1300px; }
footer .refs { margin-top:10px; font-size:11.5px; }
footer .refs-h { font-weight:600; margin-top:6px; }
footer .ref { padding-left:2em; text-indent:-2em; }
footer a { color:inherit; }
.bside { display:none; }
.cmp .bside { display:block; }
</style>
</head>
<body>
<header>
  <h1>Beta (13&ndash;30 Hz) double stance &minus; swing: multiverse explorer</h1>
  <div class="sub">27 preprocessing universes per dataset (high-pass &times; ASR &times; ICLabel rule). Headline = Cz-ROI
  (linear distance weights) beta ERSP, double stance minus swing, dB; group mean and uncorrected one-sample t-test.</div>
</header>
<main>
  <div class="bar">
    <div class="ctl"><label>Dataset</label><div class="seg" id="c-ds"></div></div>
    <div class="ctl"><label>View</label><div class="seg" id="c-cmp"></div></div>
    <div class="ctl"><label>Heatmap</label><div class="seg" id="c-map"></div></div>
    <div class="ctl"><label>Colour scale</label><div style="display:flex;align-items:center"><div class="seg" id="c-scale"></div>
      <span class="fixedbox" id="fixedbox">&plusmn;<input type="number" id="c-fixed" min="0.05" step="0.05" value="2"> dB</span></div></div>
    <div class="ctl"><label for="c-cmap">Colour map</label><select id="c-cmap">
      <option value="auto">auto (manuscript: blue-white-red, white = 0)</option><option value="viridis">viridis</option><option value="magma">magma</option>
      <option value="bwr">blue-white-red</option></select></div>
  </div>
  <div class="grid2">
    <div>
      <div class="card">
        <h2>Universe A</h2>
        <div class="ctl"><label>High-pass</label><div class="seg" id="a-hp"></div></div>
        <div class="ctl" style="margin-top:8px"><label>ASR</label><div class="seg" id="a-asr"></div></div>
        <div class="ctl" style="margin-top:8px"><label>ICLabel rule</label><div class="seg" id="a-ic"></div></div>
        <div class="bside" style="margin-top:14px">
          <h2>Universe B</h2>
          <div class="ctl"><label>High-pass</label><div class="seg" id="b-hp"></div></div>
          <div class="ctl" style="margin-top:8px"><label>ASR</label><div class="seg" id="b-asr"></div></div>
          <div class="ctl" style="margin-top:8px"><label>ICLabel rule</label><div class="seg" id="b-ic"></div></div>
        </div>
      </div>
      <div class="card">
        <h2>All 27 headline effects (dB)</h2>
        <p class="cap">Click a tile to select universe A<span class="bside" style="display:inline" id="ov-capb"></span>.</p>
        <table class="ov" id="ov"></table>
        <div class="legend" id="ov-legend"></div>
      </div>
    </div>
    <div class="stack">
      <div class="readouts" id="readouts">
        <div class="card ro" id="ro-A"></div>
        <div class="card ro bside" id="ro-B"></div>
      </div>
      <div class="card" id="hmcard">
        <h2 id="hm-title">Cz heatmap</h2>
        <p class="cap" id="hm-cap"></p>
        <div id="hm-A" class="fig"></div>
        <div id="hm-B" class="fig bside"></div>
        <div class="phaselegend"><span><span class="sw" style="background:var(--ds)"></span>double stance (DS)</span>
          <span><span class="sw" style="background:var(--sw)"></span>swing: LLS = left leg swing (LTO to LHS), RLS = right leg swing (RTO to RHS)</span>
          <span>Double stance (DS) and swing windows as used for the DS &minus; swing contrast; labels as in the manuscript's phase bar; thresholds are the dataset's multiverse anchors.</span></div>
      </div>
      <div class="card">
        <h2>DS &minus; swing topography</h2>
        <p class="cap">Per-channel group mean of (double stance &minus; swing), dB, in the selected band. Interpolation between channels is display only. Head outline schematic; electrode positions: standard_1005 template (treadmill) / the dataset's own BIDS electrode positions (overground); channels below the outline are drawn at their true position. Colour outside the outermost electrodes is extrapolated; outline drawn at the head radius.</p>
        <div class="ctl"><label>Band</label><div class="seg" id="c-band"></div></div>
        <div class="topos" id="topos" style="margin-top:10px">
          <div id="tp-A" class="fig"></div>
          <div id="tp-B" class="fig bside"></div>
        </div>
      </div>
      <div class="card" id="refcard"></div>
    </div>
  </div>
</main>
<footer id="footer"></footer>
<div id="tip"></div>
<script>
__DATA_LINE__
const CMAPS = __CMAPS__;
const HP = [0.5, 1, 2], ASR = ["off", "sd20", "sd3"], IC = ["conservative", "balanced", "liberal"];
const ASRL = {off: "off", sd20: "SD 20", sd3: "SD 3"};
const SCALEL = {robust: "Per map (robust)", shared: "Shared across 27 universes", fixed: "Fixed ±"};
const S = {ds: "stepup", cmp: false, map: "ersp", scale: "robust", fixed: 2, cmap: "auto", band: 1,
           A: {hp: 1, asr: "off", ic: "balanced"}, B: {hp: 2, asr: "sd3", ic: "conservative"}};
const FONT = 'system-ui,-apple-system,"Segoe UI",Roboto,sans-serif';
const INK = "#1b1b1b", INK2 = "#5f5f5f", DSC = "#E69F00", SWC = "#56B4E9";

function uOf(ds, sel) { return DATA[ds].universes.find(u => u.hp === sel.hp && u.asr === sel.asr && u.ic === sel.ic); }
function selOf(u) { return {hp: u.hp, asr: u.asr, ic: u.ic}; }
function fmt(x, d) { return (x >= 0 ? "+" : "−") + Math.abs(x).toFixed(d); }
function fmtv(x, d) { return (x < 0 ? "−" : "") + Math.abs(x).toFixed(d); }
function fmtp(p) { return p < 1e-3 ? p.toExponential(2) : p.toPrecision(3); }
// APA display: real minus sign, no plus sign; p without leading zero, "< .001" below .001
function num2(x, d = 2) { const s = Math.abs(x).toFixed(d); return (x < 0 && +s !== 0 ? "−" : "") + s; }
function apaP(p, key) {
  const k = key ? ` data-k="${key}"` : "";
  return p < 0.001 ? `<i>p</i> <span${k}>&lt; .001</span>` : `<i>p</i> = <span${k}>${p.toFixed(3).replace(/^0/, "")}</span>`;
}
function apaPtext(p) { return p < 0.001 ? "p < .001" : "p = " + p.toFixed(3).replace(/^0/, ""); }
function apaT(t, df, kt, kdf) {
  return `<i>t</i>(<span${kdf ? ` data-k="${kdf}"` : ""}>${df}</span>) = <span${kt ? ` data-k="${kt}"` : ""}>${num2(t)}</span>`;
}
function apaCI(ci) { return `95% CI [${num2(ci[0])}, ${num2(ci[1])}]`; }
function esc(s) { return String(s).replace(/[&<>]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;"}[c])); }

function seg(id, opts, cur, onpick) {
  const el = document.getElementById(id); el.innerHTML = "";
  opts.forEach(([v, lab]) => {
    const b = document.createElement("button"); b.textContent = lab; b.type = "button";
    if (v === cur) b.classList.add("on");
    b.onclick = () => { onpick(v); render(); };
    el.appendChild(b);
  });
}

// ---------- colour ----------
function mix(a, b, t) { return a.map((x, i) => Math.round(x + (b[i] - x) * t)); }
function rgb(c) { return `rgb(${c[0]},${c[1]},${c[2]})`; }
function inkOn(c) { return (0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]) > 150 ? "#1b1b1b" : "#ffffff"; }
function lut(name, t) {
  const T = CMAPS[name], x = Math.max(0, Math.min(1, t)) * (T.length - 1), i = Math.min(T.length - 2, Math.floor(x));
  return mix(T[i], T[i + 1], x - i);
}
const SEQ0 = [222, 236, 251], SEQ1 = [12, 74, 150];       // overview tiles (unchanged)
function seq(v, lo, hi) { return mix(SEQ0, SEQ1, Math.max(0, Math.min(1, (v - lo) / (hi - lo)))); }

function pct(sorted, q) {          // linear interpolation, as numpy.percentile default
  const x = (sorted.length - 1) * q / 100, i = Math.floor(x), f = x - i;
  return i + 1 < sorted.length ? sorted[i] + f * (sorted[i + 1] - sorted[i]) : sorted[i];
}
function p2p98(vals) { const s = Float64Array.from(vals).sort(); return [pct(s, 2), pct(s, 98)]; }
const POOL = {};
function pooled(key, fn) {        // 2nd-98th percentile of the values of all 27 universes (cached)
  if (!POOL[key]) { const all = []; Object.values(DATA[S.ds].rc.u).forEach(r => fn(r).forEach(v => all.push(v))); POOL[key] = p2p98(all); }
  return POOL[key];
}
function absP98(vals) { return pct(Float64Array.from(vals, Math.abs).sort(), 98); }
const POOLA = {};
function pooledAbs(key, fn) {     // 98th percentile of |values| of all 27 universes (cached)
  if (POOLA[key] === undefined) { const all = []; Object.values(DATA[S.ds].rc.u).forEach(r => fn(r).forEach(v => all.push(Math.abs(v)))); POOLA[key] = pct(Float64Array.from(all).sort(), 98); }
  return POOLA[key];
}
// returns {lo, hi, kind: "div" | "seq", cmap, how}
function scaleFor(vals, poolKey, poolFn, forceDiv) {
  let lo, hi, how;
  if (S.cmap === "auto" || S.cmap === "bwr") {
    // manuscript convention: diverging RdBu_r, white = 0, symmetric; values beyond the range take the end colour
    let m;
    if (S.scale === "fixed") { m = S.fixed; how = "fixed"; }
    else if (S.scale === "shared") { m = pooledAbs(poolKey, poolFn); how = "98th percentile of |values| pooled over the 27 universes"; }
    else { m = absP98(vals); how = "98th percentile of |values|"; }
    m = m > 1e-9 ? m : 0.01;
    return {lo: -m, hi: m, kind: "div", cmap: "bwr", how};
  }
  // viridis / magma chosen explicitly: 2nd-98th percentile with the < 5 % minority-sign rule
  if (S.scale === "fixed") { lo = -S.fixed; hi = S.fixed; how = `fixed ±${S.fixed} dB`; }
  else if (S.scale === "shared") { [lo, hi] = pooled(poolKey, poolFn); how = "2nd-98th percentile pooled over the 27 universes"; }
  else { [lo, hi] = p2p98(vals); how = "2nd-98th percentile of this map"; }
  let minority = null;
  if (S.scale === "robust" && !forceDiv) {
    let neg = 0, pos = 0; vals.forEach(x => { if (x < 0) neg++; else if (x > 0) pos++; });
    minority = Math.min(neg, pos) / vals.length;
    if (lo < 0 && hi > 0 && minority < 0.05) how += `; the minority sign covers ${(100 * minority).toFixed(1)} % of the values (< 5 %), so the map is treated as one-signed`;
  }
  const sym = forceDiv || S.scale === "fixed" || (lo < 0 && hi > 0 && !(minority !== null && minority < 0.05));
  if (sym) { const m = Math.max(Math.abs(lo), Math.abs(hi)) || 1e-6; lo = -m; hi = m; }
  if (hi - lo < 1e-9) { lo -= 0.01; hi += 0.01; }
  return {lo, hi, kind: "seq", cmap: S.cmap, how};
}
function colour(v, sc) { return lut(sc.cmap, (v - sc.lo) / (sc.hi - sc.lo)); }
function niceTicks(lo, hi) {
  const span = hi - lo, raw = span / 4, mag = Math.pow(10, Math.floor(Math.log10(raw)));
  const step = [1, 2, 2.5, 5, 10].map(m => m * mag).find(s => span / s <= 6);
  const t = []; for (let v = Math.ceil(lo / step - 1e-9) * step; v <= hi + 1e-9; v += step) t.push(Math.abs(v) < step * 1e-6 ? 0 : v);
  return {t, dec: Math.max(0, -Math.floor(Math.log10(step) + 1e-9) + (step / mag === 2.5 ? 1 : 0))};
}
function colourbar(g, x, y, h, sc) {
  for (let k = 0; k < h; k++) { g.fillStyle = rgb(colour(sc.hi - (sc.hi - sc.lo) * (k + 0.5) / h, sc)); g.fillRect(x, y + k, 12, 1); }
  g.strokeStyle = "rgba(0,0,0,0.25)"; g.lineWidth = 1; g.strokeRect(x + 0.5, y + 0.5, 11, h - 1);
  const {t, dec} = niceTicks(sc.lo, sc.hi);
  g.fillStyle = INK2; g.font = `11px ${FONT}`; g.textAlign = "left"; g.textBaseline = "middle";
  t.forEach(v => { const yy = y + (sc.hi - v) / (sc.hi - sc.lo) * h;
    g.fillStyle = INK2; g.fillRect(x + 12, Math.round(yy), 4, 1); g.fillText(fmtv(v, dec), x + 19, yy); });
  g.save(); g.translate(x + 56, y + h / 2); g.rotate(-Math.PI / 2); g.textAlign = "center"; g.fillText("dB", 0, 0); g.restore();
  g.textBaseline = "alphabetic";
}
function rangeNote(sc) {
  if (sc.kind === "div") return `colour range ±${num2(sc.hi)} dB (${sc.how}; white = 0; blue-white-red); values beyond the range take the end colour, hover shows the true value`;
  return `colour range ${fmtv(sc.lo, 2)} to ${fmtv(sc.hi, 2)} dB (${sc.how}; sequential, ${({viridis: "viridis", magma: "magma"})[sc.cmap]})`;
}

function hiDPI(cv, w, h) {
  const r = window.devicePixelRatio || 1; cv.width = Math.round(w * r); cv.height = Math.round(h * r);
  cv.style.width = w + "px"; const g = cv.getContext("2d"); g.setTransform(r, 0, 0, r, 0, 0); return g;
}

// ---------- overview, readouts (unchanged content) ----------
function renderOverview() {
  const D = DATA[S.ds], uA = uOf(S.ds, S.A), uB = S.cmp ? uOf(S.ds, S.B) : null;
  const ms = D.universes.map(u => u.mean_db), lo = Math.min(...ms), hi = Math.max(...ms);
  let h = "<tr><th></th>" + HP.map(x => `<th>HP ${x} Hz</th>`).join("") + "</tr>";
  ASR.forEach(a => {
    h += `<tr><th style="text-align:right">ASR ${ASRL[a]}</th>`;
    HP.forEach(hp => {
      h += "<td><div class='cell'>";
      IC.forEach(ic => {
        const u = uOf(S.ds, {hp, asr: a, ic}), c = seq(u.mean_db, lo, hi);
        const cls = ["tile"]; if (u === uA) cls.push("selA"); if (uB && u === uB) cls.push("selB");
        const tag = D.reference.in_grid && u.u === D.reference.u ? "★" : "";
        h += `<div class="${cls.join(" ")}" data-u="${u.u}" style="background:${rgb(c)};color:${inkOn(c)}"
               title="universe ${u.u}: HP ${u.hp} Hz, ASR ${ASRL[u.asr]}, ${u.ic}; M = ${num2(u.mean_db)} dB, t(${u.df}) = ${num2(u.t)}, ${apaPtext(u.p)}">
               <span class="tag">${tag}</span><span class="v">${num2(u.mean_db)}</span><span>${u.ic.slice(0, 3)}</span></div>`;
      });
      h += "</div></td>";
    });
    h += "</tr>";
  });
  const ov = document.getElementById("ov"); ov.innerHTML = h;
  ov.querySelectorAll(".tile").forEach(t => t.onclick = ev => {
    const u = D.universes.find(x => x.u === +t.dataset.u);
    if (S.cmp && ev.shiftKey) S.B = selOf(u); else S.A = selOf(u);
    render();
  });
  document.getElementById("ov-capb").textContent = S.cmp ? "; shift-click for universe B" : "";
  document.getElementById("ov-legend").innerHTML =
    `Rows ASR, columns high-pass; within each cell the three tiles are the ICLabel rules (con / bal / lib). Tile colour: group mean,
     light ${num2(lo)} to dark ${num2(hi)} dB. Black ring = universe A` + (S.cmp ? ", orange ring = universe B" : "") +
    `. ★ = reference pipeline` + (D.reference.in_grid ? "" : " (overground: not in the grid, see below)") + `.`;
}

const VARL = {nofrontal: "no-frontal ROI (Fp*/AF* removed)", narrow: "narrow ROI (5 nearest Cz)", cz: "Cz alone"};
function variantRows(u) {
  const R = DATA[S.ds].rc.u[u.u]; if (!R) return "";
  return Object.keys(VARL).map(k => { const x = R.tests[k];
    return `<tr><td>${VARL[k]}</td><td><i>M</i> = <span data-k="${k}-mean">${num2(x.mean_db)}</span> dB, ${apaT(x.t, R.n - 1, k + "-t")}, ${apaP(x.p, k + "-p")}</td></tr>`; }).join("");
}
function renderReadout(which) {
  const D = DATA[S.ds], u = uOf(S.ds, S[which]);
  const isRef = D.reference.in_grid && u.u === D.reference.u;
  document.getElementById("ro-" + which).innerHTML =
    `<h2>Universe ${which}: <span data-k="u">${u.u}</span>${isRef ? '<span class="badge">reference pipeline</span>' : ""}</h2>
     <p class="cap">High-pass ${u.hp} Hz, ASR ${ASRL[u.asr]}, ICLabel ${u.ic}.</p>
     <table data-universe="${u.u}" data-mean="${u.mean_db}" data-t="${u.t}" data-p="${u.p}" data-n="${u.n}">
     <tr><td>headline effect</td><td><i>M</i> = <b data-k="mean">${num2(u.mean_db)}</b> dB, ${apaCI(u.ci)}</td></tr>
     <tr><td>test</td><td>${apaT(u.t, u.df, "t", "df")}</td></tr>
     <tr><td>p (uncorrected)</td><td>${apaP(u.p, "p")}</td></tr>
     <tr><td><i>n</i></td><td data-k="n">${u.n}</td></tr>` + variantRows(u) + `</table>`;
}

// ---------- heatmap ----------
function czMap(R) { return S.map === "ersp" ? R.cz_ersp : R.cz_gpm; }
function phaseWindows(an) {
  return [[0, an[0], "ds"], [an[0], an[1], "sw"], [an[1], an[2], "ds"], [an[2], 100, "sw"]];
}
function renderHeatmap(which) {
  const D = DATA[S.ds], u = uOf(S.ds, S[which]), Z = D.rc, R = Z.u[u.u], el = document.getElementById("hm-" + which);
  if (!R) { el.innerHTML = `<p class="note">Universe ${u.u}: no recomputed map.</p>`; return; }
  const V = czMap(R), flat = V.flat(), gpm = S.map === "gpm";
  const sc = scaleFor(flat, "hm-" + S.ds + "-" + S.map, r => czMap(r).flat(), gpm);
  const W = 600, H = 230, padL = 50, padT = 8, strip = 16, gap = 3, ev = 30, axt = 18, padR = 96;
  const CW = padL + W + padR, CH = padT + H + gap + strip + ev + axt + 4;
  el.innerHTML = `<div class="ftitle">Universe ${which}: ${u.u} (${gpm ? "GPM" : "ERSP"}, Cz, n = ${R.n})</div>
     <div style="position:relative"><canvas></canvas></div>
     <p class="note" data-k="range">${rangeNote(sc)}.</p>`;
  const cv = el.querySelector("canvas"), g = hiDPI(cv, CW, CH);
  const fr = Z.freqs, nf = V.length, nb = V[0].length, f0 = fr[0], f1 = fr[nf - 1];
  // bilinear interpolation of the values (display only), then colour
  const r = window.devicePixelRatio || 1, PW = Math.round(W * r), PH = Math.round(H * r);
  const img = g.createImageData(PW, PH);
  for (let py = 0; py < PH; py++) {
    const fi = (1 - (py + 0.5) / PH) * (nf - 1), i0 = Math.min(nf - 2, Math.floor(fi)), ti = fi - i0;
    for (let px = 0; px < PW; px++) {
      const bj = (px + 0.5) / PW * (nb - 1), j0 = Math.min(nb - 2, Math.floor(bj)), tj = bj - j0;
      const v = (V[i0][j0] * (1 - tj) + V[i0][j0 + 1] * tj) * (1 - ti) + (V[i0 + 1][j0] * (1 - tj) + V[i0 + 1][j0 + 1] * tj) * ti;
      const c = colour(v, sc), o = 4 * (py * PW + px);
      img.data[o] = c[0]; img.data[o + 1] = c[1]; img.data[o + 2] = c[2]; img.data[o + 3] = 255;
    }
  }
  g.putImageData(img, Math.round(padL * r), Math.round(padT * r));
  const X = p => padL + p / 100 * W, Y = f => padT + H * (1 - (f - f0) / (f1 - f0));
  // event lines
  g.strokeStyle = "rgba(27,27,27,0.85)"; g.setLineDash([5, 4]); g.lineWidth = 1.2;
  Z.anchors.forEach(a => { g.beginPath(); g.moveTo(X(a), padT); g.lineTo(X(a), padT + H + gap + strip); g.stroke(); });
  g.setLineDash([]); g.strokeStyle = "rgba(0,0,0,0.3)"; g.lineWidth = 1; g.strokeRect(padL + 0.5, padT + 0.5, W - 1, H - 1);
  // y axis
  g.fillStyle = INK2; g.font = `11px ${FONT}`; g.textAlign = "right"; g.textBaseline = "middle";
  [8, 13, 20, 30, 40].forEach(f => { if (f >= f0 && f <= f1) { g.fillRect(padL - 4, Math.round(Y(f)), 4, 1); g.fillText(f, padL - 7, Y(f)); } });
  g.save(); g.translate(14, padT + H / 2); g.rotate(-Math.PI / 2); g.textAlign = "center"; g.fillText("frequency (Hz)", 0, 0); g.restore();
  // phase strip
  const sy = padT + H + gap;
  phaseWindows(Z.anchors).forEach(([a, b, k], idx) => {
    g.fillStyle = k === "ds" ? DSC : SWC; g.fillRect(X(a), sy, X(b) - X(a), strip);
    // abbreviations as in the manuscript phase bar (src/plot_style.py phase_bars: DS, LLS, DS, RLS)
    const ab = ["DS", "LLS", "DS", "RLS"][idx];
    const w = X(b) - X(a), full = k === "ds" ? `double stance (${ab})` : `swing (${ab})`, short = ab;
    g.font = `600 10.5px ${FONT}`; g.fillStyle = INK; g.textAlign = "center";
    const txt = g.measureText(full).width + 8 < w ? full : (g.measureText(short).width + 6 < w ? short : "");
    g.fillText(txt, (X(a) + X(b)) / 2, sy + strip / 2 + 1);
  });
  g.strokeStyle = "rgba(255,255,255,0.9)"; g.lineWidth = 1;
  Z.anchors.forEach(a => { g.beginPath(); g.moveTo(X(a) + 0.5, sy); g.lineTo(X(a) + 0.5, sy + strip); g.stroke(); });
  // event labels below the strip: name, then percent
  const evs = [[0, "RHS"], [Z.anchors[0], "LTO"], [Z.anchors[1], "LHS"], [Z.anchors[2], "RTO"], [100, "RHS"]];
  const ey = sy + strip + 4;
  evs.forEach(([p, n], k) => {
    g.textAlign = k === 0 ? "left" : (k === evs.length - 1 ? "right" : "center");
    const x = k === 0 ? X(0) - 2 : (k === evs.length - 1 ? X(100) + 2 : X(p));
    g.fillStyle = INK; g.font = `600 11px ${FONT}`; g.textBaseline = "top"; g.fillText(n, x, ey);
    g.fillStyle = INK2; g.font = `11px ${FONT}`; g.fillText((Math.round(p * 100) / 100) + " %", x, ey + 13);
  });
  g.fillStyle = INK2; g.font = `11.5px ${FONT}`; g.textAlign = "center";
  g.fillText("gait cycle (%), right heel strike to right heel strike", padL + W / 2, ey + ev);
  g.textBaseline = "alphabetic";
  colourbar(g, padL + W + 16, padT, H, sc);
  const tip = document.getElementById("tip");
  cv.onmousemove = e => {
    const b = cv.getBoundingClientRect(), s = CW / b.width;
    const x = (e.clientX - b.left) * s - padL, y = (e.clientY - b.top) * s - padT;
    if (x < 0 || x >= W || y < 0 || y >= H) { tip.style.display = "none"; return; }
    const i = Math.round((1 - y / H) * (nf - 1)), j = Math.round(x / W * (nb - 1));
    tip.textContent = `${fr[i]} Hz, ${(j / (nb - 1) * 100).toFixed(0)} % of the gait cycle: ${num2(V[i][j])} dB (grid value)`;
    tip.style.left = (e.clientX + 12) + "px"; tip.style.top = (e.clientY + 12) + "px"; tip.style.display = "block";
  };
  cv.onmouseleave = () => tip.style.display = "none";
}

// ---------- topography ----------
// thin-plate spline through the channel values (exact at the channels; display only)
function thinPlate(pts, vals) {
  const n = pts.length, N = n + 3, A = [], phi = d2 => d2 > 0 ? 0.5 * d2 * Math.log(d2) : 0;   // r^2 log r
  for (let i = 0; i < N; i++) A.push(new Float64Array(N + 1));
  for (let i = 0; i < n; i++) {
    for (let j = 0; j < n; j++) { const dx = pts[i][0] - pts[j][0], dy = pts[i][1] - pts[j][1]; A[i][j] = phi(dx * dx + dy * dy); }
    A[i][n] = 1; A[i][n + 1] = pts[i][0]; A[i][n + 2] = pts[i][1];
    A[n][i] = 1; A[n + 1][i] = pts[i][0]; A[n + 2][i] = pts[i][1]; A[i][N] = vals[i];
  }
  for (let c = 0; c < N; c++) {               // Gaussian elimination with partial pivoting
    let piv = c; for (let r2 = c + 1; r2 < N; r2++) if (Math.abs(A[r2][c]) > Math.abs(A[piv][c])) piv = r2;
    [A[c], A[piv]] = [A[piv], A[c]];
    for (let r2 = 0; r2 < N; r2++) if (r2 !== c) { const f = A[r2][c] / A[c][c]; if (f) for (let k = c; k <= N; k++) A[r2][k] -= f * A[c][k]; }
  }
  const w = A.map((row, i) => row[N] / row[i]);
  return (x, y) => { let s = w[n] + w[n + 1] * x + w[n + 2] * y;
    for (let i = 0; i < n; i++) { const dx = x - pts[i][0], dy = y - pts[i][1]; s += w[i] * phi(dx * dx + dy * dy); } return s; };
}
function renderTopo(which) {
  const D = DATA[S.ds], u = uOf(S.ds, S[which]), Z = D.rc, R = Z.u[u.u], el = document.getElementById("tp-" + which);
  if (!R) { el.innerHTML = `<p class="note">Universe ${u.u}: no recomputed topography.</p>`; return; }
  const v = R.band_dssw[S.band], tv = R.band_t[S.band];
  const sc = scaleFor(v, "tp-" + S.ds + "-" + S.band, r => r.band_dssw[S.band], false);
  const P = 280, pad = 30, CW = P + 2 * pad + 84, CH = P + 2 * pad, cx = pad + P / 2, cy = pad + P / 2;
  // colour disc = the figures' shared extent (src.spatial_filter.TOPOMAP_COLOUR_EXTENT x head radius); it contains
  // every channel; head outline, nose and ears are drawn on top at the head radius
  const dist = Z.xy.map(p => Math.hypot(p[0], p[1]));
  const mask = Z.radius * __EXTENT__, rmax = Math.max(mask, Math.max(...dist)), k = (P / 2) / rmax;
  const px = Z.xy.map(p => [cx + p[0] * k, cy - p[1] * k]);
  el.innerHTML = `<div class="ftitle">Universe ${which}: ${u.u} (${Z.bands[S.band]} Hz, n = ${R.n})</div>
     <div style="position:relative"><canvas></canvas></div>
     <p class="note" data-k="range">${rangeNote(sc)}. Channel values ${fmtv(Math.min(...v), 2)} to ${fmtv(Math.max(...v), 2)} dB.</p>`;
  const cv = el.querySelector("canvas"), g = hiDPI(cv, CW, CH);
  const r = window.devicePixelRatio || 1, PP = Math.round(P * r), img = g.createImageData(PP, PP), rr = PP / 2, mr = rr * mask / rmax;
  const tps = thinPlate(px.map(p => [(p[0] - cx) / (P / 2), (p[1] - cy) / (P / 2)]), v);
  for (let y = 0; y < PP; y++) for (let x = 0; x < PP; x++) {
    const dx = x + 0.5 - rr, dy = y + 0.5 - rr; if (dx * dx + dy * dy > mr * mr) continue;
    const val = tps(dx / rr, dy / rr);
    const col = colour(val, sc), o = 4 * (y * PP + x);
    // soft edge
    const edge = Math.max(0, Math.min(1, mr - Math.sqrt(dx * dx + dy * dy)));
    img.data[o] = col[0]; img.data[o + 1] = col[1]; img.data[o + 2] = col[2]; img.data[o + 3] = Math.round(255 * edge);
  }
  const off = document.createElement("canvas"); off.width = PP; off.height = PP; off.getContext("2d").putImageData(img, 0, 0);
  g.drawImage(off, pad, pad, P, P);
  // head outline (projection sphere radius), nose, ears
  const hr = Z.radius * k; g.strokeStyle = INK; g.lineWidth = 1.6; g.lineJoin = "round"; g.lineCap = "round";
  g.beginPath(); g.arc(cx, cy, hr, 0, 2 * Math.PI); g.stroke();
  const na = 0.11;
  g.beginPath(); g.moveTo(cx + hr * Math.sin(-na), cy - hr * Math.cos(na)); g.lineTo(cx, cy - hr * 1.09);
  g.lineTo(cx + hr * Math.sin(na), cy - hr * Math.cos(na)); g.stroke();
  [-1, 1].forEach(sg => { g.beginPath();
    g.moveTo(cx + sg * hr * 0.995, cy - hr * 0.13);
    g.bezierCurveTo(cx + sg * hr * 1.07, cy - hr * 0.16, cx + sg * hr * 1.09, cy + hr * 0.12, cx + sg * hr * 0.995, cy + hr * 0.14);
    g.stroke(); });
  g.fillStyle = "rgba(27,27,27,0.45)"; px.forEach(p => { g.beginPath(); g.arc(p[0], p[1], 1.4, 0, 2 * Math.PI); g.fill(); });
  colourbar(g, P + 2 * pad + 4, pad, P, sc);
  const tip = document.getElementById("tip");
  cv.onmousemove = e => {
    const b = cv.getBoundingClientRect(), s = CW / b.width, x = (e.clientX - b.left) * s, y = (e.clientY - b.top) * s;
    let best = -1, bd = 1e9; px.forEach((p, c) => { const d = Math.hypot(p[0] - x, p[1] - y); if (d < bd) { bd = d; best = c; } });
    if (bd > 12) { tip.style.display = "none"; return; }
    tip.textContent = `${Z.ch[best]}: ${num2(v[best])} dB, t(${R.n - 1}) = ${num2(tv[best])}`;
    tip.style.left = (e.clientX + 12) + "px"; tip.style.top = (e.clientY + 12) + "px"; tip.style.display = "block";
  };
  cv.onmouseleave = () => tip.style.display = "none";
}

function renderRef() {
  const D = DATA[S.ds], R = D.reference;
  let h = `<h2>Reference pipeline</h2><p class="cap">${esc(R.note)}.</p><table class="ro" style="font-variant-numeric:tabular-nums">`;
  const row = (lab, r) => `<tr><td style="color:#5f5f5f;padding-right:12px">${lab}</td><td><i>M</i> = ${num2(r.mean_db)} dB, ${apaT(r.t, r.df)}, ${apaP(r.p)}, <i>n</i> = ${r.n}</td></tr>`;
  if (R.primary) h += row("primary cohort", R.primary);
  if (R.full) h += row(R.primary ? "full cohort" : "reference cohort", R.full);
  document.getElementById("refcard").innerHTML = h + "</table>";
}

function renderFooter() {
  const f = ds => { const U = DATA[ds].universes, ms = U.map(u => u.mean_db), ts = U.map(u => u.t);
    return `${DATA[ds].label} (<i>n</i> = ${U[0].n}): group means <i>M</i> = ${num2(Math.min(...ms))} to ${num2(Math.max(...ms))} dB, <i>t</i>(${U[0].df}) = ${num2(Math.min(...ts))} to ${num2(Math.max(...ts))}; ${esc(DATA[ds].cohort)}.`; };
  document.getElementById("footer").innerHTML =
    `<p>Datasets: treadmill walking (StepuP); overground walking (OpenNeuro ds003039). Group-level values only.</p>
     <p>${f("stepup")}</p><p>${f("jacobsen")}</p>
     <p>Statistics: uncorrected one-sample <i>t</i>-tests of the per-participant DS &minus; swing contrast against 0, one per universe (treadmill <i>n</i> = 15, overground <i>n</i> = 14). Numbers in APA format: <i>M</i> and <i>t</i> to two decimals, <i>p</i> to three decimals without a leading zero (<i>p</i> &lt; .001 below .001).</p>
     <p>Heatmaps: channel Cz, group-mean ERSP or GPM, 8-40 Hz grid (1 Hz rows), 101 gait-cycle bins, all 27 universes (recomputed from
     the cached preprocessed recordings with the multiverse's own continuous TFR; per-participant values reproduce the stored ones).
     Display interpolated (bilinear along frequency and gait cycle); the hover readout shows the nearest grid value.</p>
     <p>Topographies: per-channel group-mean double stance &minus; swing, bands 8-12 / 13-30 / 30-40 Hz on the 8-40 Hz grid
     (inclusive 1 Hz rows); interpolation between channels is for display only.</p>
     <p>Colour scales: the default colour map ("auto") is the manuscript's: matplotlib RdBu_r, blue negative, red positive, white = 0, for
     ERSP, GPM and topographies, with a symmetric range: "Per map (robust)" = &plusmn; the 98th percentile of |values| of the displayed map
     (heatmap grid or topography channels); "Shared" = &plusmn; the 98th percentile of |values| pooled over the 27 universes of the dataset
     (same map type or band); "Fixed" = the entered &plusmn; value. Values beyond the range are shown at the end colour; the hover readout
     shows the true value. If viridis or magma is chosen, the range is the 2nd-98th percentile (a map whose minority sign covers
     &lt; 5 % of its values is then treated as one-signed).</p>
     <p>Gait events: RHS right heel strike, LTO left toe-off, LHS left heel strike, RTO right toe-off. Double stance = RHS to LTO and
     LHS to RTO; swing = LTO to LHS and RTO to RHS. Phase-strip labels as in the manuscript figures: DS (double stance), LLS (left leg swing, LTO to LHS; right limb in
     single support) and RLS (right leg swing, RTO to the next RHS; left limb in single support).</p>
     <p>Archive DOI: [to be added]</p><p>Code repository: <a href="https://github.com/neurogeriatricskiel/betaGaitMultiverse">https://github.com/neurogeriatricskiel/betaGaitMultiverse</a></p>
     <p>This page online: <a href="https://neurogeriatricskiel.github.io/betaGaitMultiverse/explorer/multiverse_explorer.html">https://neurogeriatricskiel.github.io/betaGaitMultiverse/explorer/multiverse_explorer.html</a></p>
     <div class="refs"><p class="refs-h">References</p>
     <p class="ref">Burkhardt, M., &amp; Gießing, C. (2026). The Comet Toolbox: Improving robustness in network neuroscience through multiverse analysis. <i>Imaging Neuroscience</i>, <i>4</i>, IMAG.a.1122. <a href="https://doi.org/10.1162/imag.a.1122">https://doi.org/10.1162/imag.a.1122</a></p>
     <p class="ref">Jacobsen, N. S. J., Blum, S., Scanlon, J. E. M., Witt, K., &amp; Debener, S. (2022). Mobile electroencephalography captures differences of walking over even and uneven terrain but not of single and dual-task gait. <i>Frontiers in Sports and Active Living</i>, <i>4</i>, 945341. <a href="https://doi.org/10.3389/fspor.2022.945341">https://doi.org/10.3389/fspor.2022.945341</a></p>
     <p class="ref">Jacobsen, N., Blum, S., Witt, K., Debener, S., &amp; Scanlon, J. (2025). <i>Free walking study</i> (Version 1.0.2) [Data set]. OpenNeuro. <a href="https://doi.org/10.18112/openneuro.ds003039.v1.0.2">https://doi.org/10.18112/openneuro.ds003039.v1.0.2</a></p>
     <p class="ref">Steegen, S., Tuerlinckx, F., Gelman, A., &amp; Vanpaemel, W. (2016). Increasing transparency through a multiverse analysis. <i>Perspectives on Psychological Science</i>, <i>11</i>(5), 702&ndash;712. <a href="https://doi.org/10.1177/1745691616658637">https://doi.org/10.1177/1745691616658637</a></p>
     <p class="ref">van Leeuwen, A. M., Welzel, J., D’Ascanio, I., Lang, C., Vinod, V., Görrisen, P., Geritz, J., Hansen, C., Gazit, E., Tov, S. S., Prusak, R., Casadei, I., Contri, A., Tampellini, F., Pellicciari, L., Lopane, G., Buonaura, G. C., Palmerini, L., Zahid, N., . . . van Dieën, J. H. (2026). Steps against the burden of Parkinson's disease (StepuP): Protocol of a randomized controlled trial elucidating the biomechanical and neurophysiological mechanisms of a speed dependent treadmill training intervention. <i>PLOS ONE</i>, <i>21</i>(6), e0348957. <a href="https://doi.org/10.1371/journal.pone.0348957">https://doi.org/10.1371/journal.pone.0348957</a></p>
     <p class="ref">Data access: overground, public OpenNeuro dataset ds003039, version 1.0.2; treadmill (StepuP), not publicly available until the project is completed.</p></div><!--/refs-->`;
}

function render() {
  const D = DATA[S.ds];
  seg("c-ds", [["stepup", "Treadmill"], ["jacobsen", "Overground"]], S.ds, v => S.ds = v);
  seg("c-cmp", [[false, "single"], [true, "compare two"]], S.cmp, v => S.cmp = v);
  seg("c-map", [["ersp", "ERSP"], ["gpm", "GPM"]], S.map, v => S.map = v);
  seg("c-scale", Object.entries(SCALEL), S.scale, v => S.scale = v);
  seg("c-band", D.rc.bands.map((b, i) => [i, b + " Hz"]), S.band, v => S.band = v);
  document.getElementById("fixedbox").classList.toggle("off", S.scale !== "fixed");
  document.getElementById("c-cmap").value = S.cmap;
  ["A", "B"].forEach(w => {
    const p = w.toLowerCase();
    seg(p + "-hp", HP.map(x => [x, x + " Hz"]), S[w].hp, v => S[w].hp = v);
    seg(p + "-asr", ASR.map(x => [x, ASRL[x]]), S[w].asr, v => S[w].asr = v);
    seg(p + "-ic", IC.map(x => [x, x]), S[w].ic, v => S[w].ic = v);
  });
  document.body.classList.toggle("cmp", S.cmp);
  document.getElementById("readouts").classList.toggle("two", S.cmp);
  document.getElementById("topos").classList.toggle("two", S.cmp);
  document.getElementById("hm-title").textContent = `Cz heatmap (${S.map === "ersp" ? "ERSP, dB re standing" : "GPM, ERSP minus its gait-cycle mean, dB"})`;
  document.getElementById("hm-cap").textContent = `Channel Cz, group mean, 8-40 Hz, 101 gait-cycle bins; display interpolated. Colour scale: ${SCALEL[S.scale]}` +
    (S.scale === "fixed" ? ` ${S.fixed} dB` : "") + (S.cmp && S.scale !== "robust" ? " (same range for A and B)." : (S.cmp ? " (each map its own range)." : "."));
  renderOverview(); renderReadout("A"); renderHeatmap("A"); renderTopo("A");
  if (S.cmp) { renderReadout("B"); renderHeatmap("B"); renderTopo("B"); }
  renderRef(); renderFooter();
}
document.getElementById("c-cmap").onchange = e => { S.cmap = e.target.value; render(); };
document.getElementById("c-fixed").onchange = e => { const x = +e.target.value; if (x > 0) { S.fixed = x; S.scale = "fixed"; } render(); };

// optional state from the URL hash, e.g. #ds=jacobsen&u=16&cmp=21&map=gpm&scale=shared&cmap=magma&band=0&fixed=1.5
(function () {
  const q = new URLSearchParams(location.hash.slice(1));
  if (q.get("ds") in DATA) S.ds = q.get("ds");
  const pick = k => { const u = DATA[S.ds].universes.find(x => x.u === +q.get(k)); return u ? selOf(u) : null; };
  if (pick("u")) S.A = pick("u");
  if (pick("cmp")) { S.B = pick("cmp"); S.cmp = true; }
  if (q.get("map") === "gpm") S.map = "gpm";
  if (q.get("scale") in SCALEL) S.scale = q.get("scale");
  if (q.get("scale") === "each") S.scale = "robust";
  if (["auto", "viridis", "magma", "bwr"].includes(q.get("cmap"))) S.cmap = q.get("cmap");
  if (["0", "1", "2"].includes(q.get("band"))) S.band = +q.get("band");
  if (+q.get("fixed") > 0) { S.fixed = +q.get("fixed"); document.getElementById("c-fixed").value = S.fixed; }
})();
render();
</script>
</body>
</html>
"""
html = TEMPLATE.replace("__DATA_LINE__", data_line).replace("__CMAPS__", json.dumps(CMAPS, separators=(",", ":")))
html = html.replace("__EXTENT__", repr(float(TOPOMAP_COLOUR_EXTENT)))
import os
out = Path(os.environ.get("OUT_HTML", HTML))
out.write_text(html, encoding="utf-8")
new_line = next(l for l in html.splitlines() if l.startswith("const DATA = "))
h0, h1 = hashlib.sha256(data_line.encode()).hexdigest(), hashlib.sha256(new_line.encode()).hexdigest()
print(f"{out.name}: {len(html.encode()) / 1e6:.3f} MB; embedded data line identical: {h0 == h1} (sha256 {h0[:16]})")
