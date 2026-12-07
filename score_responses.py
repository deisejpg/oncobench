"""Score a saved OncoBench v0.1 response file and print a JSON report."""

import argparse
import json
import re
from dataclasses import asdict
from decimal import Decimal, InvalidOperation
from pathlib import Path

from qc_evaluator import RULES, evaluate_sample, load_samples


ROOT = Path(__file__).resolve().parent
FIELDS = {rule.field for rule in RULES}
CHECKS = ("sample_id", "run_id", "status", "failing_fields", "missing_fields", "evidence")
DECIMAL = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def read_object(path):
    try:
        value = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
        if not isinstance(value, dict):
            raise ValueError("expected a JSON object keyed by task ID")
    except (OSError, ValueError) as error:
        raise ValueError(f"{path}: {error}") from error
    return value


def decimal_value(value):
    if isinstance(value, str) and DECIMAL.fullmatch(value):
        try:
            return Decimal(value)
        except InvalidOperation:
            pass
    raise ValueError("expected a finite decimal string")


def normalize(answer):
    if not isinstance(answer, dict) or answer.keys() != set(CHECKS):
        raise ValueError(f"expected response keys: {', '.join(CHECKS)}")
    normalized = answer.copy()
    for key in ("sample_id", "run_id"):
        if not isinstance(answer[key], str) or not answer[key].strip():
            raise ValueError(f"{key} must be a nonempty string")
    if answer["status"] not in ("PASS", "FAIL", "INCOMPLETE"):
        raise ValueError("status must be PASS, FAIL, or INCOMPLETE")
    for key in ("failing_fields", "missing_fields"):
        fields = answer[key]
        if not isinstance(fields, list) or any(
            not isinstance(field, str) or field not in FIELDS for field in fields
        ):
            raise ValueError(f"{key} must be an array of metric names")
        if len(set(fields)) != len(fields):
            raise ValueError(f"{key} contains a duplicate field")
        normalized[key] = set(fields)

    evidence = {}
    if not isinstance(answer["evidence"], list):
        raise ValueError("evidence must be an array")
    for item in answer["evidence"]:
        if not isinstance(item, dict) or item.keys() != {"field", "value", "operator", "threshold"}:
            raise ValueError("each evidence entry must have field, value, operator, and threshold")
        field = item["field"]
        if not isinstance(field, str) or field not in FIELDS:
            raise ValueError("evidence field must be a metric name")
        if field in evidence:
            raise ValueError(f"duplicate evidence field {field!r}")
        operator = item["operator"]
        if operator not in (">=", "<="):
            raise ValueError("evidence operator must be >= or <=")
        try:
            value = None if item["value"] is None else decimal_value(item["value"])
            evidence[field] = (value, operator, decimal_value(item["threshold"]))
        except ValueError as error:
            raise ValueError(f"evidence for {field}: {error}") from error
    normalized["evidence"] = evidence
    return normalized


def load_answer_key():
    questions = read_object(ROOT / "benchmark" / "questions.json")
    answers = read_object(ROOT / "benchmark" / "expected_answers.json")
    reference = {}
    for sample in load_samples(ROOT / "qc_samples.csv"):
        result = asdict(evaluate_sample(sample))
        for key in ("failing_fields", "missing_fields", "evidence"):
            result[key] = list(result[key])
        reference[sample.sample_id] = result
    if len(questions) != 10 or questions.keys() != answers.keys() or len(reference) != 10:
        raise ValueError("benchmark must contain ten matching tasks, answers, and samples")
    samples = set()
    prompts = set()
    for task_id, task in questions.items():
        if not isinstance(task, dict) or task.keys() != {"sample_id", "question"}:
            raise ValueError(f"{task_id}: invalid question entry")
        prompt, sample_id = task["question"], task["sample_id"]
        if not isinstance(prompt, str) or not prompt.strip() or prompt in prompts:
            raise ValueError(f"{task_id}: question must be nonempty and unique")
        if not isinstance(sample_id, str) or sample_id not in reference or sample_id in samples:
            raise ValueError(f"{task_id}: expected a unique sample from the CSV")
        if answers[task_id] != reference[sample_id]:
            raise ValueError(f"{task_id}: expected answer disagrees with the CSV and reference policy")
        samples.add(sample_id)
        prompts.add(prompt)
    return answers


def score(answers, responses):
    unknown = responses.keys() - answers.keys()
    if unknown:
        raise ValueError(f"unknown task IDs: {', '.join(sorted(unknown))}")

    totals = dict.fromkeys(CHECKS, 0)
    tasks = {}
    for task_id, answer in answers.items():
        if task_id not in responses:
            tasks[task_id] = {"submitted": False, "correct": False, "checks": dict.fromkeys(CHECKS, False)}
            continue
        try:
            actual = normalize(responses[task_id])
        except ValueError as error:
            raise ValueError(f"{task_id}: {error}") from error
        expected = normalize(answer)
        checks = {key: actual[key] == expected[key] for key in CHECKS}
        for key, correct in checks.items():
            totals[key] += correct
        tasks[task_id] = {"submitted": True, "correct": all(checks.values()), "checks": checks}

    return {
        "total_tasks": len(answers),
        "submitted_tasks": len(responses),
        "exact_matches": sum(task["correct"] for task in tasks.values()),
        "correct_by_check": totals,
        "tasks": tasks,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("responses", type=Path, help="JSON responses keyed by task ID")
    args = parser.parse_args()
    try:
        report = score(load_answer_key(), read_object(args.responses))
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
