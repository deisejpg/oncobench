# OncoBench

An open, reproducible benchmark for evaluating how AI assistants reason about quality-control records in oncology sequencing workflows.

## Research question

How accurately can an assistant apply a documented QC policy to fictional sample-level records, cite the evidence behind its conclusions, and recognize incomplete information? Does access to structured retrieval tools improve performance?

## Status

The initial synthetic dataset and fictional QC policy are available. No benchmark evaluation results yet. The first release will add benchmark tasks and deterministic scoring. MCP integration is planned for a subsequent release.

## Scope

- Fictional human oncology DNA sequencing QC records only.
- Educational benchmark policies, not validated clinical thresholds.
- No patient data, employer-specific data, or clinical recommendations.

## Project navigation

- [Synthetic QC records](qc_samples.csv): ten fictional sample-level records.
- [Data dictionary](DATA_DICTIONARY.md): field meanings, units, and missing values.
- [QC policy](QC_POLICY.md): fictional evaluation rules and status definitions.
- [Roadmap](ROADMAP.md): releases and completion criteria.
- [Progress](PROGRESS.md): session history and the next task.
- [Decisions](DECISIONS.md): design choices and scope boundaries.
