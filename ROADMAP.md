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

## v0.2 — Tool-assisted evaluation (complete)

| Milestone | Done when |
| --- | --- |
| 1. Verify the no-tool baseline | Completed. All ten replies and the 10/10 score were verified against the saved inputs and scorer. |
| 2. Implement read-only MCP retrieval | Completed. A local stdio server exposes a single fictional sample lookup. Tests verify each source value and blank, unknown IDs, and the tool contract. |
| 3. Run the paired comparison | Completed. Both runs used the same questions, rule text, answer format, model, reasoning effort, and scorer. The baseline receives the CSV inline. The comparison retrieves the named CSV row through MCP. Preserve request settings, raw replies, tool calls and outputs, and per-task scores. |
| 4. Review and release v0.2 | Completed. [Results](RESULTS.md) document the paired outcomes and limitations. The clean checkout checks passed and the release is tagged locally. |

This comparison evaluates two ways of supplying the source records. The inline condition sees all ten rows, while the retrieval condition can request the row it needs. The baseline is already at the accuracy ceiling for this set. The ten cases support descriptive comparisons, and any claim of improvement would require a separate, more discriminating task set.

## v0.3 — OPA-first synthetic research release

| Gate | Acceptance criteria |
| --- | --- |
| Source review | Keep OPA GX as the first worked example. Record the status of native layout verification. OCA+ and TSO500 stay as follow-on tracks. |
| Task set | Review multi-record tasks and assay-specific expected answers against their exact sources. Label synthetic and sequencing-derived inputs. |
| Scoring and retrieval | Extend the harness for multi-record evidence. Keep rules scoped to assay, software version, and endpoint; expose raw observations through read-only tools. |
| Comparison and release | Verify the paired OPA pilot and reviewer report. Freeze a harder evaluation before comparing models or claiming a retrieval benefit. Record limitations and reproduce the release from a clean checkout. |

Targeted RNA fusion QC belongs with its oncology assay. Bulk expression RNA-seq and benchmarking variant callers are separate project candidates.

## Backlog (not active)

- OCA+ and TSO500 native export validation and scored cases.
- Somatic variant evidence tasks.
- Variant annotation retrieval.
- Additional models and datasets.
- OMOP integration, if a distinct research question warrants it.

## Session rules

One deliverable per session. Commit completed work and update PROGRESS.md before ending. Put new ideas in the backlog. Split any task that spans more than two sessions. Do not expand v0.1 before release.
