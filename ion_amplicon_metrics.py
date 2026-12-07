"""Read documented Ion Reporter amplicon counts for OncoBench v0.3."""

import argparse
import csv
import json
from decimal import Decimal
from pathlib import Path


COLUMNS = ("Region", "Total", "TotalE2E")


def read_amplicon_metrics(path: Path) -> list[dict]:
    """Return per-amplicon counts and a benchmark-derived percent."""
    rows = []
    seen = set()
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, delimiter="\t", strict=True)
        header = reader.fieldnames or []
        if len(header) != len(set(header)) or not set(COLUMNS).issubset(header):
            raise ValueError(f"{path}: expected distinct TSV columns including {', '.join(COLUMNS)}")
        try:
            for row in reader:
                if None in row or None in row.values():
                    raise ValueError("row width differs from the header")
                region = row["Region"].strip()
                if not region or region in seen:
                    raise ValueError("Region must be nonempty and unique")
                if any(not row[key].isascii() or not row[key].isdecimal() for key in COLUMNS[1:]):
                    raise ValueError("Total and TotalE2E must be nonnegative integer counts")
                total, end_to_end = int(row["Total"]), int(row["TotalE2E"])
                if end_to_end > total:
                    raise ValueError("TotalE2E exceeds Total")
                rows.append({
                    "region": region,
                    "assigned_reads": total,
                    "end_to_end_reads": end_to_end,
                    "derived_end_to_end_pct": (
                        None if total == 0 else str(round(Decimal(100 * end_to_end) / total, 6))
                    ),
                    "source_line": reader.line_num,
                })
                seen.add(region)
            if not rows:
                raise ValueError("no amplicon data rows")
        except (ValueError, csv.Error) as error:
            raise ValueError(f"{path}:{reader.line_num}: {error}") from error
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("export", type=Path)
    args = parser.parse_args()
    try:
        rows = read_amplicon_metrics(args.export)
    except (ValueError, OSError, csv.Error) as error:
        parser.error(str(error))
    print(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()
