# Design decisions

## D001 — Separate OMOP and OncoBench

Accepted 2026-11-24. OncoBench focuses on oncology QC reasoning. OMOP is an independent project; integration is deferred to avoid unnecessary scope.

## D002 — Small fictional first release

Accepted 2026-11-24. Start with 10 fictional human oncology DNA sequencing QC records and 10 benchmark questions. Use generic sample-level metrics and a fictional policy independent of any employer assay. No real patient data or proprietary thresholds.

## D003 — Deterministic evaluation before MCP

Accepted 2026-11-24. Build structured expected answers and scoring in Python first. Use plain text data formats; add SQLite when retrieval requires it. Add MCP in v0.2 so the original benchmark provides a stable comparison.

## D004 — Evidence and uncertainty

Accepted 2026-11-24. Benchmark outcomes will evaluate policy adherence, supporting record references and explicit recognition of missing information. Results assess benchmark behavior, not clinical suitability.
