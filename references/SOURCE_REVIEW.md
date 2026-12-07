# v0.3 assay source review

| Assay | Workflow documentation located | Assay output located | Next check |
| --- | --- | --- | --- |
| OPA GX | Genexus sample QC and optional downstream Ion Reporter analysis | Vendor guide screenshots and export instructions. No downloadable QC export verified. | Identify a shareable workflow-versioned output or build explicitly synthetic examples from documented fields. |
| OCA+ | Torrent Suite run setup and Ion Reporter DNA/fusions workflows with endpoint-specific QC | Vendor guide examples. No downloadable QC export verified. | Identify a shareable output and its Ion Reporter workflow version. |
| TSO500 solid tumor | Illumina assay and versioned analysis documentation | Illumina links a DNA/RNA reference-control project on BaseSpace. The project file listing and a specific metrics file were not verified. | Confirm control identity, file type, analysis version, and reuse terms before importing data. |

The public guides support a source-backed design for all three assays. TSO500 is the first candidate for verifying a real reference-control artifact. OPA GX and OCA+ can proceed in parallel with rule documentation and clearly labeled synthetic rows. The benchmark will identify synthetic, manufacturer-example, and sequencing-derived inputs explicitly.

## Admission criteria for assay-specific cases

- Identify assay, instrument/workflow, analysis software and version, specimen/control type, and intended QC endpoint.
- Record each field's definition and units, its source location, and how to interpret blanks, unavailable output, and not-applicable fields.
- Tie each scored rule to its documented version and endpoint. Mark benchmark-authored rules as such.
- Verify permissions and provenance before importing a source artifact into the repository. Record its filename and checksum if imported.
- Review the expected answer directly against the observed values and cited rule before admitting the task into a scored run.

## Build QC tables from native exports

The source can be a versioned run or sample export, coverage table, or endpoint-specific report. A separate aggregate QC file is optional. Use the [export references](README.md#export-files-and-field-definitions) to map the actual artifact:

| Source | First fields to verify | Open check |
| --- | --- | --- |
| OPA GX Genexus coverageAnalysis | Mapped reads, on-target fraction, mean base depth, base coverage uniformity | Downloaded filenames, headers, units, and plugin version |
| Ion Reporter amplicon export | Region, Total, TotalE2E | Actual export from the specified assay and workflow, including whether missing or duplicate regions occur |
| Ion Reporter QC package | Amplicon, gene, and analysis coverage; variant statistics | Which files and fields are present for the specific DNA or fusion workflow |
| TSO500 MetricsOutput.tsv | Run and sample statuses, expanded DNA/RNA QC, endpoint QC | Actual section layout, analysis version, and meaning of unavailable metrics |

Keep sample/run measurements separate from SNV, CNV, or fusion evidence. Link evidence to the source artifact and endpoint. Track total read count and read length as candidate fields until verified in the actual versioned export. A read count alone does not establish a QC decision.

The first TSO500 rule implementation targets documented checks in **v2.0 Local App**, guide 1000000095997 v02, printed pages 23–24. The synthetic fixture is a normalized mapping of metric names to values. The native `MetricsOutput.tsv` schema still needs validation on a matching file. A DRAGEN export requires a separate version review before it can use these rules.

## OPA native-file search

Searches for Genexus/OPA demo data, the exact export names, and public
repositories yielded manuals and performance demonstrations. The
[OPA demonstration abstract](https://aacrjournals.org/cancerres/article/80/16_Supplement/213/641798/Abstract-213-Demonstration-of-the-genexus)
mentions control and research samples, but a linked native export pair was
not verified. The [OPA GX guide](README.md#export-files-and-field-definitions)
lists both run-level and sample-level files named `Info.csv`. Filename alone
therefore cannot determine its role. Its Sample Summary and the relevant
library's coverage file are the useful targets. The
[fictional pair](../benchmark/v0.3/fixtures/opa-synthetic/README.md) supports
offline parser testing while actual layout, provenance, and reuse remain open.
