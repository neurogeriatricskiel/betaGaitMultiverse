"""Explorer STEP 3: single self-contained HTML (inline CSS/JS, no external network), from bundles/<ds>.json.
Output: explorer/multiverse_explorer.html
"""
import json
from pathlib import Path

import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import DATA, WORK  # noqa: E402

OUT = WORK
OUT.mkdir(parents=True, exist_ok=True)
data = {ds: json.loads((DATA / "bundles" / f"{ds}.json").read_text(encoding="utf-8")) for ds in ("stepup", "jacobsen")}

TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Beta gait multiverse explorer</title>
<style>
:root { --surface:#ffffff; --panel:#f7f7f7; --ink:#191919; --ink2:#666666; --line:#e2e2e2; --accent:#257de0; }
* { box-sizing: border-box; }
body { margin:0; font:14px/1.45 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif; color:var(--ink); background:var(--surface); }
header { padding:16px 24px 8px; border-bottom:1px solid var(--line); }
h1 { font-size:20px; margin:0 0 4px; }
.sub { color:var(--ink2); font-size:13px; }
main { padding:12px 24px 24px; max-width:1500px; }
.bar { display:flex; flex-wrap:wrap; gap:18px; align-items:flex-end; margin:10px 0 14px; }
.ctl label { display:block; font-size:12px; color:var(--ink2); margin-bottom:3px; }
.seg { display:inline-flex; border:1px solid var(--line); border-radius:6px; overflow:hidden; }
.seg button { border:0; background:var(--surface); padding:5px 10px; font:inherit; color:var(--ink); cursor:pointer; border-right:1px solid var(--line); }
.seg button:last-child { border-right:0; }
.seg button.on { background:var(--accent); color:#fff; }
.seg button:focus-visible { outline:2px solid var(--ink); outline-offset:-2px; }
.grid2 { display:grid; grid-template-columns: 470px minmax(0, 1fr); gap:20px; align-items:start; }
.card { background:var(--panel); border:1px solid var(--line); border-radius:8px; padding:12px 14px; }
.card h2 { font-size:14px; margin:0 0 8px; }
.ov { border-collapse:separate; border-spacing:3px; }
.ov th { font-weight:500; color:var(--ink2); font-size:11.5px; padding:2px 2px; white-space:nowrap; }
.ov td { padding:0; }
.cell { display:flex; gap:2px; }
.tile { width:40px; height:40px; border-radius:4px; display:flex; flex-direction:column; align-items:center; justify-content:center;
        font-size:10.5px; cursor:pointer; border:2px solid transparent; position:relative; }
.tile .v { font-weight:600; font-size:11px; }
.tile.selA { border-color:#191919; }
.tile.selB { border-color:#191919; border-style:dashed; }
.tile .tag { position:absolute; top:-1px; right:1px; font-size:9px; }
.legend { font-size:12px; color:var(--ink2); margin-top:6px; }
.readouts { display:grid; grid-template-columns:1fr; gap:12px; }
.readouts.two { grid-template-columns:1fr 1fr; }
.ro table { border-collapse:collapse; font-variant-numeric:tabular-nums; }
.ro td { padding:2px 10px 2px 0; }
.ro td:first-child { color:var(--ink2); }
.badge { display:inline-block; font-size:11px; padding:1px 6px; border-radius:10px; background:#191919; color:#fff; margin-left:6px; }
.hm { position:relative; }
.hm canvas { display:block; width:100%; height:auto; }
.readouts > .card { min-width:0; }
.note { color:var(--ink2); font-size:12.5px; }
.jump button { margin:4px 6px 0 0; border:1px solid var(--line); background:var(--surface); border-radius:6px; padding:3px 8px; cursor:pointer; font:inherit; font-size:12px; }
#tip { position:fixed; pointer-events:none; background:#191919; color:#fff; font-size:12px; padding:4px 7px; border-radius:4px; display:none; z-index:5; }
.placeholder { border:1px dashed #bbb; border-radius:8px; padding:18px; color:var(--ink2); text-align:center; }
footer { border-top:1px solid var(--line); padding:12px 24px 24px; color:var(--ink2); font-size:12.5px; }
footer p { margin:3px 0; }
.bside { display:none; }
.cmp .bside { display:block; }
</style>
</head>
<body>
<header>
  <h1>Beta (13-30 Hz) double stance &minus; swing: multiverse explorer</h1>
  <div class="sub">27 preprocessing universes per dataset (high-pass &times; ASR &times; ICLabel rule). Headline = Cz-ROI
  (linear distance weights) beta ERSP, double stance minus swing, dB; group mean and uncorrected one-sample t-test.</div>
</header>
<main>
  <div class="bar">
    <div class="ctl"><label>Dataset</label><div class="seg" id="c-ds"></div></div>
    <div class="ctl"><label>View</label><div class="seg" id="c-cmp"></div></div>
    <div class="ctl"><label>Heatmap</label><div class="seg" id="c-map"></div></div>
    <div class="ctl"><label>Colour scale</label><div class="seg" id="c-scale"></div></div>
  </div>
  <div class="grid2">
    <div>
      <div class="card">
        <h2>Universe A</h2>
        <div class="ctl"><label>High-pass</label><div class="seg" id="a-hp"></div></div>
        <div class="ctl" style="margin-top:6px"><label>ASR</label><div class="seg" id="a-asr"></div></div>
        <div class="ctl" style="margin-top:6px"><label>ICLabel rule</label><div class="seg" id="a-ic"></div></div>
        <div class="bside" style="margin-top:12px">
          <h2>Universe B</h2>
          <div class="ctl"><label>High-pass</label><div class="seg" id="b-hp"></div></div>
          <div class="ctl" style="margin-top:6px"><label>ASR</label><div class="seg" id="b-asr"></div></div>
          <div class="ctl" style="margin-top:6px"><label>ICLabel rule</label><div class="seg" id="b-ic"></div></div>
        </div>
      </div>
      <div class="card" style="margin-top:12px">
        <h2>All 27 headline effects (dB)</h2>
        <table class="ov" id="ov"></table>
        <div class="legend" id="ov-legend"></div>
      </div>
    </div>
    <div>
      <div class="readouts" id="readouts">
        <div class="card ro" id="ro-A"></div>
        <div class="card ro bside" id="ro-B"></div>
      </div>
      <div class="readouts" id="maps" style="margin-top:12px">
        <div class="card" id="hm-A"></div>
        <div class="card bside" id="hm-B"></div>
      </div>
      <div class="card" style="margin-top:12px">
        <h2>DS &minus; swing topography</h2>
        <div class="placeholder">topographies: in preparation</div>
      </div>
      <div class="card" style="margin-top:12px" id="refcard"></div>
    </div>
  </div>
</main>
<footer id="footer"></footer>
<div id="tip"></div>
<script>
const DATA = __DATA__;
const HP = [0.5, 1, 2], ASR = ["off", "sd20", "sd3"], IC = ["conservative", "balanced", "liberal"];
const ASRL = {off: "off", sd20: "SD 20", sd3: "SD 3"};
const S = {ds: "stepup", cmp: false, map: "ersp", scale: "shared", A: {hp: 1, asr: "off", ic: "balanced"}, B: {hp: 2, asr: "sd3", ic: "conservative"}};

function uOf(ds, sel) { return DATA[ds].universes.find(u => u.hp === sel.hp && u.asr === sel.asr && u.ic === sel.ic); }
function selOf(u) { return {hp: u.hp, asr: u.asr, ic: u.ic}; }
function fmt(x, d) { return (x >= 0 ? "+" : "−") + Math.abs(x).toFixed(d); }
function fmtp(p) { return p < 1e-3 ? p.toExponential(2) : p.toPrecision(3); }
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

// colour: diverging blue - neutral grey - red; sequential blue for magnitudes
const NEG = [37, 125, 224], MID = [236, 236, 236], POS = [236, 70, 71];
function mix(a, b, t) { return a.map((x, i) => Math.round(x + (b[i] - x) * t)); }
function div(v, lim) { const t = Math.max(-1, Math.min(1, v / lim)); return t < 0 ? mix(MID, NEG, -t) : mix(MID, POS, t); }
const SEQ0 = [222, 236, 251], SEQ1 = [12, 74, 150];
function seq(v, lo, hi) { return mix(SEQ0, SEQ1, Math.max(0, Math.min(1, (v - lo) / (hi - lo)))); }
function rgb(c) { return `rgb(${c[0]},${c[1]},${c[2]})`; }
function inkOn(c) { return (0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]) > 150 ? "#191919" : "#ffffff"; }

function renderOverview() {
  const D = DATA[S.ds], uA = uOf(S.ds, S.A), uB = S.cmp ? uOf(S.ds, S.B) : null;
  const ms = D.universes.map(u => u.mean_db), lo = Math.min(...ms), hi = Math.max(...ms);
  const zoomU = new Set(D.zoom.maps.map(m => m.u));
  let h = "<tr><th></th>" + HP.map(x => `<th>HP ${x} Hz</th>`).join("") + "</tr>";
  ASR.forEach(a => {
    h += `<tr><th style="text-align:right">ASR ${ASRL[a]}</th>`;
    HP.forEach(hp => {
      h += "<td><div class='cell'>";
      IC.forEach(ic => {
        const u = uOf(S.ds, {hp, asr: a, ic}), c = seq(u.mean_db, lo, hi);
        const cls = ["tile"]; if (u === uA) cls.push("selA"); if (uB && u === uB) cls.push("selB");
        const tag = (D.reference.in_grid && u.u === D.reference.u ? "★" : "") + (zoomU.has(u.u) ? "■" : "");
        h += `<div class="${cls.join(" ")}" data-u="${u.u}" style="background:${rgb(c)};color:${inkOn(c)}"
               title="universe ${u.u}: HP ${u.hp} Hz, ASR ${ASRL[u.asr]}, ${u.ic}; ${fmt(u.mean_db, 3)} dB, t(${u.df}) = ${u.t.toFixed(2)}">
               <span class="tag">${tag}</span><span class="v">${fmt(u.mean_db, 2)}</span><span>${u.ic.slice(0, 3)}</span></div>`;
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
  document.getElementById("ov-legend").innerHTML =
    `Rows ASR, columns high-pass; within each cell the three tiles are the ICLabel rules (con / bal / lib). Colour: group mean,
     light ${fmt(lo, 2)} to dark ${fmt(hi, 2)} dB. Solid outline = universe A` + (S.cmp ? ", dashed = universe B (shift-click to set B)" : "") +
    `. ★ = reference pipeline` + (D.reference.in_grid ? "" : " (overground: not in the grid, see below)") +
    `. ■ = heatmap stored (lowest / median / highest universe).`;
}

function renderReadout(which) {
  const D = DATA[S.ds], u = uOf(S.ds, S[which]);
  const isRef = D.reference.in_grid && u.u === D.reference.u;
  document.getElementById("ro-" + which).innerHTML =
    `<h2>Universe ${which}: <span data-k="u">${u.u}</span>${isRef ? '<span class="badge">reference pipeline</span>' : ""}</h2>
     <table data-universe="${u.u}" data-mean="${u.mean_db}" data-t="${u.t}" data-p="${u.p}" data-n="${u.n}">
     <tr><td>settings</td><td>high-pass ${u.hp} Hz, ASR ${ASRL[u.asr]}, ICLabel ${u.ic}</td></tr>
     <tr><td>headline effect</td><td><b data-k="mean">${fmt(u.mean_db, 3)}</b> dB (95 % CI ${fmt(u.ci[0], 3)} to ${fmt(u.ci[1], 3)})</td></tr>
     <tr><td>t</td><td>t(<span data-k="df">${u.df}</span>) = <span data-k="t">${u.t.toFixed(3)}</span></td></tr>
     <tr><td>p (uncorrected)</td><td data-k="p">${fmtp(u.p)}</td></tr>
     <tr><td>n</td><td data-k="n">${u.n}</td></tr></table>`;
}

function mapLimits(D) {
  const vals = D.zoom.maps.map(m => mapValues(m));
  const lims = vals.map(v => Math.max(...v.flat().map(Math.abs)));
  return {shared: Math.max(...lims), each: lims};
}
function mapValues(m) {
  if (S.map === "ersp") return m.ersp;
  return m.ersp.map(row => { const mu = row.reduce((a, b) => a + b, 0) / row.length; return row.map(x => x - mu); });
}

function renderHeatmap(which) {
  const D = DATA[S.ds], u = uOf(S.ds, S[which]), Z = D.zoom, el = document.getElementById("hm-" + which);
  const k = Z.maps.findIndex(m => m.u === u.u);
  const head = `<h2>Heatmap, universe ${which} (${S.map === "ersp" ? "ERSP" : "GPM"})</h2>`;
  if (k < 0) {
    el.innerHTML = head + `<p class="note">Heatmaps are stored for three universes of this dataset only (lowest, median and
      highest headline effect). Universe ${u.u} has no stored map.</p><div class="jump">` +
      Z.maps.map(m => `<button type="button" data-u="${m.u}">${m.label} universe (${m.u})</button>`).join("") + "</div>";
    el.querySelectorAll("button").forEach(b => b.onclick = () => { S[which] = selOf(D.universes.find(x => x.u === +b.dataset.u)); render(); });
    return;
  }
  const m = Z.maps[k], V = mapValues(m), L = mapLimits(D), lim = S.scale === "shared" ? L.shared : L.each[k];
  const W = 520, H = 230, padL = 40, padB = 30, padT = 8, padR = 70;
  el.innerHTML = head + `<div class="note">${m.label} universe (${m.u}), n = ${m.n}; ROI-weighted (Cz-centred linear weights), 8-40 Hz;
     ${S.map === "ersp" ? "dB re standing" : "GPM = ERSP minus its mean over the gait cycle (per frequency)"}.
     Dashed lines: LTO ${Z.anchors[0]} %, LHS ${Z.anchors[1]} %, RTO ${Z.anchors[2]} % (this dataset's multiverse anchors).</div>
     <div class="hm"><canvas width="${W + padL + padR}" height="${H + padT + padB}"></canvas></div>`;
  const cv = el.querySelector("canvas"), g = cv.getContext("2d");
  const nf = V.length, nb = V[0].length, cw = W / nb, ch = H / nf;
  for (let i = 0; i < nf; i++) for (let j = 0; j < nb; j++) {
    g.fillStyle = rgb(div(V[i][j], lim)); g.fillRect(padL + j * cw, padT + H - (i + 1) * ch, Math.ceil(cw), Math.ceil(ch));
  }
  g.strokeStyle = "#191919"; g.setLineDash([4, 3]); g.lineWidth = 1.2;
  Z.anchors.forEach(a => { const x = padL + a / 100 * W; g.beginPath(); g.moveTo(x, padT); g.lineTo(x, padT + H); g.stroke(); });
  g.setLineDash([]); g.fillStyle = "#666"; g.font = "11px system-ui, sans-serif"; g.textAlign = "center";
  [0, 25, 50, 75, 100].forEach(p => g.fillText(p + " %", padL + p / 100 * W, padT + H + 14));
  g.fillText("gait cycle (right heel strike to right heel strike)", padL + W / 2, padT + H + 27);
  g.textAlign = "right";
  [8, 13, 20, 30, 40].forEach(f => { const i = Z.freqs.indexOf(f); if (i >= 0) g.fillText(f, padL - 5, padT + H - (i + 0.5) * ch + 4); });
  g.save(); g.translate(10, padT + H / 2); g.rotate(-Math.PI / 2); g.textAlign = "center"; g.fillText("Hz", 0, 0); g.restore();
  // colour bar
  const bx = padL + W + 18;
  for (let y = 0; y < H; y++) { g.fillStyle = rgb(div(lim * (1 - 2 * y / H), lim)); g.fillRect(bx, padT + y, 12, 1); }
  g.textAlign = "left"; g.fillStyle = "#666";
  g.fillText(fmt(lim, 2), bx + 15, padT + 9); g.fillText("0", bx + 15, padT + H / 2 + 4); g.fillText(fmt(-lim, 2), bx + 15, padT + H);
  g.fillText("dB", bx, padT + H + 14);
  const tip = document.getElementById("tip");
  cv.onmousemove = ev => {
    const r = cv.getBoundingClientRect(), sc = cv.width / r.width;
    const x = (ev.clientX - r.left) * sc - padL, y = (ev.clientY - r.top) * sc - padT;
    if (x < 0 || x >= W || y < 0 || y >= H) { tip.style.display = "none"; return; }
    const j = Math.floor(x / cw), i = nf - 1 - Math.floor(y / ch);
    tip.textContent = `${Z.freqs[i]} Hz, ${(j / (nb - 1) * 100).toFixed(0)} % cycle: ${fmt(V[i][j], 2)} dB`;
    tip.style.left = (ev.clientX + 12) + "px"; tip.style.top = (ev.clientY + 12) + "px"; tip.style.display = "block";
  };
  cv.onmouseleave = () => tip.style.display = "none";
}

function renderRef() {
  const D = DATA[S.ds], R = D.reference;
  let h = `<h2>Reference pipeline</h2><p class="note">${esc(R.note)}.</p><table class="ro" style="font-variant-numeric:tabular-nums">`;
  const row = (lab, r) => `<tr><td style="color:#666;padding-right:10px">${lab}</td><td>${fmt(r.mean_db, 3)} dB, t(${r.df}) = ${r.t.toFixed(3)}, p = ${fmtp(r.p)}, n = ${r.n}</td></tr>`;
  if (R.primary) h += row("primary cohort", R.primary);
  if (R.full) h += row(R.primary ? "full cohort" : "reference cohort", R.full);
  document.getElementById("refcard").innerHTML = h + "</table>";
}

function renderFooter() {
  const f = ds => { const U = DATA[ds].universes, ms = U.map(u => u.mean_db), ts = U.map(u => u.t);
    return `${DATA[ds].label}: group means ${fmt(Math.min(...ms), 3)} to ${fmt(Math.max(...ms), 3)} dB, t ${Math.min(...ts).toFixed(2)} to ${Math.max(...ts).toFixed(2)}, n = ${U[0].n}; ${esc(DATA[ds].cohort)}.`; };
  document.getElementById("footer").innerHTML =
    `<p>Datasets: treadmill walking (stepUpAms); overground walking (OpenNeuro ds003039). Group-level values only.</p>
     <p>${f("stepup")}</p><p>${f("jacobsen")}</p>
     <p>Statistics: uncorrected one-sample t-tests of the per-participant DS &minus; swing contrast against 0, one per universe.</p>
     <p>Heatmaps: three stored universes per dataset (lowest, median, highest), ROI-weighted, 8-40 Hz. Topographies: in preparation.</p>
     <p>Archive DOI: [to be added]</p><p>Code repository: [repository URL to be added]</p>`;
}

function render() {
  const D = DATA[S.ds];
  seg("c-ds", [["stepup", "Treadmill"], ["jacobsen", "Overground"]], S.ds, v => S.ds = v);
  seg("c-cmp", [[false, "single"], [true, "compare two"]], S.cmp, v => S.cmp = v);
  seg("c-map", [["ersp", "ERSP"], ["gpm", "GPM"]], S.map, v => S.map = v);
  seg("c-scale", [["shared", "shared"], ["each", "per universe"]], S.scale, v => S.scale = v);
  ["A", "B"].forEach(w => {
    const p = w.toLowerCase();
    seg(p + "-hp", HP.map(x => [x, x + " Hz"]), S[w].hp, v => S[w].hp = v);
    seg(p + "-asr", ASR.map(x => [x, ASRL[x]]), S[w].asr, v => S[w].asr = v);
    seg(p + "-ic", IC.map(x => [x, x]), S[w].ic, v => S[w].ic = v);
  });
  document.body.classList.toggle("cmp", S.cmp);
  document.getElementById("readouts").classList.toggle("two", S.cmp);
  document.getElementById("maps").classList.toggle("two", S.cmp);
  renderOverview(); renderReadout("A"); renderHeatmap("A");
  if (S.cmp) { renderReadout("B"); renderHeatmap("B"); }
  renderRef(); renderFooter();
}

// optional state from the URL hash, e.g. #ds=jacobsen&u=16&cmp=21&map=gpm
(function () {
  const q = new URLSearchParams(location.hash.slice(1));
  if (q.get("ds") in DATA) S.ds = q.get("ds");
  const pick = k => { const u = DATA[S.ds].universes.find(x => x.u === +q.get(k)); return u ? selOf(u) : null; };
  if (pick("u")) S.A = pick("u");
  if (pick("cmp")) { S.B = pick("cmp"); S.cmp = true; }
  if (q.get("map") === "gpm") S.map = "gpm";
  if (q.get("scale") === "each") S.scale = "each";
})();
render();
</script>
</body>
</html>
"""
html = TEMPLATE.replace("__DATA__", json.dumps(data, separators=(",", ":")))
(OUT / "multiverse_explorer_v1_stored_only.html").write_text(html, encoding="utf-8")
print(f"multiverse_explorer.html: {len(html.encode('utf-8')) / 1e6:.3f} MB")
