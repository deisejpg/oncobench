"""Run and score all ten OncoBench tasks through the OpenAI Responses API."""

import argparse
import getpass
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from importlib.metadata import PackageNotFoundError
from pathlib import Path

from export_baseline_prompts import ROOT, build_prompts
from score_responses import load_answer_key, normalize, score, unique_object


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def run(client, directory, prompts, answers, settings, respond=None, *, validate=normalize, grade=score):
    submissions = {}
    issues = {}
    for task_id, prompt in prompts.items():
        print(f"Running {task_id}", flush=True)
        try:
            response = (
                client.responses.create(input=prompt, **settings) if respond is None
                else respond(client, directory, task_id, prompt, settings)
            )
        except ValueError as error:
            issues[task_id] = str(error)
            write_json(directory / "format-issues.json", issues)
            continue
        (directory / f"{task_id}.api.json").write_text(
            response.model_dump_json(indent=2) + "\n", encoding="utf-8",
        )
        try:
            if response.status != "completed":
                raise ValueError(f"API response status: {response.status}")
            answer = json.loads(response.output_text, object_pairs_hook=unique_object)
            validate(answer)
        except ValueError as error:
            issues[task_id] = str(error)
        else:
            submissions[task_id] = answer
        write_json(directory / "responses.json", submissions)
        write_json(directory / "format-issues.json", issues)
    write_json(directory / "responses.json", submissions)
    report = grade(answers, submissions)
    write_json(directory / "score-report.json", report)
    return report


def main():
    from openai import APIError, OpenAI, __version__

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new directory for run artifacts")
    parser.add_argument("--mcp", action="store_true", help="retrieve source records through local MCP")
    args = parser.parse_args()
    prompts = build_prompts()
    answers = load_answer_key()
    if prompts.keys() != answers.keys():
        parser.error("prompt IDs differ from the validated answer key")
    settings = {
        "model": "gpt-6.1-terra",
        "reasoning": {"effort": "low"},
        "tools": [],
        "store": False,
        "max_output_tokens": 2048,
    }
    metadata = {"condition": "inline-csv"}
    respond = None
    if args.mcp:
        import mcp_api

        try:
            metadata = mcp_api.metadata()
        except PackageNotFoundError:
            parser.error("install requirements-mcp.txt in the active Python environment")
        prompts, settings = mcp_api.prepare(prompts, settings)
        respond = mcp_api.respond
    key = os.getenv("OPENAI_API_KEY") or getpass.getpass("OpenAI API key: ")
    if not key.strip():
        parser.error("an API key is required")
    try:
        args.output.mkdir(mode=0o700)
    except OSError as error:
        parser.error(str(error))
    write_json(args.output / "prompts.json", prompts)
    write_json(args.output / "run.json", {
        "started_at": datetime.now(timezone.utc).isoformat(),
        "checkout": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True,
        ).strip(),
        "openai_sdk": __version__,
        "settings": settings,
        **metadata,
    })
    client = OpenAI(
        api_key=key.strip(), base_url="https://api.openai.com/v1",
        max_retries=0, timeout=60,
    )
    try:
        run(client, args.output, prompts, answers, settings, respond)
    except APIError as error:
        failure = {"type": type(error).__name__, "status_code": getattr(error, "status_code", None)}
        write_json(args.output / "api-error.json", failure)
        print(f"API run stopped: {failure}. See {args.output}.", file=sys.stderr)
        return 1
    print(f"Score report: {args.output / 'score-report.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
