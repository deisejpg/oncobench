# Fictional benchmark QC policy (v1)

This policy is a deliberately artificial rubric for testing whether software can apply written rules to fictional human oncology reports. It is not an assay validation, clinical release criterion, or recommendation for laboratory practice.

| Metric | Toy acceptance rule |
| --- | --- |
| `mean_target_depth_x` | At least 150 |
| `mapped_reads_pct` | At least 85 |
| `duplicate_reads_pct` | At most 40 |

All thresholds are inclusive. Apply the rules to the reported numbers without rounding.

## Sample-level classification

- `FAIL`: at least one observed metric violates its rule, even if another metric is missing.
- `INCOMPLETE`: no observed metric violates its rule, but at least one required metric is missing.
- `PASS`: all three required metrics are present and satisfy their rules.

Report each violating metric and each missing metric separately. Evidence should identify the sample, metric, reported value (or missing status), and applicable rule. A failure does not erase missing information.

Invalid data (such as a negative depth or a percentage above 100) is outside this dataset's benchmark scope and must not be silently interpreted as an ordinary QC result.
