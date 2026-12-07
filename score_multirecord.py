"""Score the fictional v0.3 multi-record pilot from a saved JSON submission."""

import argparse
import json
from pathlib import Path

from score_responses import FIELDS, decimal_value, read_object


ROOT = Path(__file__).resolve().parent
DRAFT = ROOT / "benchmark" / "v0.3"
LABELS = {"PASS", "FAIL", "INCOMPLETE", "REPORTED", "MISSING_METRIC", "UNKNOWN_SAMPLE"}


def normalize(response):
    if not isinstance(response, dict) or response.keys() != {"findings", "evidence"}:
        raise ValueError("expected findings and evidence objects")
    findings, evidence = response["findings"], response["evidence"]
    if not isinstance(findings, dict) or not isinstance(evidence, dict):
        raise ValueError("findings and evidence must be objects")
    for key, value in findings.items():
        if not key.strip() or not (
            (type(value) is int and value >= 0) or (isinstance(value, str) and value in LABELS)
        ):
            raise ValueError("each finding needs an ID and a nonnegative count or supported label")
    normalized = {}
    for sample_id, fields in evidence.items():
        if not sample_id.strip() or not isinstance(fields, dict) or not fields or fields.keys() - FIELDS:
            raise ValueError("evidence needs a sample ID and recognized metric fields")
        normalized[sample_id] = {
            field: None if value is None else decimal_value(value)
            for field, value in fields.items()
        }
    return findings, normalized


def score(answers, responses, *, validate=normalize):
    unknown = responses.keys() - answers.keys()
    if unknown:
        raise ValueError(f"unknown task IDs: {', '.join(sorted(unknown))}")
    tasks = {}
    for task_id, answer in answers.items():
        expected = validate(answer)
        checks = {"findings": False, "evidence": False}
        submitted = task_id in responses
        if submitted:
            try:
                actual = validate(responses[task_id])
            except ValueError as error:
                raise ValueError(f"{task_id}: {error}") from error
            actual_findings, actual_evidence = actual
            expected_findings, expected_evidence = expected
            checks = {
                "findings": actual_findings == expected_findings,
                "evidence": actual_evidence == expected_evidence,
            }
        tasks[task_id] = {"submitted": submitted, "exact_match": all(checks.values()), **checks}
    return {
        "total_tasks": len(tasks),
        "submitted_tasks": len(responses),
        "exact_matches": sum(task["exact_match"] for task in tasks.values()),
        "correct_findings": sum(task["findings"] for task in tasks.values()),
        "correct_evidence": sum(task["evidence"] for task in tasks.values()),
        "tasks": tasks,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("submission", type=Path)
    args = parser.parse_args()
    try:
        answers = read_object(DRAFT / "expected_answers.json")
        questions = read_object(DRAFT / "questions.json")
        if len(questions) != 5 or questions.keys() != answers.keys():
            raise ValueError("expected five matching question and answer IDs")
        report = score(answers, read_object(args.submission))
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
