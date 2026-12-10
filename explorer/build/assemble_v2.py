"""Explorer page, intermediate v2 (was recompute/scripts/rc_explorer.py; usage: python assemble_v2.py [out.html]).
Original STEP 5: explorer v2 = v1 + topography panel + Cz ERSP / GPM heatmaps for all 27 universes (recomputed, group level).

Keeps the v1 file as explorer/multiverse_explorer_v1_stored_only.html (copied once, never overwritten), then writes
explorer/multiverse_explorer.html from the v1 template (explorer/build/build.py, read as text, not executed) with these changes:
  - heatmap card: Cz group ERSP / GPM for every universe (recompute/export_<ds>.json), 8-40 Hz grid, 101 bins
  - topography panel: per-channel group-mean DS - swing, bands 8-12 / 13-30 / 30-40 Hz; channel positions = the
    mne.viz.plot_topomap projection with TOPOMAP_SPHERE used in our topography figures; colour scale shared over the
    27 universes of the dataset (per band) or per universe (the page's "Colour scale" control)
  - readout: the ROI variants (no-frontal, narrow, Cz alone) added below the headline
  - footer: heatmaps are Cz; bands 8-12 / 13-30 / 30-40 Hz on the 8-40 Hz grid
Run only when recompute/controls.json says all_passed (the driver checks this).
"""
import json
import os
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import DATA, WORK  # noqa: E402

RC = DATA
OUTF = Path(sys.argv[1]) if len(sys.argv) > 1 else WORK / "multiverse_explorer_v2.html"
ctrl = json.loads((RC / "controls.json").read_text(encoding="utf-8"))
if not ctrl.get("all_passed"):
    sys.exit("controls not all passed; page not built")
TEST_OUT = None
src = (Path(__file__).resolve().parent / "build.py").read_text(encoding="utf-8")
T = re.search(r'TEMPLATE = r"""(.*?)"""\nhtml = ', src, flags=re.S).group(1)
data = {ds: json.loads((DATA / "bundles" / f"{ds}.json").read_text(encoding="utf-8")) for ds in ("stepup", "jacobsen")}
for ds in data:
    if TEST_OUT and not (RC / f"export_{ds}.json").exists():
        ds_src = next(RC.glob("export_*.json"))
        e = json.loads(ds_src.read_text(encoding="utf-8"))
        e["universes"] = []
    else:
        e = json.loads((RC / f"export_{ds}.json").read_text(encoding="utf-8"))
    data[ds]["rc"] = dict(freqs=e["freqs_hz"], anchors=e["anchors_pct"], ch=e["ch_names"], xy=e["xy"], radius=e["head_radius"],
                          bands=e["bands_hz"], u={str(x["u"]): {k: x[k] for k in ("n", "tests", "cz_ersp", "cz_gpm", "band_dssw", "band_t")}
                                                 for x in e["universes"]})


def rep(old, new, count=1):
    global T
    assert T.count(old) == count, (old[:60], T.count(old))
    T = T.replace(old, new)


# --- topography card (replaces the placeholder) ---
rep("""      <div class="card" style="margin-top:12px">
        <h2>DS &minus; swing topography</h2>
        <div class="placeholder">topographies: in preparation</div>
      </div>""",
    """      <div class="card" style="margin-top:12px">
        <h2>DS &minus; swing topography (group mean, dB)</h2>
        <div class="ctl"><label>Band</label><div class="seg" id="c-band"></div></div>
        <div class="readouts" id="topos" style="margin-top:8px">
          <div id="tp-A"></div>
          <div class="bside" id="tp-B"></div>
        </div>
      </div>""")
rep('const S = {ds: "stepup", cmp: false, map: "ersp", scale: "shared",', 'const S = {ds: "stepup", cmp: false, map: "ersp", scale: "shared", band: 1,')
rep("const zoomU = new Set(D.zoom.maps.map(m => m.u));", "const zoomU = new Set();")
rep(""". ■ = heatmap stored (lowest / median / highest universe).`;""", """. Cz heatmaps and topographies are available for all 27 universes.`;""")
# readout: ROI variants
rep("""     <tr><td>n</td><td data-k="n">${u.n}</td></tr></table>`;""",
    """     <tr><td>n</td><td data-k="n">${u.n}</td></tr>` + variantRows(u) + `</table>`;""")

# --- heatmap + topography functions (replace v1 mapLimits .. renderHeatmap) ---
a, b = T.index("function mapLimits(D) {"), T.index("function renderRef() {")
NEWF = r"""
const VARL = {nofrontal: "no-frontal ROI (Fp*/AF* removed)", narrow: "narrow ROI (5 nearest Cz)", cz: "Cz alone"};
function variantRows(u) {
  const R = DATA[S.ds].rc.u[u.u]; if (!R) return "";
  return Object.keys(VARL).map(k => { const x = R.tests[k];
    return `<tr><td>${VARL[k]}</td><td><span data-k="${k}-mean">${fmt(x.mean_db, 3)}</span> dB, t(${R.n - 1}) = <span data-k="${k}-t">${x.t.toFixed(3)}</span>, p = ${fmtp(x.p)}</td></tr>`; }).join("");
}
function czMap(R) { return S.map === "ersp" ? R.cz_ersp : R.cz_gpm; }
function absMax(a) { let m = 0; a.forEach(r => r.forEach(v => { if (Math.abs(v) > m) m = Math.abs(v); })); return m; }

function renderHeatmap(which) {
  const D = DATA[S.ds], u = uOf(S.ds, S[which]), Z = D.rc, R = Z.u[u.u], el = document.getElementById("hm-" + which);
  const head = `<h2>Cz heatmap, universe ${which} (${S.map === "ersp" ? "ERSP" : "GPM"})</h2>`;
  if (!R) { el.innerHTML = head + `<p class="note">Universe ${u.u}: no recomputed map.</p>`; return; }
  const V = czMap(R);
  const lim = S.scale === "shared" ? Math.max(...Object.values(Z.u).map(r => absMax(czMap(r)))) : absMax(V);
  const W = 520, H = 230, padL = 40, padB = 30, padT = 8, padR = 70;
  el.innerHTML = head + `<div class="note">Universe ${u.u}, n = ${R.n}; channel Cz, 8-40 Hz;
     ${S.map === "ersp" ? "dB re standing" : "GPM = ERSP minus its mean over the gait cycle (per frequency)"};
     colour scale ${S.scale === "shared" ? "shared across the 27 universes" : "this universe"}.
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
    tip.textContent = `Cz, ${Z.freqs[i]} Hz, ${(j / (nb - 1) * 100).toFixed(0)} % cycle: ${fmt(V[i][j], 2)} dB`;
    tip.style.left = (ev.clientX + 12) + "px"; tip.style.top = (ev.clientY + 12) + "px"; tip.style.display = "block";
  };
  cv.onmouseleave = () => tip.style.display = "none";
}

function renderTopo(which) {
  const D = DATA[S.ds], u = uOf(S.ds, S[which]), Z = D.rc, R = Z.u[u.u], el = document.getElementById("tp-" + which);
  if (!R) { el.innerHTML = `<p class="note">Universe ${u.u}: no recomputed topography.</p>`; return; }
  const v = R.band_dssw[S.band], tv = R.band_t[S.band];
  const lim = S.scale === "shared" ? Math.max(...Object.values(Z.u).map(r => Math.max(...r.band_dssw[S.band].map(Math.abs))))
                                   : Math.max(...v.map(Math.abs));
  const P = 300, pad = 34, cx = P / 2 + pad, cy = P / 2 + pad;
  const rmax = Math.max(Z.radius, ...Z.xy.map(p => Math.hypot(p[0], p[1]))) * 1.04, sc = (P / 2) / rmax;
  const px = Z.xy.map(p => [cx + p[0] * sc, cy - p[1] * sc]);
  el.innerHTML = `<div class="note">Universe ${which}: ${u.u}, n = ${R.n}; ${Z.bands[S.band]} Hz; colour scale ${S.scale === "shared" ? "shared across the 27 universes (this band)" : "this universe"};
     range ${fmt(Math.min(...v), 2)} to ${fmt(Math.max(...v), 2)} dB.</div>
     <div class="hm" style="max-width:420px"><canvas width="${P + 2 * pad + 60}" height="${P + 2 * pad}"></canvas></div>`;
  const cv = el.querySelector("canvas"), g = cv.getContext("2d");
  const img = g.createImageData(P, P), rr = P / 2;
  for (let y = 0; y < P; y++) for (let x = 0; x < P; x++) {
    const dx = x - rr, dy = y - rr; if (dx * dx + dy * dy > rr * rr) continue;
    let sw = 0, s = 0, hit = -1;
    for (let k = 0; k < px.length; k++) {
      const ex = px[k][0] - pad - x, ey = px[k][1] - pad - y, d2 = ex * ex + ey * ey;
      if (d2 < 0.25) { hit = k; break; }
      const w = 1 / d2; sw += w; s += w * v[k];
    }
    const val = hit >= 0 ? v[hit] : s / sw, c = div(val, lim), o = 4 * (y * P + x);
    img.data[o] = c[0]; img.data[o + 1] = c[1]; img.data[o + 2] = c[2]; img.data[o + 3] = 255;
  }
  g.putImageData(img, pad, pad);
  // head outline (radius of the projection sphere), nose, ears
  const hr = Z.radius * sc; g.strokeStyle = "#191919"; g.lineWidth = 1.5;
  g.beginPath(); g.arc(cx, cy, hr, 0, 2 * Math.PI); g.stroke();
  g.beginPath(); g.moveTo(cx - 0.09 * hr, cy - 0.995 * hr); g.lineTo(cx, cy - 1.12 * hr); g.lineTo(cx + 0.09 * hr, cy - 0.995 * hr); g.stroke();
  [-1, 1].forEach(sg => { g.beginPath(); g.ellipse(cx + sg * 1.03 * hr, cy, 0.05 * hr, 0.16 * hr, 0, 0, 2 * Math.PI); g.stroke(); });
  g.fillStyle = "#191919"; px.forEach(p => { g.beginPath(); g.arc(p[0], p[1], 1.8, 0, 2 * Math.PI); g.fill(); });
  const bx = P + 2 * pad + 8, H = P;
  for (let y = 0; y < H; y++) { g.fillStyle = rgb(div(lim * (1 - 2 * y / H), lim)); g.fillRect(bx, pad + y, 12, 1); }
  g.fillStyle = "#666"; g.font = "11px system-ui, sans-serif"; g.textAlign = "left";
  g.fillText(fmt(lim, 2), bx + 15, pad + 9); g.fillText("0", bx + 15, pad + H / 2 + 4); g.fillText(fmt(-lim, 2), bx + 15, pad + H);
  g.fillText("dB", bx, pad + H + 14);
  const tip = document.getElementById("tip");
  cv.onmousemove = ev => {
    const r = cv.getBoundingClientRect(), s2 = cv.width / r.width, x = (ev.clientX - r.left) * s2, y = (ev.clientY - r.top) * s2;
    let best = -1, bd = 1e9; px.forEach((p, k) => { const d = Math.hypot(p[0] - x, p[1] - y); if (d < bd) { bd = d; best = k; } });
    if (bd > 12) { tip.style.display = "none"; return; }
    tip.textContent = `${Z.ch[best]}: ${fmt(v[best], 2)} dB, t(${R.n - 1}) = ${tv[best].toFixed(2)}`;
    tip.style.left = (ev.clientX + 12) + "px"; tip.style.top = (ev.clientY + 12) + "px"; tip.style.display = "block";
  };
  cv.onmouseleave = () => tip.style.display = "none";
}

"""
T = T[:a] + NEWF.lstrip("\n") + T[b:]
rep("""  renderOverview(); renderReadout("A"); renderHeatmap("A");
  if (S.cmp) { renderReadout("B"); renderHeatmap("B"); }""",
    """  seg("c-band", DATA[S.ds].rc.bands.map((b, i) => [i, b + " Hz"]), S.band, v => S.band = v);
  document.getElementById("topos").classList.toggle("two", S.cmp);
  renderOverview(); renderReadout("A"); renderHeatmap("A"); renderTopo("A");
  if (S.cmp) { renderReadout("B"); renderHeatmap("B"); renderTopo("B"); }""")
rep("""  if (q.get("scale") === "each") S.scale = "each";""",
    """  if (q.get("scale") === "each") S.scale = "each";
  if (["0", "1", "2"].includes(q.get("band"))) S.band = +q.get("band");""")
rep("""     <p>Heatmaps: three stored universes per dataset (lowest, median, highest), ROI-weighted, 8-40 Hz. Topographies: in preparation.</p>""",
    """     <p>Heatmaps: channel Cz, group-mean ERSP or GPM, 8-40 Hz grid (1 Hz rows), 101 gait-cycle bins, all 27 universes (recomputed from
     the cached preprocessed recordings with the multiverse's own continuous TFR; per-participant values reproduce the stored ones).</p>
     <p>Topographies: per-channel group-mean double stance &minus; swing, bands 8-12 / 13-30 / 30-40 Hz on the 8-40 Hz grid
     (inclusive 1 Hz rows); interpolation between channels is for display only.</p>""")
rep("""<title>Beta gait multiverse explorer</title>""", """<title>Beta gait multiverse explorer (v2)</title>""")

html = T.replace("__DATA__", json.dumps(data, separators=(",", ":")))
OUTF.write_text(html, encoding="utf-8")
print(f"{OUTF.name} (v2): {len(html.encode('utf-8')) / 1e6:.3f} MB")
