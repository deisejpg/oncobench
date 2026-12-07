"""Extract source-linked observations from selected OPA export fields."""

import argparse
import csv
import json
from io import StringIO
from pathlib import Path

from score_responses import decimal_value


INFO_FIELDS = {
    "dna": {
        "MAPD": ("mapd", "ratio"),
        "Mapped Reads": ("mapped_reads", "reads"),
        "Mean AQ20 Read Length (bp)": ("mean_aq20_read_length", "bp"),
        "Mean Read Length (bp)": ("mean_read_length", "bp"),
    },
    "rna": {
        "Mapped Fusion Reads": ("mapped_fusion_reads", "reads"),
        "Mean Read Length (bp)": ("mean_read_length", "bp"),
        "RNA Expression Ctrls Detected": ("expression_controls_detected", "count"),
    },
}
COVERAGE_FIELDS = {
    "Percent end-to-end reads": ("end_to_end_reads", "percent"),
    "Total assigned amplicon reads": ("assigned_amplicon_reads", "reads"),
    "Average base coverage depth": ("mean_base_depth", "x"),
    "Uniformity of amplicon coverage": ("amplicon_coverage_uniformity", "percent"),
    "Uniformity of base coverage": ("base_coverage_uniformity", "percent"),
    **{
        f"Target base coverage at {depth}x": (f"target_bases_at_{depth}x", "percent")
        for depth in (1, 100, 500)
    },
    **{
        f"Amplicons with at least {count} {'read' if count == 1 else 'reads'}":
            (f"amplicons_with_{count}_reads", "percent")
        for count in (1, 100, 500)
    },
}


def add_observation(observations, path, line, scope, field, unit, raw):
    try:
        if (scope, field) in observations:
            raise ValueError(f"duplicate field {field} in {scope}")
        value = None
        if raw.upper() not in {"", "N/A", "NA"}:
            value = raw.removesuffix("%").strip() if unit == "percent" else raw
            number = decimal_value(value)
            if number < 0 or (unit == "percent" and number > 100):
                raise ValueError(f"out-of-range value for {field}")
            if unit in {"count", "reads"} and number != number.to_integral_value():
                raise ValueError(f"non-integer count for {field}")
        observations[scope, field] = {
            "scope": scope, "field": field, "unit": unit, "value": value,
            "source": {"file": path.name, "line": line},
        }
    except ValueError as error:
        raise ValueError(f"{path}:{line}: {error}") from error


def read_info(path, *, text=None):
    return read_info_document(path, text=text)[1]


def read_info_document(path, *, text=None):
    with (path.open(encoding="utf-8-sig", newline="") if text is None else StringIO(text, newline="")) as source:
        reader = csv.reader(source, strict=True)
        blocks = [[]]
        for row in reader:
            if not any(cell.strip() for cell in row):
                if blocks[-1]:
                    blocks.append([])
                continue
            blocks[-1].append((reader.line_num, row))
    sample_names = {
        row[1].strip() for block in blocks for _, row in block
        if len(row) > 1 and row[0].strip() == "Sample Name" and row[1].strip()
    }
    if len(sample_names) > 1:
        raise ValueError(f"{path}: multiple distinct Sample Name values")
    observations = {}
    for block in blocks:
        labels = {row[0].strip() for _, row in block}
        scopes = {"dna": "MAPD", "rna": "RNA Expression Ctrls Detected"}
        matching = [scope for scope, marker in scopes.items() if marker in labels]
        if not matching:
            continue
        if len(matching) != 1:
            raise ValueError(f"{path}:{block[0][0]}: mixed DNA and RNA metric markers")
        scope = matching[0]
        for line, row in block:
            spec = INFO_FIELDS[scope].get(row[0].strip())
            if spec is None:
                continue
            if len(row) < 2:
                raise ValueError(f"{path}:{line}: expected a metric value column")
            field, unit = spec
            add_observation(observations, path, line, scope, field, unit, row[1].strip())
    if not observations:
        raise ValueError(f"{path}: no recognized DNA or RNA metric blocks")
    return next(iter(sample_names), None), list(observations.values())


def read_coverage(path, *, text=None):
    observations = {}
    with (path.open(encoding="utf-8-sig") if text is None else StringIO(text)) as source:
        for line, text in enumerate(source, 1):
            label, separator, value = text.partition(":")
            spec = COVERAGE_FIELDS.get(label.strip())
            if spec is None:
                continue
            if not separator:
                raise ValueError(f"{path}:{line}: expected a colon before the metric value")
            field, unit = spec
            add_observation(observations, path, line, "coverage", field, unit, value.strip())
    if not observations:
        raise ValueError(f"{path}: no recognized coverage metrics")
    return list(observations.values())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--info", type=Path, help="one OPA Info.csv export")
    group.add_argument("--coverage", type=Path, help="one OPA coverage summary")
    args = parser.parse_args()
    try:
        observations = read_info(args.info) if args.info else read_coverage(args.coverage)
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
    print(json.dumps(observations, indent=2))


if __name__ == "__main__":
    main()
