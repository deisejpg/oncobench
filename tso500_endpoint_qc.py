"""Evaluate selected QC checks from the TSO500 v2.0 Local App guide."""

import argparse
import json
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Optional

from qc_evaluator import Rule
from score_responses import read_object


# Local App v2.0 guide, 1000000095997 v02, pp. 23–24.
# Each profile covers selected checks only. No final assay status is derived.
PROFILES = {
    "small_variant": (
        Rule("MEDIAN_EXON_COVERAGE", ">=", Decimal("150")),
        Rule("PCT_EXON_50X", ">=", Decimal("90.0"), Decimal("100")),
        Rule("MEDIAN_INSERT_SIZE", ">=", Decimal("70")),
    ),
    "cnv": (
        Rule("COVERAGE_MAD", "<=", Decimal("0.210")),
        Rule("MEDIAN_BIN_COUNT_CNV_TARGET", ">=", Decimal("1.0")),
    ),
    "rna_fusion": (
        Rule("MEDIAN_CV_GENE_500X", "<=", Decimal("93")),
        Rule("MEDIAN_INSERT_SIZE", ">=", Decimal("80")),
        Rule("TOTAL_ON_TARGET_READS", ">=", Decimal("9000000")),
    ),
}


def evaluate(endpoint: str, metrics: dict[str, Optional[str]]) -> list[dict]:
    if endpoint not in PROFILES:
        raise ValueError(f"unknown endpoint: {endpoint!r}")
    checks = []
    for rule in PROFILES[endpoint]:
        raw = metrics.get(rule.field)
        if raw is None:
            status = "MISSING"
        else:
            if not isinstance(raw, str) or not raw.strip():
                raise ValueError(f"{rule.field}: expected a decimal string or null")
            try:
                value = Decimal(raw)
            except InvalidOperation as error:
                raise ValueError(f"{rule.field}: expected a decimal string") from error
            rule.validate(value)
            status = "FAIL" if rule.violates(value) else "PASS"
        checks.append({
            "field": rule.field, "value": raw, "operator": rule.operator,
            "threshold": str(rule.threshold), "status": status,
        })
    return checks


def evaluate_document(endpoint: str, document: dict) -> list[dict]:
    if document.get("workflow") != "TSO500 Local App 2.0":
        raise ValueError("expected workflow TSO500 Local App 2.0")
    expected_library = "RNA" if endpoint == "rna_fusion" else "DNA"
    if document.get("library") != expected_library:
        raise ValueError(f"{endpoint}: expected a {expected_library} library")
    metrics = document.get("metrics")
    if not isinstance(metrics, dict):
        raise ValueError("expected a metrics object")
    return evaluate(endpoint, metrics)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("endpoint", choices=PROFILES)
    parser.add_argument("metrics", type=Path, help="normalized JSON object for one library and endpoint")
    args = parser.parse_args()
    try:
        checks = evaluate_document(args.endpoint, read_object(args.metrics))
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(checks, indent=2))


if __name__ == "__main__":
    main()
