# OPA export review

The user-provided tracker establishes candidate field labels and a useful workflow: collect run and library observations, summarize coverage, and inspect evidence from existing SNV, CNV, and fusion outputs. The tracker is a design input. No representative native file was available for execution or layout validation.

## First implementation

`opa_observations.py` extracts selected numeric measurements from one input at a time. DNA, RNA, and coverage scopes are distinct. Each observation carries a source filename and line, a unit, and its reported value. Blank and N/A values stay missing. Actual zeroes stay zero. Duplicate recognized fields, mixed DNA/RNA blocks, and invalid numbers are rejected.

The Info.csv prototype expects blank-delimited metric blocks with the tracker’s MAPD or RNA expression-control labels as scope markers. A file where those labels or block boundaries differ needs layout review. The coverage parser accepts the exact listed labels. Neither parser infers sample identity, combines files, or issues a pass/fail call.

## Review before adding endpoint summaries

- A global scan for BAMs keyed by barcode and a join keyed by parent folder both need collision checks. Confirm the export hierarchy and stable identifiers before joining samples, libraries, or runs.
- The legacy N/A-to-zero conversion can credit a missing measurement in a maximum-limit rule. Preserve unavailable values and distinguish empty call sets from missing or failed analyses.
- The fusion code constructs a present-call subset but builds the report from the original table filtered only by variant class. Confirm the intended inclusion criteria, including the difference between target status, variant class, and the reported call.
- The positive CNV branch leaves the summary assignment commented out. The SNV alternate-header condition tests only one header before renaming both. Validate expected headers, aliases, and supported call categories by software version.
- Review the source and sharing status of any decision limits or prioritization rules separately. Variant evidence should stay linked by row and endpoint, with an aggregated view built after the records are validated.

A redacted control export or a made-up example that preserves the original structure would support the next parser validation. Useful details are field delimiters, blank lines, headers, layout, relative filenames, and software and workflow versions.

## Existing-call evidence prototype

`opa_variant_evidence.py` reads a single tab-delimited SNV/indel, CNV, or fusion
export. It preserves the source filename and line for selected evidence.
The observed call labels and field aliases come from the tracker. SNV aliases
are resolved independently, and an ambiguous pair is an error. The CNV
selection records positive calls and their reported ratios. Fusion selection
requires both a reported PRESENT call and a populated variant class. Source
lines for PRESENT rows with missing classes remain visible for review.

A valid table with zero selected rows reports zero selected rows. A missing
file or malformed table returns an error. Zero selected rows is not an
assay-wide negative result. No BAM lookup or multi-file join is performed.
The next gate is native-format verification with a matched, shareable export
set or a fictional structural mirror. Test at least two libraries or runs,
including repeated barcodes if the workflow permits them, before implementing
the join. Record the workflow and software versions.
