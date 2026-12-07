# OncoBench v0.3

OncoBench evaluates whether an assistant can answer sequencing QC questions
and cite the sample, measurement, and source that support its answer. This
research release uses fictional inputs.

- Reproduce an inline versus MCP comparison with separate findings and
  evidence scores.
- Generate a [readable OPA QC review](benchmark/v0.3/opa-pilot/EXAMPLE_REVIEW.md)
  with source lines and explicit missingness.
- Verify the authored two-run fixture catches a swapped coverage file, despite
  a reused barcode, using a sample identifier and pinned source fingerprints.

The recorded OPA comparison scored 3/3 in both conditions. The MCP arm used
five lookups and more API responses and tokens on this small fixture. The
[results](benchmark/v0.3/opa-pilot/RESULTS.md) explain the limits of these
observations. The [runbook](RUNBOOK.md#quick-start) reproduces the offline
example, scoring, and MCP checks.

## Scope

Native Genexus exports are files emitted directly by Genexus software. This
release uses hand-authored stand-ins and demonstrates the benchmark and
file-integrity workflow. Compatibility with native layouts and automated
matching of real run and library files still requires version-matched
examples. OCA+ and TSO500 are follow-on tracks. A larger held-out comparison
is future work.
