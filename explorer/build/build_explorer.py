"""Build explorer/multiverse_explorer.html from explorer/data/ (no branch caches, no per-participant data).

assemble_v2.py (v1 template in build.py + bundles + export) -> WORK/multiverse_explorer_v2.html -> restyle.py ->
WORK/multiverse_explorer_v3.html -> spca.py (spectral PCA control, u28-u54; DATA line unchanged) -> the page.
Prints the SHA-256 of the page and of its embedded DATA line.
Run: python explorer/build/build_explorer.py
"""

import hashlib
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import HTML, WORK  # noqa: E402

HERE = Path(__file__).resolve().parent
WORK.mkdir(parents=True, exist_ok=True)
v2 = WORK / "multiverse_explorer_v2.html"
subprocess.run([sys.executable, str(HERE / "assemble_v2.py"), str(v2)], check=True)
v3 = WORK / "multiverse_explorer_v3.html"
subprocess.run([sys.executable, str(HERE / "restyle.py")], check=True, env={**os.environ, "IN_HTML": str(v2), "OUT_HTML": str(v3)})
subprocess.run([sys.executable, str(HERE / "spca.py")], check=True, env={**os.environ, "IN_HTML": str(v3), "OUT_HTML": str(HTML)})
page = HTML.read_bytes()
line = next(ln for ln in page.decode("utf-8").splitlines() if ln.startswith("const DATA = "))
print(f"page sha256 {hashlib.sha256(page).hexdigest()}; DATA line sha256 {hashlib.sha256(line.encode()).hexdigest()}")
