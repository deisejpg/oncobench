# Data dictionary

`qc_samples.csv` is a hand-authored, synthetic dataset for fictional human oncology DNA sequencing reports. Each row represents one sample-level QC record; the file contains no sequence data, patient identifiers, or real assay results.

| Field | Type | Unit | Meaning | Nullable |
| --- | --- | --- | --- | --- |
| `sample_id` | String | None | Unique fictional sample identifier | No |
| `run_id` | String | None | Fictional sequencing run identifier; may repeat across samples | No |
| `mean_target_depth_x` | Nonnegative number | Fold coverage (×) | Reported average depth across the target region | Yes |
| `mapped_reads_pct` | Number, 0–100 | Percent | Reported percentage of reads mapped | Yes |
| `duplicate_reads_pct` | Number, 0–100 | Percent | Reported percentage of reads flagged as duplicates | Yes |

Blank metric cells represent missing reported values. They do not represent zero, a pass, or a failure. A zero, if present, is an observed value. Sample IDs are strings and must be unique. The file has one header row and ten data rows.

The three metrics were selected because they support lower-bound, upper-bound and missing-value reasoning. Their values are invented for testing policy adherence; they do not describe a validated assay or establish clinical QC criteria.
