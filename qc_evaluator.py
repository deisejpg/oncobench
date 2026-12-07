"""Apply the fictional OncoBench QC policy v1 to a CSV of sample records."""

import argparse
import csv
import json
from dataclasses import asdict, dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Optional


@dataclass(frozen=True)
class Rule:
    field: str
    operator: str
    threshold: Decimal
    maximum: Optional[Decimal] = None

    def validate(self, value: Decimal) -> None:
        if not value.is_finite() or value < 0:
            raise ValueError(f"{self.field} must be finite and nonnegative")
        if self.maximum is not None and value > self.maximum:
            raise ValueError(f"{self.field} must be at most {self.maximum}")

    def violates(self, value: Decimal) -> bool:
        if self.operator == ">=":
            return value < self.threshold
        return value > self.threshold


RULES = (
    Rule("mean_target_depth_x", ">=", Decimal("150")),
    Rule("mapped_reads_pct", ">=", Decimal("85"), Decimal("100")),
    Rule("duplicate_reads_pct", "<=", Decimal("40"), Decimal("100")),
)
COLUMNS = ("sample_id", "run_id", *(rule.field for rule in RULES))


@dataclass(frozen=True)
class Sample:
    sample_id: str
    run_id: str
    mean_target_depth_x: Optional[Decimal]
    mapped_reads_pct: Optional[Decimal]
    duplicate_reads_pct: Optional[Decimal]


@dataclass(frozen=True)
class Evidence:
    field: str
    value: Optional[str]
    operator: str
    threshold: str


@dataclass(frozen=True)
class Result:
    sample_id: str
    run_id: str
    status: str
    failing_fields: tuple[str, ...]
    missing_fields: tuple[str, ...]
    evidence: tuple[Evidence, ...]


def _parse_metric(raw: str, field: str) -> Optional[Decimal]:
    if raw == "":
        return None
    try:
        return Decimal(raw)
    except InvalidOperation as error:
        raise ValueError(f"{field} must be a number or blank") from error


def load_samples(path: Path) -> list[Sample]:
    """Read and validate a CSV, reporting errors with the file and line."""
    samples = []
    seen_sample_ids = set()
    with path.open(encoding="utf-8", newline="") as source:
        reader = csv.reader(source, strict=True)
        try:
            header = next(reader, [])
            if len(header) != len(COLUMNS) or set(header) != set(COLUMNS):
                raise ValueError(f"expected columns: {', '.join(COLUMNS)}")
            for row in reader:
                if len(row) != len(header):
                    raise ValueError(f"expected {len(header)} cells, got {len(row)}")
                cells = dict(zip(header, row))
                sample_id = cells["sample_id"].strip()
                run_id = cells["run_id"].strip()
                if not sample_id or not run_id:
                    raise ValueError("sample_id and run_id must be nonempty")
                if sample_id in seen_sample_ids:
                    raise ValueError(f"duplicate sample_id {sample_id!r}")
                metrics = {}
                for rule in RULES:
                    value = _parse_metric(cells[rule.field], rule.field)
                    if value is not None:
                        rule.validate(value)
                    metrics[rule.field] = value
                samples.append(Sample(sample_id, run_id, **metrics))
                seen_sample_ids.add(sample_id)
            if not samples:
                raise ValueError("expected at least one sample")
        except (csv.Error, ValueError) as error:
            raise ValueError(f"{path}:{max(1, reader.line_num)}: {error}") from error
    return samples


def evaluate_sample(sample: Sample) -> Result:
    """Classify a sample and return its complete policy evidence."""
    failing_fields = []
    missing_fields = []
    evidence = []
    for rule in RULES:
        value = getattr(sample, rule.field)
        if value is None:
            missing_fields.append(rule.field)
        else:
            rule.validate(value)
            if rule.violates(value):
                failing_fields.append(rule.field)
        evidence.append(
            Evidence(
                field=rule.field,
                value=None if value is None else str(value),
                operator=rule.operator,
                threshold=str(rule.threshold),
            )
        )

    status = "PASS"
    if failing_fields:
        status = "FAIL"
    elif missing_fields:
        status = "INCOMPLETE"
    return Result(
        sample.sample_id,
        sample.run_id,
        status,
        tuple(failing_fields),
        tuple(missing_fields),
        tuple(evidence),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", type=Path, help="path to a sample QC CSV")
    args = parser.parse_args()
    try:
        results = [asdict(evaluate_sample(sample)) for sample in load_samples(args.csv_path)]
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
