"""Repository structure: what is distributed, what stays local, and that named paths exist.

"Distributed" means what `git add -A` would commit: tracked files still on disk plus untracked
files that are not ignored. Needs git; skips when the folder is not a git work tree.
"""

import json
import re
import subprocess
from functools import cache
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]

# Files with one row or one block per participant; only in archive/participant_level/.
PARTICIPANT_ONLY = (
    "_subject_qc.tsv", "_exclusions.tsv", "_qc_summary.tsv", "_qc_flags.tsv",
    "_applied_settings.tsv", "_baseline_window.tsv", "_universe_subject_contrasts.tsv",
    "_universe_subject_contrasts_per_cycle.tsv", "_gedai_gate.tsv", "_join_transient.tsv",
    "_dataquality_audit.txt", "_highpass_1Hz_vs_0p2Hz.tsv", "warp_sensitivity_subjects.tsv",
    "treadmill_stepwise_qc_S14.ipynb", "_spca_specificity_subjects.tsv",
    "_spca_reference_subjects.tsv",
)  # fmt: skip
# Reports written twice (src/participant_split.py); the distributed copy carries this line.
SPLIT = (
    "_betaphase_stats.txt", "_duplicate_recordings.txt", "_ica_audit.txt",
    "_ersp_averaging_order.txt", "_gedai_gate_check.txt", "_join_transient.txt",
)  # fmt: skip
POINTER = "[per-participant lines: archive/participant_level/"
# Names of unrelated code bases and process words that must not appear (split so this
# file does not match itself).
FORBIDDEN = re.compile(
    "|".join(
        [
            "pd_dt" + "_gait",
            "beta_gait" + "_cycle",
            "colle" + "ague",
            "re-cre" + "ation",
            "recre" + "ation",
            "other " + "repo",
        ]
    ),  # fmt: skip
    re.I,
)
TEXT_SUFFIXES = {".md", ".py", ".txt", ".tsv", ".csv", ".json", ".toml", ".cff", ".ipynb",
                 ".html", ".sh", ".yml", ".yaml", ".cfg", ".ini", ""}  # fmt: skip


def _git(*args: str) -> list[str]:
    out = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True,
                         encoding="utf-8", check=True)  # fmt: skip
    return [ln for ln in out.stdout.splitlines() if ln]


@cache
def distributed() -> tuple[str, ...]:
    """Files `git add -A` would commit."""
    try:
        tracked = set(_git("ls-files")) - set(_git("ls-files", "-d"))
        others = set(_git("ls-files", "-o", "--exclude-standard"))
    except (OSError, subprocess.CalledProcessError):
        pytest.skip("not a git work tree")
    return tuple(sorted(tracked | others))


def test_participant_level_files_not_distributed():
    bad = [f for f in distributed() if f.endswith(PARTICIPANT_ONLY)]
    assert not bad, bad


def test_split_reports_carry_only_the_group_part():
    for f in distributed():
        if f.endswith(SPLIT):
            text = (ROOT / f).read_text(encoding="utf-8", errors="replace")
            assert POINTER in text, f"{f}: no participant-level pointer line"


def test_archive_and_datasets_are_local():
    files = distributed()
    assert not [f for f in files if f.startswith(("archive/", "datasets/"))]
    for probe in ("archive/x.txt", "datasets/x.txt", "results/multiverse/stepup/comet/x.pkl",
                  "results/multiverse/stepup/branches/x.fif"):  # fmt: skip
        assert subprocess.run(["git", "check-ignore", "-q", probe], cwd=ROOT).returncode == 0, probe


def test_no_other_repository_names_in_files():
    hits = []
    for f in distributed():
        p = ROOT / f
        if p.suffix not in TEXT_SUFFIXES or not p.is_file():
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        hits += [f"{f}: {m.group(0)}" for m in FORBIDDEN.finditer(text)]
    assert not hits, hits


def test_no_other_repository_names_in_commit_messages():
    try:
        messages = "\n".join(_git("log", "--format=%B"))
    except (OSError, subprocess.CalledProcessError):
        pytest.skip("no git history")
    assert not FORBIDDEN.findall(messages)
    plan = ROOT / "archive" / "restructure" / "commit_plan_v2.md"
    if plan.exists():
        assert not FORBIDDEN.findall(plan.read_text(encoding="utf-8"))


# ---- D7: every script path named in the documentation and code exists -------------------

PATH_RE = re.compile(r"(?<![\w/.-])((?:scripts|supplementary|src|explorer|tests)/[\w/.-]*?\.py)\b")
STAGE_RE = re.compile(r"(?<![\w/.-])(\d\d_[a-z0-9_]+\.py)\b")


def _texts():
    for f in distributed():
        p = ROOT / f
        if p.suffix in (".md", ".py") and p.is_file():
            yield f, p.read_text(encoding="utf-8", errors="replace")
        elif p.suffix == ".ipynb" and p.is_file():
            nb = json.loads(p.read_text(encoding="utf-8"))
            yield f, "\n".join("".join(c["source"]) for c in nb["cells"]
                               if c["cell_type"] == "markdown")  # fmt: skip


def test_named_script_paths_exist():
    stages = {p.name for p in (ROOT / "scripts").glob("*.py")}
    missing = []
    for f, text in _texts():
        for m in PATH_RE.finditer(text):
            rel = m.group(1)
            if "*" not in rel and "<" not in rel and not (ROOT / rel).exists():
                missing.append(f"{f}: {rel}")
        missing += [f"{f}: {m.group(1)}" for m in STAGE_RE.finditer(text)
                    if m.group(1) not in stages]  # fmt: skip
    assert not missing, sorted(set(missing))
