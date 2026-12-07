# OncoBench

**Can an AI assistant reach a sequencing QC conclusion, cite the right source, and recognize when evidence is missing?** OncoBench is a reproducible research benchmark for computational biologists, lab workflow developers, and AI evaluation teams. It scores findings and evidence separately, so reviewers can distinguish a correct conclusion from one backed by the right sample, file, line, and value. It also compares the same tasks with inline data and read-only MCP retrieval.

**Start here:** [Example OPA QC review](benchmark/v0.3/opa-pilot/EXAMPLE_REVIEW.md) · [Run it locally](RUNBOOK.md#quick-start) · [Release notes](RELEASE_NOTES.md)

## Status

**v0.2 paired comparison:** GPT-6.1 Terra scored 10/10 with the full CSV inline and 10/10 with one MCP lookup per task. The ten fictional cases reached the scoring ceiling. See the [results and limitations](RESULTS.md).

**v0.3 synthetic research release:** The OPA-first pilot scored 3/3 in both conditions on fictional exports. Native Genexus validation remains open. OCA+ and TSO500 are follow-on tracks. [OPA results](benchmark/v0.3/opa-pilot/RESULTS.md) · [Source review](references/SOURCE_REVIEW.md)

## Run the benchmark example

From the repository directory with Python 3.9 or later:

```sh
python3 -m unittest -v
python3 qc_evaluator.py qc_samples.csv
python3 score_responses.py benchmark/example_responses.json
```

The evaluator classifies ten fictional records. The scoring example reports eight exact matches out of ten tasks, with nine responses submitted. See the [runbook](RUNBOOK.md) for clean checkout instructions, how to prepare a submission, and how to read the report.

## Scope

- Benchmark inputs are fictional human oncology DNA and targeted RNA QC records. The local OPA report can read supported user-supplied exports.
- Educational benchmark policies, not validated clinical thresholds.
- No patient data, employer-specific data, or clinical recommendations.

## Project navigation

- [Synthetic QC records](qc_samples.csv): ten fictional sample-level records.
- [Data dictionary](DATA_DICTIONARY.md): field meanings, units, and missing values.
- [QC policy](QC_POLICY.md): fictional evaluation rules and status definitions.
- [References and assay documentation](references/README.md)
- [Roadmap](ROADMAP.md): releases and completion criteria.
- [Benchmark tasks and response format](benchmark/README.md)
- [Gate reviews](GATE_REVIEWS.md)
- [Replication log](REPLICATION_LOG.md)
- [Progress](PROGRESS.md): session history and the next task.
- [Decisions](DECISIONS.md): design choices and scope boundaries.
