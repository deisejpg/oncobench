"""Run the two conditions of the fictional v0.3 multi-record pilot."""

import argparse
import asyncio
import getpass
import json
import os
import subprocess
from time import perf_counter
from importlib.metadata import version
from pathlib import Path

import opa_pilot
from mcp_api import lookup
from run_api_baseline import run, write_json
from score_multirecord import DRAFT, ROOT, normalize, score
from score_responses import read_object, unique_object


INSTRUCTIONS = (
    "Apply the policy below to the fictional records. Return only a JSON object "
    "with findings and evidence objects. Use integer counts or the exact labels "
    "requested for findings. Put those IDs directly under findings, without grouping keys. "
    "Include only explicitly requested findings and evidence. For evidence, use sample IDs as keys and map each "
    "requested metric name to a decimal string, or JSON null for a blank cell."
)
SETTINGS = {
    "model": "gpt-6.1-terra",
    "reasoning": {"effort": "low"},
    "max_output_tokens": 2048,
    "store": False,
}
MAX_LOOKUPS = 3


def tool(name, description, argument, types):
    return {
        "type": "function", "name": name, "description": description, "strict": True,
        "parameters": {
            "type": "object", "properties": {argument: {"type": types}},
            "required": [argument], "additionalProperties": False,
        },
    }


TOOLS = [
    tool("get_sample", "Get one record by exact sample ID.", "sample_id", "string"),
    tool("list_samples", "List records. Use a null run ID for all rows.", "run_id", ["string", "null"]),
]


def prepare(questions, assisted):
    policy = (ROOT / "QC_POLICY.md").read_text(encoding="utf-8").strip()
    records = (ROOT / "qc_samples.csv").read_text(encoding="utf-8").strip()
    source = (
        "Use the available tools to retrieve the relevant records."
        if assisted else f"CSV records\n\n{records}"
    )
    return {
        task_id: f"{INSTRUCTIONS}\n\n{policy}\n\n{source}\n\n{question}\n"
        for task_id, question in questions.items()
    }


def respond(client, directory, task_id, prompt, settings):
    if not settings["tools"]:
        final = client.responses.create(input=prompt, **settings)
        if final.model != settings["model"]:
            raise RuntimeError("API returned a different model")
        return final

    history = [{"role": "user", "content": prompt}]
    for turn in range(MAX_LOOKUPS + 1):
        choice = "required" if turn == 0 else "none" if turn == MAX_LOOKUPS else "auto"
        response = client.responses.create(input=history, tool_choice=choice, **settings)
        (directory / f"{task_id}.turn-{turn + 1}.api.json").write_text(
            response.model_dump_json(indent=2) + "\n", encoding="utf-8",
        )
        if response.model != settings["model"]:
            raise RuntimeError("API returned a different model")
        calls = [item for item in response.output if item.type == "function_call"]
        if response.status != "completed" or (not calls and turn > 0):
            return response
        if len(calls) != 1 or turn == MAX_LOOKUPS:
            raise ValueError("expected one lookup within the tool budget")
        call = calls[0]
        if call.name not in {spec["name"] for spec in settings["tools"]}:
            raise ValueError("unrecognized tool")
        key = "run_id" if call.name == "list_samples" else "sample_id"
        args = json.loads(call.arguments, object_pairs_hook=unique_object)
        if not isinstance(args, dict) or args.keys() != {key}:
            raise ValueError("unexpected lookup arguments")
        value = args[key]
        if not isinstance(value, str) and not (value is None and key == "run_id"):
            raise ValueError("invalid lookup argument")
        result = asyncio.run(lookup(
            args, name=call.name, multi_record=True, opa_pilot=call.name == "get_opa_sample",
        ))
        (directory / f"{task_id}.turn-{turn + 1}.mcp.json").write_text(
            result.model_dump_json(by_alias=True, indent=2) + "\n", encoding="utf-8",
        )
        payload = (
            {"error": [part.text for part in result.content if part.type == "text"]}
            if result.isError else result.structuredContent
        )
        if not isinstance(payload, dict):
            raise RuntimeError("MCP returned an unexpected result")
        history.extend(item.model_dump(exclude_none=True) for item in response.output)
        history.append({
            "type": "function_call_output", "call_id": call.call_id,
            "output": json.dumps(payload),
        })
    raise RuntimeError("tool loop ended without a final response")


def run_pair(client, root, questions, answers, metadata, *, opa=False):
    reports = {}
    make_prompts = opa_pilot.prepare if opa else prepare
    validate = opa_pilot.normalize if opa else normalize
    grade = opa_pilot.grade if opa else score
    tools = [tool("get_opa_sample", "Get source-linked fictional OPA observations by sample ID.",
                  "sample_id", "string")] if opa else TOOLS
    for mode in ("inline", "mcp"):
        print(f"Condition: {mode}", flush=True)
        directory = root / mode
        directory.mkdir()
        assisted = mode == "mcp"
        prompts = make_prompts(questions, assisted)
        settings = {**SETTINGS, "tools": tools if assisted else []}
        if assisted:
            settings.update(parallel_tool_calls=False, include=["reasoning.encrypted_content"])
        write_json(directory / "prompts.json", prompts)
        write_json(directory / "run.json", {
            **metadata, "settings": settings, "max_lookups_per_task": MAX_LOOKUPS if assisted else 0,
        })
        started = perf_counter()
        reports[mode] = run(
            client, directory, prompts, answers, settings, respond, validate=validate, grade=grade,
        )
        write_json(directory / "timing.json", {"elapsed_seconds": round(perf_counter() - started, 3)})
    write_json(root / "comparison.json", reports)
    return reports


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new directory for run artifacts")
    parser.add_argument("--opa-pilot", action="store_true", help="run the fictional OPA questions")
    args = parser.parse_args()
    from openai import APIError, OpenAI

    suite = opa_pilot.PILOT if args.opa_pilot else DRAFT
    questions = read_object(suite / "questions.json")
    answers = read_object(suite / "expected_answers.json")
    count = 3 if args.opa_pilot else 5
    if len(questions) != count or questions.keys() != answers.keys():
        parser.error(f"expected {count} matching question and answer IDs")
    validate = opa_pilot.normalize if args.opa_pilot else normalize
    for answer in answers.values():
        validate(answer)
    metadata = {
        "suite": "opa-pilot" if args.opa_pilot else "multi-record",
        "checkout": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "openai_sdk": version("openai"),
        "mcp_sdk": version("mcp"),
    }
    key = (os.getenv("OPENAI_API_KEY") or getpass.getpass("OpenAI API key: ")).strip()
    if not key:
        parser.error("an API key is required")
    try:
        args.output.mkdir(mode=0o700)
    except OSError as error:
        parser.error(str(error))
    client = OpenAI(
        api_key=key, base_url="https://api.openai.com/v1", max_retries=0, timeout=60,
    )
    try:
        run_pair(client, args.output, questions, answers, metadata, opa=args.opa_pilot)
    except (APIError, RuntimeError) as error:
        write_json(args.output / "run-error.json", {
            "type": type(error).__name__, "status_code": getattr(error, "status_code", None),
        })
        print(f"Comparison stopped ({type(error).__name__}). See {args.output}.")
        return 1
    print(f"Comparison report: {args.output / 'comparison.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
