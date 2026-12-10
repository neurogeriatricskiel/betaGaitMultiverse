"""Explorer STEP 3b: anonymity check of the final HTML and the bundles. Writes WORK/ANONYMITY_CHECK.md.
Exit code 1 if any hit (the runner then stops).
"""
import getpass
import json
import os
import re
import socket
import sys
from pathlib import Path

import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import DATA, HTML, ROOT, WORK  # noqa: E402

OUT = WORK
OUT.mkdir(parents=True, exist_ok=True)
files = [HTML, *sorted(DATA.rglob("*.json")), *sorted(DATA.glob("*.tsv"))]

# subject-ID formats used in the stored files: treadmill "S<number>" (S1..S23), overground zero-padded "001".."019"
tread_ids = [f"S{i}" for i in range(1, 24)]
over_ids = [f"{i:03d}" for i in range(1, 20)]
literal = ["sub-", *[f"S{i}" for i in range(1, 19)], "C:\\", "C:/", getpass.getuser(), "Users", "\\Users", "/Users/", "/home/",
           "datasets/", "results/", ".fif", ".npy", ".npz", ".tsv"]
host, user = socket.gethostname(), getpass.getuser()
regex = {
    "treadmill subject ID as a token (S1-S23)": r"(?<![A-Za-z0-9])S(?:[1-9]|1[0-9]|2[0-3])(?![0-9])",
    "overground subject ID as a token (001-019)": r"(?<![0-9.])0(?:0[1-9]|1[0-9])(?![0-9])",
    "drive-letter path": r"(?<![A-Za-z])[A-Za-z]:[\\/]",  # one letter only: not "https:/"
    "date or timestamp": r"\b(?:19|20)\d\d-[01]\d-[0-3]\d\b|\b[0-2]\d:[0-5]\d:[0-5]\d\b",
    "email address": r"[\w.+-]+@[\w-]+\.[\w.]+",
    # allowed: doi.org links, the code repository and this page's GitHub Pages address
    "URL other than a doi.org link, the code repository or the live page":
        r"https?://(?!doi\.org/|github\.com/neurogeriatricskiel/betaGaitMultiverse[\"<]"
        r"|neurogeriatricskiel\.github\.io/betaGaitMultiverse/explorer/multiverse_explorer\.html[\"<])",
}
# Cited authors (References block of the page footer only); anywhere else they count as hits.
CITED = ["Burkhardt", "Gießing", "Giessing", "Jacobsen", "Blum", "Scanlon", "Witt", "Debener", "Steegen",
         "Tuerlinckx", "Gelman", "Vanpaemel",
         # StepuP protocol paper: the 19 named first authors and the last author
         "Leeuwen", "Welzel", "D’Ascanio", "Lang", "Vinod", "Görrisen", "Geritz", "Hansen", "Gazit", "Tov",
         "Prusak", "Casadei", "Contri", "Tampellini", "Pellicciari", "Lopane", "Buonaura", "Palmerini",
         "Zahid", "Dieën"]
REFS = re.compile(r'<div class="refs">.*?</div><!--/refs-->', re.S)
rows, total = [], 0
for f in files:
    s = f.read_text(encoding="utf-8")
    hits = []
    n_refs = len(REFS.findall(s))
    if f == HTML and n_refs != 1:
        hits.append(("References block (expected exactly one)", 1, f"found {n_refs}"))
    outside = REFS.sub(" ", s)
    for w in CITED:  # whole words, so "Contri" does not match "Contribution"
        c = len(re.findall(rf"(?<!\w){re.escape(w)}(?!\w)", outside))
        if c:
            hits.append((f"cited-author name outside the References block {w!r}", c, ""))
    for w in literal:
        c = s.count(w)
        if c:
            hits.append((f"literal {w!r}", c, s[max(0, s.find(w) - 30): s.find(w) + 30].replace("\n", " ")))
    for w, lab in ((host, "machine name (from the OS)"), (user, "user name (from the OS)")):
        if w and s.lower().count(w.lower()):
            hits.append((lab, s.lower().count(w.lower()), "(value not printed)"))
    for lab, pat in regex.items():
        m = list(re.finditer(pat, s))
        if m:
            hits.append((lab, len(m), s[max(0, m[0].start() - 30): m[0].end() + 30].replace("\n", " ")))
    # bundles must contain no per-participant structures: every array is either the frequency axis, the anchors,
    # a 33 x 101 group map, or a 2-element CI
    total += sum(h[1] for h in hits)
    rows.append((f.name, f.stat().st_size, hits))

# structural check on the bundles: keys present
keys_ok = True
for f in sorted((DATA / "bundles").glob("*.json")):
    b = json.loads(f.read_text(encoding="utf-8"))
    for u in b["universes"]:
        if set(u) != {"u", "hp", "asr", "ic", "n", "df", "mean_db", "t", "p", "ci"}:
            keys_ok = False
    for m in b["zoom"]["maps"]:
        if len(m["ersp"]) != len(b["zoom"]["freqs"]):
            keys_ok = False

L = ["# Anonymity check (STEP 3b)", "",
     "Scope: `explorer/multiverse_explorer.html` and every file in `explorer/data/`. Content by design: group means, t, df,",
     "p, n, 95 % CI per universe; three group-level ROI-weighted ERSP maps per dataset; group-level reference lines. No",
     "per-participant values, no leave-one-out values, no participant lists or IDs, no file paths, no timestamps.", "",
     "Searched (case-sensitive unless stated):",
     "- literal strings: " + ", ".join(f"`{w}`" for w in literal),
     "- the machine name and the user name of this computer (case-insensitive; values not written here)",
     "- regular expressions: " + "; ".join(f"{k} `{v}`" for k, v in regex.items()),
     "- cited-author names (" + ", ".join(CITED) + "): allowed only inside the References block of the footer",
     "- structure: every universe entry has only the keys u, hp, asr, ic, n, df, mean_db, t, p, ci; maps are frequency x bin",
     "", "| file | size (bytes) | hits |", "|---|---|---|"]
for name, size, hits in rows:
    L.append(f"| {name} | {size} | {sum(h[1] for h in hits)} |")
L.append("")
for name, size, hits in rows:
    for lab, c, ctx in hits:
        L.append(f"- {name}: {lab}: {c} hit(s), first context: `{ctx}`")
L += ["", f"Structure check: {'passed' if keys_ok else 'FAILED'}.",
      f"**Result: {total} hits{' -- passed' if total == 0 and keys_ok else ' -- FAILED, see the list above'}.**"]
(OUT / "ANONYMITY_CHECK.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L[-2:]))
sys.exit(0 if total == 0 and keys_ok else 1)
