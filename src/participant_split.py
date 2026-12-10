"""Split a text report into a public (group-level) copy and the full per-participant copy.

The full report goes to the participant-level folder (``src.config.DIR_PARTICIPANT``, under the
gitignored ``archive/``). The public copy keeps every line of the report except the blocks that
give values for single participants; each removed block is replaced by one pointer line. Lines are
copied, never recomputed, so every number in the public copy equals the full report.

A block is a run of non-empty lines. A line is participant-level when it names one or two
participant codes and carries any digit besides the codes, or when it names three or more codes
and gives a value right after one of them (``S1 61.24``). Cohort lists of codes are group-level,
and so are lines with a group test statistic such as ``t(15) =``. A block is removed when its
first line or at least half of its lines are participant-level, otherwise only those lines are
removed.
"""

from __future__ import annotations

import re
from pathlib import Path

CODE_RE = re.compile(r"(?<![\w.-])(?:sub-)?(?:S\d{1,2}|0\d\d)(?![\w.])")
NUMBER_RE = re.compile(r"\d")
GROUP_STAT_RE = re.compile(r"\bt\(\d+\)\s*=")
CODE_VALUE_RE = re.compile(CODE_RE.pattern + r"\s*[:=]?\s*[+-]?\d")


def is_participant_line(line: str) -> bool:
    """Return True if the line gives a value for single participants."""
    codes = CODE_RE.findall(line)
    if not codes or GROUP_STAT_RE.search(line):
        return False
    if len(set(codes)) >= 3:
        return bool(CODE_VALUE_RE.search(line))
    rest = CODE_RE.sub(" ", line)
    return bool(NUMBER_RE.search(rest)) or bool(re.search(r"==|--|vs\b", rest))


def public_text(text: str, participant_name: str) -> str:
    """Return the report without its per-participant blocks (one pointer line per block)."""
    pointer = f"  [per-participant lines: {participant_name} (participant level, not distributed)]"
    out, block = [], []

    def flush() -> None:
        if not block:
            return
        flags = [is_participant_line(x) for x in block]
        if flags[0] or (sum(flags) and sum(flags) * 2 >= len(block)):
            out.append(pointer)
        else:
            out.extend(x if not f else pointer for x, f in zip(block, flags, strict=True))
        block.clear()

    for line in text.splitlines():
        if line.strip():
            block.append(line)
        else:
            flush()
            out.append(line)
    flush()
    # collapse repeated pointers from adjacent removed lines or blocks (blank lines between)
    dedup: list[str] = []
    for x in out:
        if x == pointer:
            prev = [i for i, y in enumerate(dedup) if y.strip()]
            if prev and dedup[prev[-1]] == pointer:
                del dedup[prev[-1] + 1 :]
                continue
        dedup.append(x)
    return "\n".join(dedup) + ("\n" if text.endswith("\n") else "")


def write_split(
    text: str, public_path: Path, participant_path: Path, encoding: str | None = None
) -> None:
    """Write the full report to ``participant_path`` and the public copy to ``public_path``."""
    participant_path = Path(participant_path)
    participant_path.parent.mkdir(parents=True, exist_ok=True)
    participant_path.write_text(text, encoding=encoding)
    rel = "archive/participant_level/" + "/".join(participant_path.parts[-2:])
    Path(public_path).parent.mkdir(parents=True, exist_ok=True)
    Path(public_path).write_text(public_text(text, rel), encoding=encoding)
