"""Overground cohort codes in src/config_jacobsen.py against the duplicate-recording audit.

The full audit report is participant-level and is kept only locally
(archive/participant_level/jacobsen/); on a fresh clone the archive check is skipped and only the
public group report (results/jacobsen/) is checked.
"""

from __future__ import annotations

import pytest

from src import config_jacobsen as cj
from src.config import participant_dir, results_dir
from src.qc import DUPLICATE_REPORT, load_cohort_variants, parse_cohort_variants

EXPECTED = {"FULL": 18, "PRIMARY": 14, "MINIMAL": 16}


def test_cohort_sizes_and_nesting():
    variants = load_cohort_variants()
    assert {k: len(v) for k, v in variants.items()} == EXPECTED
    assert variants["FULL"] == cj.SUBJECTS
    assert set(variants["PRIMARY"]) < set(variants["MINIMAL"]) < set(variants["FULL"])


def test_cohorts_match_public_group_report():
    report = results_dir("jacobsen") / DUPLICATE_REPORT
    if not report.exists():
        pytest.skip(f"{report} not present")
    assert parse_cohort_variants(report) == load_cohort_variants()


def test_cohorts_match_archived_audit():
    report = participant_dir("jacobsen") / DUPLICATE_REPORT
    if not report.exists():
        pytest.skip("participant-level audit not present (fresh clone)")
    assert parse_cohort_variants(report) == load_cohort_variants()
