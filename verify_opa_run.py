"""Recompute an OPA pilot comparison and verify its stored MCP records."""

import argparse
import json
from pathlib import Path

from opa_pilot import PILOT, grade, normalize, prepare, records
from run_multirecord_comparison import SETTINGS
from score_responses import read_object, unique_object


def check(condition, message):
    if not condition:
        raise ValueError(message)


def verify(root):
    questions = read_object(PILOT / "questions.json")
    key = read_object(PILOT / "expected_answers.json")
    comparison = read_object(root / "comparison.json")
    samples = records()
    summary = {}
    for arm in ("inline", "mcp"):
        directory = root / arm
        read = lambda name: read_object(directory / name)
        check(read("prompts.json") == prepare(questions, arm == "mcp"), f"{arm}: prompt drift")
        metadata = read("run.json")
        settings = metadata["settings"]
        check(metadata["suite"] == "opa-pilot" and all(
            settings.get(field) == value for field, value in SETTINGS.items()
        ), f"{arm}: settings mismatch")
        check([tool["name"] for tool in settings["tools"]] == (
            ["get_opa_sample"] if arm == "mcp" else []
        ), f"{arm}: tool settings mismatch")
        submitted = read("responses.json")
        issues = read("format-issues.json")
        check(not submitted.keys() & issues.keys() and submitted.keys() | issues.keys() == questions.keys(),
              f"{arm}: incomplete or conflicting task records")
        for task in questions:
            raw = read(f"{task}.api.json")
            check(raw["model"] == settings["model"], f"{arm}/{task}: unexpected model")
            text = "".join(part["text"] for item in raw["output"] if item["type"] == "message"
                           for part in item["content"] if part["type"] == "output_text")
            try:
                if raw["status"] != "completed":
                    raise ValueError(f"API response status: {raw['status']}")
                reply = json.loads(text, object_pairs_hook=unique_object)
                normalize(reply)
            except ValueError as error:
                check(issues.get(task) == str(error), f"{arm}/{task}: validation record mismatch")
            else:
                check(task in submitted and reply == submitted[task], f"{arm}/{task}: raw reply mismatch")
        report = grade(key, submitted)
        check(report == read("score-report.json") == comparison[arm], f"{arm}: score mismatch")
        final_files = {directory / f"{task}.api.json" for task in questions}
        turn_files = set(directory.glob("*.turn-*.api.json"))
        calls = 0
        expected_tools = set()
        for path in sorted(turn_files):
            raw = read_object(path)
            check(raw["model"] == settings["model"], f"{path}: unexpected model")
            for call in (item for item in raw["output"] if item["type"] == "function_call"):
                check(call["name"] == "get_opa_sample", f"{path}: unexpected tool")
                sample = json.loads(call["arguments"], object_pairs_hook=unique_object)["sample_id"]
                tool_path = path.with_name(path.name.removesuffix(".api.json") + ".mcp.json")
                expected_tools.add(tool_path)
                result = read_object(tool_path)
                if sample in samples:
                    check(result["isError"] is False and result["structuredContent"] == samples[sample],
                          f"{path}: tool result mismatch")
                else:
                    check(result["isError"] is True, f"{path}: unknown sample was not rejected")
                calls += 1
        check(expected_tools == set(directory.glob("*.turn-*.mcp.json")), f"{arm}: MCP transcript mismatch")
        if arm == "mcp":
            for task in questions:
                turns = sorted(directory.glob(f"{task}.turn-*.api.json"))
                check(bool(turns) and read_object(turns[-1]) == read(f"{task}.api.json"),
                      f"{task}: final API reply does not match the last MCP turn")
            check({path.name.split(".")[0] for path in turn_files} == questions.keys(),
                  "mcp: missing API turn transcript")
        else:
            check(not turn_files, "inline: unexpected tool turns")
        api_files = turn_files if arm == "mcp" else final_files
        summary[arm] = {
            "exact_matches": report["exact_matches"], "total_tasks": report["total_tasks"],
            "format_issues": len(issues), "tool_calls": calls, "api_responses": len(api_files),
        }
        timing = directory / "timing.json"
        summary[arm]["elapsed_seconds"] = read_object(timing)["elapsed_seconds"] if timing.is_file() else None
        for token_field in ("input_tokens", "output_tokens"):
            usages = [(read_object(path).get("usage") or {}).get(token_field) for path in api_files]
            summary[arm][token_field] = sum(usages) if all(type(value) is int for value in usages) else None
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_directory", type=Path)
    args = parser.parse_args()
    try:
        summary = verify(args.run_directory)
    except (ValueError, KeyError, TypeError) as error:
        parser.error(str(error))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
