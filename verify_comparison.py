"""Verify completed OncoBench runs and print their paired scores."""

import argparse
import json
from pathlib import Path

from export_baseline_prompts import ROOT, build_prompts
from mcp_api import prepare
from qc_retrieval import SampleLookup
from score_responses import load_answer_key, read_object, score, unique_object


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_run(directory, prompts, settings, answers):
    read = lambda name: read_object(directory / name)
    require(read("prompts.json") == prompts, f"{directory}: prompt mismatch")
    require(read("run.json")["settings"] == settings, f"{directory}: settings mismatch")
    responses = read("responses.json")
    require(not read("format-issues.json"), f"{directory}: response validation issues")
    require(responses.keys() == prompts.keys(), f"{directory}: incomplete submissions")
    for task_id, answer in responses.items():
        raw = read(f"{task_id}.api.json")
        require(
            raw["status"] == "completed" and raw["model"] == settings["model"],
            f"{directory}/{task_id}: unexpected response status or model",
        )
        content = (
            part["text"] for item in raw["output"] if item["type"] == "message"
            for part in item["content"] if part["type"] == "output_text"
        )
        require(
            json.loads("".join(content), object_pairs_hook=unique_object) == answer,
            f"{directory}/{task_id}: raw reply differs from scored answer",
        )
    report = score(answers, responses)
    require(report == read("score-report.json"), f"{directory}: score mismatch")
    return report


def verify(inline, assisted):
    prompts = build_prompts()
    answers = load_answer_key()
    settings = {
        "model": "gpt-6.1-terra", "reasoning": {"effort": "low"},
        "tools": [], "store": False, "max_output_tokens": 2048,
    }
    tool_prompts, tool_settings = prepare(prompts, settings)
    baseline = verify_run(inline, prompts, settings, answers)
    retrieval = verify_run(assisted, tool_prompts, tool_settings, answers)
    lookup = SampleLookup(ROOT / "qc_samples.csv")
    for task_id, answer in answers.items():
        request = read_object(assisted / f"{task_id}.tool-request.json")
        discussion = [item for item in request["output"] if item["type"] == "function_call"]
        sample_id = answer["sample_id"]
        require(
            request["status"] == "completed" and request["model"] == settings["model"]
            and len(discussion) == 1 and discussion[0]["name"] == "get_sample"
            and json.loads(discussion[0]["arguments"], object_pairs_hook=unique_object)
            == {"sample_id": sample_id},
            f"{task_id}: unexpected lookup request",
        )
        result = read_object(assisted / f"{task_id}.tool-result.json")
        require(
            result["isError"] is False and result["structuredContent"] == lookup.get_sample(sample_id),
            f"{task_id}: tool result differs from the source row",
        )
    return {"inline_csv": baseline, "mcp_retrieval": retrieval}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inline", type=Path)
    parser.add_argument("assisted", type=Path)
    args = parser.parse_args()
    try:
        reports = verify(args.inline, args.assisted)
    except (ValueError, KeyError, TypeError) as error:
        parser.error(str(error))
    print(json.dumps(reports, indent=2))


if __name__ == "__main__":
    main()
