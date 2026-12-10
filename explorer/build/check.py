"""Stage B final checks (copy of check_cmap.py; DATA compared structurally to v4: only the treadmill positions may differ).
Checks of the colour-map pass (copy of scripts_style/check_apa.py; headless Microsoft Edge; run from PowerShell).
Added: contrast of the rendered maps. A check-only copy of the HTML (temp folder, deleted afterwards) hooks
CanvasRenderingContext2D.putImageData, which draws exactly the map pixels (heatmap grid image; topography disc), re-runs
render() once after load and reports per map the number of opaque pixels and the SD of their luminance
(0.2126 R + 0.7152 G + 0.0722 B, 0-255), for the new HTML and for multiverse_explorer_v4_before_cmap.html.
--- original docstring ---
APA rules checked: displayed M and t vs stored within 5e-3 (two decimals); p shows "< .001" iff the stored p < 0.001,
otherwise equals the stored p rounded to three decimals without a leading zero; the same for the ROI variants (vs
recompute/ROI_sensitivity_<ds>.tsv). Also: embedded DATA line byte-identical to multiverse_explorer_v3_before_apa.html.

1. Numbers: every universe of both datasets, displayed headline mean / t / p / n / df vs the stored
   results/<ds>/<ds>_multiverse_universes.tsv (mean, t within 1e-3; p relative 1e-2); displayed no-frontal /
   narrow / Cz-alone mean and t vs recompute/ROI_sensitivity_<ds>.tsv (within 1e-3); heatmap and topography drawn
   (canvas present, colour-range note present).
2. Anonymity: same literal and ID checks as the v2 check.  3. Size < 50 MB.
4. Screenshots -> explorer/checks_style/.
Writes checks_cmap/check_results.tsv, contrast.tsv and prints a summary (used in REPORT_style.md).
"""
import getpass
import os
import html as H
import re
import shutil
import socket
import subprocess
import sys
import tempfile
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import DATA, HTML, ROOT, WORK  # noqa: E402

REF = Path(os.environ["REF_HTML"]) if os.environ.get("REF_HTML") else None  # optional earlier page to compare with
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
CK = Path(os.environ.get("CHECK_DIR", WORK / "checks"))
CK.mkdir(parents=True, exist_ok=True)
URL = HTML.resolve().as_uri()
prof = Path(tempfile.mkdtemp(prefix="edge_final_"))
BASE = [EDGE, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check", "--disable-extensions",
        f"--user-data-dir={prof}", "--virtual-time-budget=8000", "--renderer-process-limit=1", "--disable-sync",
        "--disable-background-networking", "--disable-component-update", "--disable-features=Translate,OptimizationHints,MediaRouter",
        "--js-flags=--max-old-space-size=256"]


def num(s):
    return float(H.unescape(s).replace("\u2212", "-").replace("+", ""))


def p_ok(shown, stored):
    shown = H.unescape(shown).strip()
    want = "< .001" if stored < 0.001 else f"{stored:.3f}".lstrip("0")
    return shown == want


rows = []
try:
    for ds in ("stepup", "jacobsen"):
        T = pd.read_csv(ROOT / f"results/{ds}/{ds}_multiverse_universes.tsv", sep="\t").set_index("universe")
        V = pd.read_csv(DATA / f"ROI_sensitivity_{ds}.tsv", sep="\t").set_index("universe")
        for u in range(1, 28):
            dom = subprocess.run(BASE + ["--dump-dom", f"{URL}#ds={ds}&u={u}"], capture_output=True, text=True,
                                 encoding="utf-8", timeout=180).stdout
            m = re.search(r'id="ro-A".*?</table>', dom, flags=re.S)
            blk = m.group(0) if m else ""
            g = lambda k: (re.search(rf'data-k="{k}"[^>]*>([^<]+)<', blk) or [None, None])[1]
            hm = dom.split('id="hm-A"')[1][:4000] if 'id="hm-A"' in dom else ""
            tp = dom.split('id="tp-A"')[1][:4000] if 'id="tp-A"' in dom else ""
            r = dict(dataset=ds, universe=u, found=bool(m), heatmap_drawn="<canvas" in hm and "colour range" in hm,
                     topo_drawn="<canvas" in tp and "colour range" in tp)
            ok = bool(m)
            if not m and not (CK / "dom_debug.html").exists():
                (CK / "dom_debug.html").write_text(dom or "(empty dump)", encoding="utf-8")
            if m:
                st = T.loc[u]
                r.update(shown_u=int(g("u")), shown_mean=num(g("mean")), shown_t=num(g("t")), shown_p=H.unescape(g("p")),
                         shown_n=int(g("n")), shown_df=int(g("df")))
                r["d_mean"] = abs(r["shown_mean"] - float(st.mean_db))
                r["d_t"] = abs(r["shown_t"] - float(st.t))
                r["p_ok"] = p_ok(g("p"), float(st.p))
                ok = (r["shown_u"] == u and r["d_mean"] <= 5e-3 and r["d_t"] <= 5e-3 and r["shown_n"] == int(st.n)
                      and r["shown_df"] == int(st.n) - 1 and r["p_ok"])
                dv = 0.0
                for k in ("nofrontal", "narrow", "cz"):
                    a, b = g(f"{k}-mean"), g(f"{k}-t")
                    if a is None or b is None:
                        ok = False
                        continue
                    dv = max(dv, abs(num(a) - float(V.loc[u, f"{k}_mean_db"])), abs(num(b) - float(V.loc[u, f"{k}_t"])))
                    pv = g(f"{k}-p")
                    if pv is None or not p_ok(pv, float(V.loc[u, f"{k}_p"])):
                        ok = False
                r["d_variants_max"] = dv
                ok = ok and dv <= 5e-3 and r["heatmap_drawn"] and r["topo_drawn"]
            r["pass"] = bool(ok)
            rows.append(r)
    shots = {"jacobsen_u21": "#ds=jacobsen&u=21", "stepup_u11": "#ds=stepup&u=11", "stepup_u22_gpm": "#ds=stepup&u=22&map=gpm",
             "compare": "#ds=stepup&u=11&cmp=22", "jacobsen_u16": "#ds=jacobsen&u=16"}
    HOOK = """<script>
window.__CS = [];
(function () {
  const orig = CanvasRenderingContext2D.prototype.putImageData;
  CanvasRenderingContext2D.prototype.putImageData = function (img, ...a) {
    try {
      const d = img.data; let n = 0, s = 0, s2 = 0;
      for (let i = 0; i < d.length; i += 4) { if (d[i + 3] < 128) continue;
        const L = 0.2126 * d[i] + 0.7152 * d[i + 1] + 0.0722 * d[i + 2]; n++; s += L; s2 += L * L; }
      const m = s / n, el = this.canvas;
      window.__CS.push({host: el.isConnected ? ((el.closest("[id]") || {}).id || "?") : "offscreen(topography)",
                        n, mean: +m.toFixed(1), sd: +Math.sqrt(Math.max(0, s2 / n - m * m)).toFixed(1)});
    } catch (e) {}
    return orig.call(this, img, ...a);
  };
  window.addEventListener("load", () => setTimeout(() => {
    window.__CS = []; render();
    const p = document.createElement("pre"); p.id = "__cs"; p.textContent = JSON.stringify(window.__CS);
    document.body.appendChild(p);
  }, 1000));
})();
</script>"""
    import json as _json
    contrast = []
    for ver, src in (("new", HTML), *((("reference", REF),) if REF else ())):
        cp = prof / f"hooked_{ver}.html"
        cp.write_text(src.read_text(encoding="utf-8").replace("<head>", "<head>" + HOOK, 1), encoding="utf-8")
        for k, h in shots.items():
            dom = subprocess.run(BASE + ["--dump-dom", cp.resolve().as_uri() + h], capture_output=True, text=True,
                                 encoding="utf-8", timeout=180).stdout
            mm = re.search(r'<pre id="__cs">(.*?)</pre>', dom, flags=re.S)
            for i, e in enumerate(_json.loads(H.unescape(mm.group(1))) if mm else [{"host": "NOT FOUND"}]):
                contrast.append(dict(version=ver, view=k, order=i, **e))
    pd.DataFrame(contrast).to_csv(CK / "contrast.tsv", sep="	", index=False)
    for k, h in shots.items():
        subprocess.run(BASE + ["--window-size=1500,2100", f"--screenshot={CK / f'shot_{k}.png'}", URL + h],
                       capture_output=True, timeout=180)
finally:
    shutil.rmtree(prof, ignore_errors=True)
R = pd.DataFrame(rows)
R.to_csv(CK / "check_results.tsv", sep="\t", index=False)
num_ok = bool(R["pass"].all())

s = HTML.read_text(encoding="utf-8")
literal = ["sub-", *[f"S{i}" for i in range(1, 19)], "C:\\", "C:/", getpass.getuser(), "Users", "/home/", "datasets/", "results/",
           ".fif", ".npy", ".npz", ".tsv", "index_map"]
regex = {"treadmill subject ID token (S1-S23)": r"(?<![A-Za-z0-9])S(?:[1-9]|1[0-9]|2[0-3])(?![0-9])",
         "overground subject ID token (001-019)": r"(?<![0-9.])0(?:0[1-9]|1[0-9])(?![0-9])",
         "drive-letter path": r"(?<![A-Za-z])[A-Za-z]:[\\/]",  # one letter: not "https:/"
         "date or time": r"\b(?:19|20)\d\d-[01]\d-[0-3]\d\b|\b[0-2]\d:[0-5]\d:[0-5]\d\b",
         "email address": r"[\w.+-]+@[\w-]+\.[\w.]+"}
hits = [(f"literal {w!r}", s.count(w)) for w in literal if s.count(w)]
hits += [(lab, s.lower().count(w.lower())) for w, lab in ((socket.gethostname(), "machine name"), (getpass.getuser(), "user name"))
         if w and s.lower().count(w.lower())]
hits += [(lab, len(re.findall(pat, s))) for lab, pat in regex.items() if re.findall(pat, s)]
size_mb = HTML.stat().st_size / 1e6
dl = lambda t: next(l for l in t.splitlines() if l.startswith("const DATA = "))
import json as _j
_new = _j.loads(dl(s)[len("const DATA = "):].rstrip(";"))
_old = _j.loads(dl(REF.read_text(encoding="utf-8"))[len("const DATA = "):].rstrip(";")) if REF else _new


def _walk(a, b, p=""):
    if isinstance(a, dict):
        return [x for k in set(a) | set(b) for x in ([p + "/" + k + "(missing)"] if k not in a or k not in b else _walk(a[k], b[k], p + "/" + k))]
    if isinstance(a, list):
        return [p + "(len)"] if len(a) != len(b) else [x for u, v in zip(a, b) for x in _walk(u, v, p + "[]")]
    return [] if a == b else [p]


_d = _walk(_old, _new)
same_data = set(_d) <= {"/stepup/rc/xy[][]"}
print(f"DATA vs reference page ({REF.name if REF else 'none given'}): {len(_d)} differing values, paths {sorted(set(_d))}; only treadmill positions: {same_data}")
print(f"p rule (headline): {int(R['p_ok'].fillna(False).astype(bool).sum())}/{len(R)} as expected")
for c in ("d_mean", "d_t", "d_variants_max"):
    if c not in R:
        R[c] = float("nan")
for ds, g in R.groupby("dataset", sort=False):
    print(f"NUM {ds}: {int(g['pass'].sum())}/{len(g)} pass; max |shown - stored| mean {g.d_mean.max():.1e} dB, t {g.d_t.max():.1e}, "
          f"variants {g.d_variants_max.max():.1e}; heatmap drawn {int(g.heatmap_drawn.sum())}/27, topography drawn {int(g.topo_drawn.sum())}/27")
print(f"ANON: {sum(c for _, c in hits)} hits {hits}")
print(f"SIZE: {size_mb:.2f} MB")
sys.exit(0 if num_ok and not hits and size_mb < 50 and same_data else 1)

