# Roadmap

## v0.1 — Minimal working benchmark

| Session | Deliverable | Done when |
| --- | --- | --- |
| 1 | Repository foundation | Four planning documents committed |
| 2 | Fictional QC dataset | 10 records, a data dictionary and a fictional policy are documented |
| 3 | Reference evaluator | Python functions return deterministic statuses and evidence; tests cover missing and boundary values |
| 4 | Benchmark tasks | 10 questions have independently reviewed expected structured answers |
| 5 | Scoring harness | One command scores a saved set of responses and produces a report |
| 6 | First release | Instructions reproduce the example run; limitations are documented; release is tagged v0.1 |

## v0.2 — Tool-assisted evaluation

After v0.1 is complete: implement read-only MCP retrieval tools, run a controlled comparison with the same benchmark tasks, and report accuracy and evidence quality.

## Backlog (not active)

- Somatic variant evidence tasks.
- Variant annotation retrieval.
- Additional models and datasets.
- OMOP integration, if a distinct research question warrants it.

## Session rules

One deliverable per session. Commit completed work and update PROGRESS.md before ending. Put new ideas in the backlog. Split any task that spans more than two sessions. Do not expand v0.1 before release.
