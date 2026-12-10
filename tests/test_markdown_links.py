"""Navigation of the distributed tree: relative Markdown links resolve, every folder has a README,
and the top-level README links the explorer."""

import re
import shutil
import subprocess
from pathlib import Path, PurePosixPath

import pytest

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"\]\(([^)\s]+)\)")


def distributed_files() -> set[str]:
    """Tracked and untracked-but-not-ignored files that exist (the tree as it will be committed)."""
    if shutil.which("git") is None or not (ROOT / ".git").exists():
        pytest.skip("git or the repository metadata is not available")
    out = subprocess.run(
        ["git", "ls-files", "-co", "--exclude-standard"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    ).stdout
    return {f for f in out.splitlines() if f and (ROOT / f).exists()}


def _exists(target: str, files: set[str]) -> bool:
    return target in files or any(f.startswith(target + "/") for f in files)


def test_relative_markdown_links_resolve():
    files = distributed_files()
    broken = []
    for f in sorted(x for x in files if x.endswith(".md")):
        for m in LINK.finditer((ROOT / f).read_text(encoding="utf-8")):
            url = m.group(1)
            if re.match(r"[a-z]+:|#", url):
                continue
            rel = PurePosixPath(f).parent / url.split("#")[0]
            target = str(Path(rel).as_posix())
            parts = []
            for p in target.split("/"):
                if p == "..":
                    parts.pop()
                elif p not in ("", "."):
                    parts.append(p)
            if not _exists("/".join(parts), files):
                broken.append(f"{f}: {url}")
    assert not broken, broken


def test_every_distributed_folder_has_a_readme():
    files = distributed_files()
    folders = {str(p) for f in files for p in PurePosixPath(f).parents if str(p) != "."}
    missing = sorted(d for d in folders if f"{d}/README.md" not in files)
    assert not missing, missing


PAGES_URL = (
    "https://neurogeriatricskiel.github.io/betaGaitMultiverse/explorer/multiverse_explorer.html"
)
SOURCE = "explorer/multiverse_explorer.html"


def test_readme_links_the_explorer():
    """Main README: the live page (GitHub Pages) and the repository source file, which exists."""
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    assert f"]({PAGES_URL})" in text
    assert f"]({SOURCE})" in text
    assert SOURCE in distributed_files()


def test_pages_served_without_jekyll():
    assert ".nojekyll" in distributed_files()
