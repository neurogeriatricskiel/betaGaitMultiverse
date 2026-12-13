"""
qc_jacobsen_duplicate_audit.py -- overground raw-data audit: hashes, duplicates, integrity, cohorts.

Purpose
    Read-only duplicate and integrity audit of the overground BIDS data
    (all 19 downloaded subjects; src.duplicate_audit, Checks 1-5) and the
    source of the overground cohorts (FULL n = 18, PRIMARY n = 14,
    MINIMAL n = 16) with their double-stance - swing statistics (08_betaphase_stats
    reduction; spectral PCA applied as in the overground reference, src.reference_input).
    Every other script reads the cohorts from
    jacobsen_duplicate_recordings.txt (src.qc.load_cohort_variants).
Inputs
    datasets/jacobsen/d00_raw/ (all files hashed), datasets/jacobsen/d05_ersp/ (Check 5);
    network: OpenNeuro S3 listing (Check 2, supplementary)
Outputs
    archive/participant_level/jacobsen/jacobsen_dataquality_audit.txt (Checks 1-4)
    results/jacobsen/jacobsen_duplicate_recordings.txt (Check 5, group part)
Manuscript
    Methods 2.1 (duplicate recordings, primary cohort); Results, overground statistic.
Run
    python supplementary/qc/scripts/qc_jacobsen_duplicate_audit.py   (always overground; ~1 min)
"""

import os

os.environ["BETAGAIT_DATASET"] = "jacobsen"

import warnings  # noqa: E402

from src.config import participant_dir, results_dir  # noqa: E402
from src.duplicate_audit import (  # noqa: E402
    Report,
    check_duplicate_groups,
    check_hashes,
    check_load_integrity,
    check_local_manifest,
    check_s3_etags,
    classify_groups,
    duplicate_report_lines,
    summary_lines,
)
from src.participant_split import write_split  # noqa: E402
from src.paths import get_dataset_dirs  # noqa: E402
from src.qc import DUPLICATE_REPORT  # noqa: E402
from src.reference_input import reference_output_path, reference_spca, spca_label  # noqa: E402

AUDIT_REPORT = "jacobsen_dataquality_audit.txt"


def main() -> None:
    """Run Checks 1-5 and write both reports."""
    warnings.filterwarnings("ignore")
    dirs = get_dataset_dirs("jacobsen")
    raw_dir = dirs["raw"]
    report = Report()
    hash_rows, by_fdt, fdt_groups = check_hashes(report, raw_dir)
    report.log("")
    report.header("CHECK 2 -- Cross-check against a shipped manifest / checksum source")
    check_local_manifest(report, raw_dir)
    check_s3_etags(report, raw_dir)
    load_results = check_load_integrity(report, raw_dir)
    check_duplicate_groups(report, raw_dir, fdt_groups, hash_rows)

    report.log("")
    report.header(f"CHECK 5 -- Duplicate-recording group-statistic report (see {DUPLICATE_REPORT})")
    clean, inconsistent = classify_groups(fdt_groups, hash_rows)
    duplicates_path = reference_output_path(results_dir("jacobsen") / DUPLICATE_REPORT)
    spca = reference_spca()
    note = spca_label() if spca else ""
    lines = duplicate_report_lines(clean, inconsistent, dirs["ersp"], spca, note)
    full_path = participant_dir("jacobsen") / duplicates_path.name
    write_split("\n".join(lines) + "\n", duplicates_path, full_path, encoding="utf-8")
    print(f"\nDuplicate-recording report written -> {duplicates_path}")

    audit_path = participant_dir("jacobsen") / AUDIT_REPORT
    summary = summary_lines(len(by_fdt), fdt_groups, load_results)
    audit_path.write_text("\n".join(summary) + "\n" + "\n".join(report.lines) + "\n", "utf-8")
    print(f"\nReport written -> {audit_path}")


if __name__ == "__main__":
    main()
