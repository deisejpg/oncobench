"""Load and score the fictional OPA observations pilot."""

import argparse
import json
from pathlib import Path

from opa_inputs import load_inputs
from score_multirecord import DRAFT, score
from score_responses import decimal_value, read_object


FIXTURE = DRAFT / "fixtures" / "opa-synthetic"
PILOT = DRAFT / "opa-pilot"


def records(root=FIXTURE):
    inputs = load_inputs(root / "manifest.json", require_fingerprints=True)
    return {sample: entry["record"] for sample, entry in inputs.items()}


def normalize(response):
    if not isinstance(response, dict) or response.keys() != {"findings", "evidence"}:
        raise ValueError("expected findings and evidence objects")
    findings, evidence = response["findings"], response["evidence"]
    if not isinstance(findings, dict) or not isinstance(evidence, dict):
        raise ValueError("findings and evidence must be objects")
    if any(not isinstance(value, str) or not value.strip() for value in findings.values()):
        raise ValueError("findings must be strings")
    normalized = {}
    for key, entry in evidence.items():
        if not isinstance(entry, dict) or entry.keys() != {"file", "line", "value"}:
            raise ValueError("each evidence item requires file, line, and value")
        path, line, value = entry["file"], entry["line"], entry["value"]
        if not isinstance(path, str) or not path.strip() or type(line) is not int or line < 1:
            raise ValueError("evidence requires a filename and positive line number")
        normalized[key] = (path, line, None if value is None else decimal_value(value))
    return findings, normalized


def grade(answers, submissions):
    return score(answers, submissions, validate=normalize)


def prepare(questions, assisted):
    source = (
        "Use get_opa_sample with the exact sample ID. The manifest contains CONTROL-DEMO-01 "
        "and CONTROL-DEMO-02."
        if assisted else f"Fictional records:\n{json.dumps(records(), indent=2)}"
    )
    instructions = (
        "Return only a JSON object with findings and evidence objects. Findings values are "
        "strings. Each evidence entry is an object with file (exact fixture-relative path), "
        "line (integer), and value (decimal string or null). Use only the keys requested by "
        "the question. Compare reported values without rounding or imputing missing values."
    )
    return {key: f"{instructions}\n\n{source}\n\n{question}\n" for key, question in questions.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("submission", type=Path)
    args = parser.parse_args()
    try:
        report = grade(read_object(PILOT / "expected_answers.json"), read_object(args.submission))
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
