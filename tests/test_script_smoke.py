"""Smoke test of every script: it imports, and every input it names exists.

Each script under scripts/ and supplementary/ is imported in a fresh process per
dataset (its main block does not run, so nothing is computed). The paths listed in
its docstring's Inputs section, and the Path values the module defines at import,
are resolved from the repository root.

Inputs inside the distributed tree (results/<ds>/, supplementary/, src/, figures/,
explorer/) must exist. Inputs in the data folders (datasets/), the multiverse caches
(results/multiverse/<ds>/comet, branches, the 40 Hz run) and the local archive/ are
not distributed; those checks skip when the folder is absent.

Run directly for a report: python tests/test_script_smoke.py
"""

import glob
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DATASETS = ("stepup", "jacobsen")
SCRIPTS = sorted(
    p.relative_to(ROOT).as_posix()
    for p in [*ROOT.glob("scripts/*.py"), *ROOT.glob("supplementary/**/*.py")]
)
# Roots a docstring path may start with; the first four are local (not distributed).
LOCAL = ("datasets/", "results/multiverse/", "archive/", "logs/")
ROOTS = (*LOCAL, "results/", "supplementary/", "src/", "figures/", "explorer/", "docs/")
# Scripts that take the dataset as their first argument at import time.
DATASET_ARG = {"supplementary/sensitivity/frontal_components/qc_multiverse_frontal.py"}
# Docstring lines tagged with the other dataset are skipped.
OTHER_TAG = {"stepup": "(overground)", "jacobsen": "(treadmill)"}

_CHILD = r"""
import importlib.util, json, pathlib, sys
path = pathlib.Path(sys.argv[1])
sys.argv = [str(path), *sys.argv[2:]]
spec = importlib.util.spec_from_file_location("smoke_target", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
paths = [str(v) for v in vars(mod).values() if isinstance(v, pathlib.PurePath)]
print("SMOKE_JSON" + json.dumps({"doc": mod.__doc__ or "", "paths": paths}))
"""


def import_script(script: str, dataset: str) -> dict:
    """Import one script in a fresh process; return its docstring and Path globals."""
    env = {**os.environ, "BETAGAIT_DATASET": dataset, "PYTHONDONTWRITEBYTECODE": "1",
           "PYTHONPATH": str(ROOT), "MPLBACKEND": "Agg"}  # fmt: skip
    args = [dataset] if script in DATASET_ARG else []
    proc = subprocess.run([sys.executable, "-c", _CHILD, str(ROOT / script), *args], cwd=ROOT,
                          env=env, capture_output=True, text=True, timeout=300)  # fmt: skip
    if proc.returncode != 0:
        raise AssertionError(f"{script} [{dataset}] import failed:\n{proc.stderr[-2000:]}")
    line = next(ln for ln in proc.stdout.splitlines() if ln.startswith("SMOKE_JSON"))
    return json.loads(line[len("SMOKE_JSON") :])


def docstring_inputs(doc: str, dataset: str) -> list[str]:
    """Paths named in the Inputs section, with <ds> filled in and bare names joined to
    the folder of the path before them ("datasets/x/d03_clean/, d04_gaitepochs/")."""
    m = re.search(r"^Inputs?\s*$(.*?)^\S", doc + "\nEND", re.M | re.S)
    if not m:
        return []
    out: list[str] = []
    for line in m.group(1).splitlines():
        base = None
        if OTHER_TAG[dataset] in line:
            continue
        for tok in re.findall(r"[A-Za-z0-9_.<>*{}/-]+", line.split("(")[0]):
            tok = re.sub(r"<(ds|dataset|key)>", dataset, tok)
            tok = re.sub(r"<[^>]+>", "*", tok).rstrip(".,;")
            if tok.startswith(ROOTS):
                out.append(tok)
                # Folder a bare name after a comma is relative to: the parent of the
                # data stage (datasets/<ds>/d02_prep/... -> datasets/<ds>), else the parent.
                # A bare file name (sub-*) is relative to the previous path's folder.
                stage = re.match(r"(.*?)/d\d\d_", tok)
                folder = tok if tok.endswith("/") else tok.rsplit("/", 1)[0] + "/"
                base = stage.group(1) if stage else folder.rstrip("/").rsplit("/", 1)[0]
            elif base and tok.startswith("sub-"):
                out.append(f"{folder}{tok}")
            elif base and ("/" in tok or re.match(r"d\d\d_", tok)):
                out.append(f"{base}/{tok}")
                full = f"{base}/{tok}"
                folder = full if tok.endswith("/") else full.rsplit("/", 1)[0] + "/"
    return out


def _exists(rel: str) -> bool:
    rel = re.sub(r"\{[^}]*\}", "*", rel)
    return bool(glob.glob(str(ROOT / rel))) if "*" in rel else (ROOT / rel).exists()


def _is_local(rel: str) -> bool:
    return rel.startswith(LOCAL)


def _local_root_present(rel: str) -> bool:
    """True when the not-distributed folder this path lives in exists here."""
    parts = rel.split("/")
    depth = 3 if rel.startswith("results/multiverse/") else 2
    return (ROOT / "/".join(parts[:depth])).exists()


def check(script: str, dataset: str) -> dict:
    """Import the script and sort its inputs into present / missing (distributed or local)."""
    info = import_script(script, dataset)
    rels = docstring_inputs(info["doc"], dataset)
    for p in info["paths"]:
        try:
            rel = Path(p).resolve().relative_to(ROOT).as_posix()
        except ValueError:
            continue
        # Path globals can be outputs not yet written; check their folder instead.
        rels.append(rel if Path(p).suffix == "" else rel.rsplit("/", 1)[0])
    res = {"missing_dist": [], "missing_local": [], "local_absent": []}
    for rel in dict.fromkeys(rels):
        if _exists(rel):
            continue
        if not _is_local(rel):
            res["missing_dist"].append(rel)
        elif _local_root_present(rel):
            res["missing_local"].append(rel)
        else:
            res["local_absent"].append(rel)
    return res


@pytest.mark.parametrize("script", SCRIPTS)
def test_script_imports_and_inputs(script):
    for ds in DATASETS:
        res = check(script, ds)
        assert not res["missing_dist"], (script, ds, res["missing_dist"])
        if res["missing_local"]:
            if not (ROOT / "datasets" / ds).exists():
                pytest.skip(f"datasets/{ds} absent")
            raise AssertionError((script, ds, res["missing_local"]))


if __name__ == "__main__":
    bad = 0
    for s in SCRIPTS:
        for ds in DATASETS:
            r = check(s, ds)
            flag = "FAIL" if r["missing_dist"] or r["missing_local"] else "ok"
            bad += flag == "FAIL"
            extra = "; ".join(f"{k}: {v}" for k, v in r.items() if v)
            print(f"{flag:4} {ds:8} {s}" + (f"  [{extra}]" if extra else ""))
    print(f"{bad} failing script/dataset pairs")
