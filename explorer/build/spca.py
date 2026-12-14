"""Explorer step 3: add the spectral PCA control (u28-u54) to the restyled page.

Input: the page written by restyle.py (IN_HTML); output: the published page (OUT_HTML).
- A new line `const DATA_SPCA = {...};` after the DATA line (group level: the 27 sPCA-on universes per dataset from
  results/<ds>/<ds>_multiverse_universes_spca.tsv and data/export_spca_<ds>.json). A small script merges it into
  DATA at load; the DATA line itself is not changed, so the 27 sPCA-off universes keep their exact bytes.
- Universe A / B get a fourth control "Spectral PCA" (off / PC1 removed); the default stays "off".
- Overview: two blocks of 27 tiles (spectral PCA off, PC1 removed) on one colour scale over the 54 universes.
- "Shared" colour scales pool the 27 universes with the same spectral PCA level as the map's universe.
- URL hash: universe ids 1-54 (u=, cmp=) and the key spca=off|pc1 (applies to universe A); links without it keep
  the old default (spectral PCA off).
- Header, readout and footer text name the node; footer ranges are given per spectral PCA level.
- Overground reference with spectral PCA (2026-12-12): a `REFERENCE_SPCA` object (from the stored reference outputs)
  is shown in the reference card beside the stored sPCA-off values of the DATA line. The overground default view is
  universe 36, the sPCA-on twin of universe 9, the universe nearest to the overground reference (HP 0.5 Hz vs the
  reference's 0.2 Hz, ASR SD 20, ICLabel liberal); it applies when the overground data are chosen without a universe
  (dataset switch, or a hash without u=). Links that name a universe keep their view; the treadmill default stays u11.
Stops if data/controls_spca.json does not say all_passed, or if a text to be replaced is not found exactly once.
"""

import json
import os
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import DATA, ROOT  # noqa: E402

IN, OUT = Path(os.environ["IN_HTML"]), Path(os.environ["OUT_HTML"])
ctrl = json.loads((DATA / "controls_spca.json").read_text(encoding="utf-8"))
if not ctrl.get("all_passed"):
    sys.exit("spectral PCA controls not all passed; page not built")
T = IN.read_text(encoding="utf-8")


def rep(old, new):
    """Replace one exact text that occurs exactly once."""
    global T
    assert T.count(old) == 1, (old[:70], T.count(old))
    T = T.replace(old, new)


def spca_data(ds):
    """Group-level data of the 27 sPCA-on universes of one dataset."""
    tab = pd.read_csv(ROOT / f"results/{ds}/{ds}_multiverse_universes_spca.tsv", sep="\t").sort_values("universe")
    ex = json.loads((DATA / f"export_spca_{ds}.json").read_text(encoding="utf-8"))
    universes = [dict(u=int(r.universe), hp=float(r.highpass_hz), asr=r.asr_mode, ic=r.iclabel_rule, n=int(r.n),
                      df=int(r.n) - 1, mean_db=float(r.mean_db), t=float(r.t), p=float(r.p),
                      ci=[float(r.ci95_lo_db), float(r.ci95_hi_db)]) for r in tab.itertuples()]
    rc = {str(x["u"]): {k: x[k] for k in ("n", "tests", "cz_ersp", "cz_gpm", "band_dssw", "band_t")} for x in ex["universes"]}
    assert sorted(rc) == sorted(str(u["u"]) for u in universes) and len(universes) == 27
    return dict(universes=universes, rc=dict(u=rc))


data_spca = {ds: spca_data(ds) for ds in ("stepup", "jacobsen")}
line = next(ln for ln in T.splitlines() if ln.startswith("const DATA = "))
rep(line + "\n", line + "\nconst DATA_SPCA = " + json.dumps(data_spca, separators=(",", ":")) + ";\n" + r"""(function () {   // spectral PCA on (u28-u54) merged into DATA at load; the DATA line above is unchanged
  for (const ds of Object.keys(DATA_SPCA)) {
    DATA[ds].universes.forEach(u => { u.spca = "off"; });
    DATA_SPCA[ds].universes.forEach(u => { u.spca = "pc1"; DATA[ds].universes.push(u); });
    Object.assign(DATA[ds].rc.u, DATA_SPCA[ds].rc.u);
  }
})();
""")

# header, controls, overview title
rep("""<div class="sub">27 preprocessing universes per dataset (high-pass &times; ASR &times; ICLabel rule).""",
    """<div class="sub">54 universes per dataset: 27 preprocessing universes (high-pass &times; ASR &times; ICLabel rule), each with
  spectral PCA off (universes 1&ndash;27) and with the first spectral principal component removed (PC1 removed, 28&ndash;54).""")
for p, ind in (("a", "        "), ("b", "          ")):
    old = f"""{ind}<div class="ctl" style="margin-top:8px"><label>ICLabel rule</label><div class="seg" id="{p}-ic"></div></div>"""
    rep(old, old + f"""\n{ind}<div class="ctl" style="margin-top:8px"><label>Spectral PCA</label><div class="seg" id="{p}-spca"></div></div>""")
rep("<h2>All 27 headline effects (dB)</h2>", "<h2>All 54 headline effects (dB)</h2>")

# state and lookup
rep("""const ASRL = {off: "off", sd20: "SD 20", sd3: "SD 3"};""",
    """const ASRL = {off: "off", sd20: "SD 20", sd3: "SD 3"};
const SPCA = ["off", "pc1"], SPCAL = {off: "off", pc1: "PC1 removed"};""")
rep("""A: {hp: 1, asr: "off", ic: "balanced"}, B: {hp: 2, asr: "sd3", ic: "conservative"}};""",
    """A: {hp: 1, asr: "off", ic: "balanced", spca: "off"}, B: {hp: 2, asr: "sd3", ic: "conservative", spca: "off"}};""")
rep("""function uOf(ds, sel) { return DATA[ds].universes.find(u => u.hp === sel.hp && u.asr === sel.asr && u.ic === sel.ic); }
function selOf(u) { return {hp: u.hp, asr: u.asr, ic: u.ic}; }""",
    """function uOf(ds, sel) { return DATA[ds].universes.find(u => u.hp === sel.hp && u.asr === sel.asr && u.ic === sel.ic && u.spca === (sel.spca || "off")); }
function selOf(u) { return {hp: u.hp, asr: u.asr, ic: u.ic, spca: u.spca}; }
// group arrays of the 27 universes with one spectral PCA level (pooled colour scales stay within a level)
function rcOfLevel(lv) { return DATA[S.ds].universes.filter(x => x.spca === lv).map(x => DATA[S.ds].rc.u[x.u]).filter(Boolean); }""")
rep("""if (!POOL[key]) { const all = []; Object.values(DATA[S.ds].rc.u).forEach(""",
    """if (!POOL[key]) { const all = []; rcOfLevel(key.split("-").pop()).forEach(""")
rep("""if (POOLA[key] === undefined) { const all = []; Object.values(DATA[S.ds].rc.u).forEach(""",
    """if (POOLA[key] === undefined) { const all = []; rcOfLevel(key.split("-").pop()).forEach(""")
rep("""const sc = scaleFor(flat, "hm-" + S.ds + "-" + S.map, r => czMap(r).flat(), gpm);""",
    """const sc = scaleFor(flat, "hm-" + S.ds + "-" + S.map + "-" + u.spca, r => czMap(r).flat(), gpm);""")
rep("""const sc = scaleFor(v, "tp-" + S.ds + "-" + S.band, r => r.band_dssw[S.band], false);""",
    """const sc = scaleFor(v, "tp-" + S.ds + "-" + S.band + "-" + u.spca, r => r.band_dssw[S.band], false);""")

# overview: one block per spectral PCA level, one colour scale over all 54
a = T.index("""  let h = "<tr><th></th>" + HP.map(x => `<th>HP ${x} Hz</th>`).join("") + "</tr>";""")
b = T.index("""  const ov = document.getElementById("ov"); ov.innerHTML = h;""")
old_block = T[a:b]
assert T.count(old_block) == 1
new_block = old_block.replace(
    """  let h = "<tr><th></th>" + HP.map(x => `<th>HP ${x} Hz</th>`).join("") + "</tr>";
  ASR.forEach(a => {""",
    """  let h = "";
  SPCA.forEach(lv => {
  h += `<tr><th colspan="${HP.length + 1}" style="text-align:left;padding-top:6px">Spectral PCA ${SPCAL[lv]} (universes ${lv === "off" ? "1&ndash;27" : "28&ndash;54"})</th></tr>`;
  h += "<tr><th></th>" + HP.map(x => `<th>HP ${x} Hz</th>`).join("") + "</tr>";
  ASR.forEach(a => {""").replace(
    """const u = uOf(S.ds, {hp, asr: a, ic}), c = seq(u.mean_db, lo, hi);""",
    """const u = uOf(S.ds, {hp, asr: a, ic, spca: lv}), c = seq(u.mean_db, lo, hi);""").replace(
    """title="universe ${u.u}: HP ${u.hp} Hz, ASR ${ASRL[u.asr]}, ${u.ic}; """,
    """title="universe ${u.u}: HP ${u.hp} Hz, ASR ${ASRL[u.asr]}, ${u.ic}, spectral PCA ${SPCAL[u.spca]}; """)
assert new_block.count("SPCA.forEach") == 1 and "spca: lv" in new_block and "SPCAL[u.spca]" in new_block
new_block = new_block.rstrip() + "\n  });\n"
T = T[:a] + new_block + T[b:]
rep("""`Rows ASR, columns high-pass; within each cell the three tiles are the ICLabel rules (con / bal / lib). Tile colour: group mean,""",
    """`Two blocks: spectral PCA off and PC1 removed. Rows ASR, columns high-pass; within each cell the three tiles are the ICLabel rules (con / bal / lib). Tile colour: group mean over all 54 universes,""")

# readout, controls in render()
rep("""<p class="cap">High-pass ${u.hp} Hz, ASR ${ASRL[u.asr]}, ICLabel ${u.ic}.</p>""",
    """<p class="cap">High-pass ${u.hp} Hz, ASR ${ASRL[u.asr]}, ICLabel ${u.ic}, spectral PCA ${SPCAL[u.spca]}.</p>""")
rep("""    seg(p + "-ic", IC.map(x => [x, x]), S[w].ic, v => S[w].ic = v);""",
    """    seg(p + "-ic", IC.map(x => [x, x]), S[w].ic, v => S[w].ic = v);
    seg(p + "-spca", SPCA.map(x => [x, SPCAL[x]]), S[w].spca, v => S[w].spca = v);""")
rep("""(S.cmp && S.scale !== "robust" ? " (same range for A and B)." :""",
    """(S.cmp && S.scale !== "robust" ? (S.scale === "shared" && S.A.spca !== S.B.spca ? " (pooled within each universe's spectral PCA level)." : " (same range for A and B).") :""")

# URL hash
rep("""// optional state from the URL hash, e.g. #ds=jacobsen&u=16&cmp=21&map=gpm&scale=shared&cmap=magma&band=0&fixed=1.5""",
    """// optional state from the URL hash, e.g. #ds=jacobsen&u=16&cmp=43&map=gpm&scale=shared&cmap=magma&band=0&fixed=1.5&spca=pc1
// (universe ids 1-27: spectral PCA off, 28-54: PC1 removed; spca=off|pc1 sets universe A's level; default off)""")
rep("""  if (pick("cmp")) { S.B = pick("cmp"); S.cmp = true; }""",
    """  if (pick("cmp")) { S.B = pick("cmp"); S.cmp = true; }
  if (SPCA.includes(q.get("spca"))) S.A.spca = q.get("spca");""")

# footer
rep("""  const f = ds => { const U = DATA[ds].universes, ms = U.map(u => u.mean_db), ts = U.map(u => u.t);
    return `${DATA[ds].label} (<i>n</i> = ${U[0].n}): group means <i>M</i> = ${num2(Math.min(...ms))} to ${num2(Math.max(...ms))} dB, <i>t</i>(${U[0].df}) = ${num2(Math.min(...ts))} to ${num2(Math.max(...ts))}; ${esc(DATA[ds].cohort)}.`; };""",
    """  const f = ds => { const part = lv => { const U = DATA[ds].universes.filter(u => u.spca === lv), ms = U.map(u => u.mean_db), ts = U.map(u => u.t);
      return `spectral PCA ${SPCAL[lv]}: group means <i>M</i> = ${num2(Math.min(...ms))} to ${num2(Math.max(...ms))} dB, <i>t</i>(${U[0].df}) = ${num2(Math.min(...ts))} to ${num2(Math.max(...ts))}`; };
    return `${DATA[ds].label} (<i>n</i> = ${DATA[ds].universes[0].n}): ${part("off")}; ${part("pc1")}; ${esc(DATA[ds].cohort)}.`; };""")
rep("""8-40 Hz grid (1 Hz rows), 101 gait-cycle bins, all 27 universes (recomputed from""",
    """8-40 Hz grid (1 Hz rows), 101 gait-cycle bins, all 54 universes (recomputed from""")
rep("""(<i>p</i> &lt; .001 below .001).</p>""",
    """(<i>p</i> &lt; .001 below .001).</p>
     <p>Spectral PCA: universes 28&ndash;54 are universes 1&ndash;27 with the first spectral principal component removed (universe <i>k</i> + 27, the same participants). Per participant and universe, the component is fitted on the all-channel ERSP averaged over the gait cycle (channels as observations, frequencies 8-40 Hz as features, covariance centred, not scaled) and removed at every gait-cycle bin. Universes 1&ndash;27 are unchanged.</p>""")
rep("""pooled over the 27 universes of the dataset
     (same map type or band)""",
    """pooled over the 27 universes of the dataset
     with the same spectral PCA level (same map type or band)""")


# overground reference with spectral PCA (2026-12-12): reference card and default view
sens = pd.read_csv(ROOT / "supplementary/sensitivity/spca/results/jacobsen_reference_spca_sensitivity.tsv", sep="\t")
row = sens[(sens.band == "13-30 Hz") & (sens.roi == "headline ROI (linear Cz)")
           & sens.variant.str.endswith("(reference)")].iloc[0]
dup = (ROOT / "results/jacobsen/jacobsen_duplicate_recordings.txt").read_text(encoding="utf-8")
import re  # noqa: E402

full = re.search(r"\(a\) FULL\s+(\d+)\s+(\d+)\s+([\d.]+)\s+([\d.]+)\s+([+-][\d.]+) dB", dup)
prim = re.search(r"\(b\) PRIMARY \(headline\)\s+(\d+)\s+(\d+)\s+([\d.]+)\s+([\d.]+)\s+([+-][\d.]+) dB", dup)
assert full and prim and abs(float(prim.group(3)) - row.t) < 1e-3, "reference outputs disagree"
ref_spca = {"jacobsen": dict(
    note=("overground reference with spectral PCA as in the source study (PC1 removed, fit 8-40 Hz per participant); "
          "not one of the 54 universes (high-pass 0.2 Hz, ASR SD 20, ICLabel rule P(eye) > 0.9 or P(muscle) > 0.9 "
          "= liberal, fixed 18/50/68 % anchors); nearest universe: 36, the spectral-PCA twin of universe 9"),
    primary=dict(n=int(row.n), df=int(row.df), t=float(row.t), p=float(row.p), mean_db=float(row.mean_db)),
    full=dict(n=int(full.group(1)), df=int(full.group(2)), t=float(full.group(3)), p=float(full.group(4)),
              mean_db=float(full.group(5))))}
rep("""    Object.assign(DATA[ds].rc.u, DATA_SPCA[ds].rc.u);
  }
})();
""", """    Object.assign(DATA[ds].rc.u, DATA_SPCA[ds].rc.u);
  }
})();
const REFERENCE_SPCA = """ + json.dumps(ref_spca, separators=(",", ":")) + """;   // overground reference with spectral PCA (reference card)
""")
rep("""function renderRef() {
  const D = DATA[S.ds], R = D.reference;
  let h = `<h2>Reference pipeline</h2><p class="cap">${esc(R.note)}.</p><table class="ro" style="font-variant-numeric:tabular-nums">`;""",
    """function renderRef() {
  const D = DATA[S.ds], R0 = D.reference, RS = REFERENCE_SPCA[S.ds];
  const R = RS ? {note: RS.note, primary: RS.primary, full: RS.full} : R0;
  let h = `<h2>Reference pipeline</h2><p class="cap">${esc(R.note)}.</p><table class="ro" style="font-variant-numeric:tabular-nums">`;""")
rep("""  if (R.full) h += row(R.primary ? "full cohort" : "reference cohort", R.full);
  document.getElementById("refcard").innerHTML = h + "</table>";""",
    """  if (R.full) h += row(R.primary ? "full cohort" : "reference cohort", R.full);
  if (RS) { if (R0.primary) h += row("primary cohort, spectral PCA off", R0.primary);
    if (R0.full) h += row("full cohort, spectral PCA off", R0.full); }
  document.getElementById("refcard").innerHTML = h + "</table>";""")
# per-dataset default universe A
rep("""const SPCA = ["off", "pc1"], SPCAL = {off: "off", pc1: "PC1 removed"};""",
    """const SPCA = ["off", "pc1"], SPCAL = {off: "off", pc1: "PC1 removed"};
// default universe A per dataset: treadmill u11; overground u36 (sPCA-on twin of u9, nearest to the overground reference)
const DEFAULT_A = {stepup: {hp: 1, asr: "off", ic: "balanced", spca: "off"}, jacobsen: {hp: 0.5, asr: "sd20", ic: "liberal", spca: "pc1"}};
const sameSel = (a, b) => a.hp === b.hp && a.asr === b.asr && a.ic === b.ic && a.spca === b.spca;""")
rep("""  seg("c-ds", [["stepup", "Treadmill"], ["jacobsen", "Overground"]], S.ds, v => S.ds = v);""",
    """  seg("c-ds", [["stepup", "Treadmill"], ["jacobsen", "Overground"]], S.ds,
      v => { if (sameSel(S.A, DEFAULT_A[S.ds])) S.A = {...DEFAULT_A[v]}; S.ds = v; });""")
rep("""  if (q.get("ds") in DATA) S.ds = q.get("ds");
  const pick = k =>""", """  if (q.get("ds") in DATA) { S.ds = q.get("ds"); S.A = {...DEFAULT_A[S.ds]}; }
  const pick = k =>""")
rep("""     <p class="ref">Steegen, S., Tuerlinckx, F.,""",
    """     <p class="ref">Seeber, M., Scherer, R., Wagner, J., Solis-Escalante, T., &amp; Müller-Putz, G. R. (2015). High and low gamma EEG oscillations in central sensorimotor areas are conversely modulated during the human gait cycle. <i>NeuroImage</i>, <i>112</i>, 318&ndash;326. <a href="https://doi.org/10.1016/j.neuroimage.2015.03.045">https://doi.org/10.1016/j.neuroimage.2015.03.045</a></p>
     <p class="ref">Steegen, S., Tuerlinckx, F.,""")

OUT.write_text(T, encoding="utf-8")
print(f"spectral PCA control added; page {OUT.stat().st_size / 1e6:.2f} MB")
