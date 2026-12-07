"""Export independent no-tool baseline prompts as JSON keyed by task ID."""

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def build_prompts():
    benchmark = ROOT / "benchmark"
    questions = json.loads((benchmark / "questions.json").read_text(encoding="utf-8"))
    guide = (benchmark / "README.md").read_text(encoding="utf-8")
    instructions = guide.split("## Response instructions\n", 1)[1].split(
        "\nFor a saved submission,", 1
    )[0].strip()
    policy = (ROOT / "QC_POLICY.md").read_text(encoding="utf-8").strip()
    records = (ROOT / "qc_samples.csv").read_text(encoding="utf-8").strip()
    context = f"{instructions}\n\nQC policy\n\n{policy}\n\nCSV records\n\n{records}"
    return {
        task_id: f"{context}\n\nSample ID: {task['sample_id']}\nQuestion: {task['question']}\n"
        for task_id, task in questions.items()
    }


if __name__ == "__main__":
    print(json.dumps(build_prompts(), ensure_ascii=False, indent=2))
