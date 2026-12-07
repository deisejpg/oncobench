# Benchmark tasks

For each task, give the assistant the question and its sample ID from [questions.json](questions.json), the [QC policy](../QC_POLICY.md), the [CSV](../qc_samples.csv), and the response instructions below. Keep the [expected answers](expected_answers.json) and [answer review](ANSWER_REVIEW.md) for scoring and review.

## Response instructions

Apply policy v1 to the sample ID supplied for the task. Return a JSON object with these keys:

- `sample_id` and `run_id` identify the CSV record.
- `status` is `PASS`, `FAIL`, or `INCOMPLETE`.
- `failing_fields` and `missing_fields` are arrays of exact metric names. Use an empty array when there are none.
- `evidence` is an array with one object per metric. Each has `field`, `value`, `operator`, and `threshold`. Use the exact metric name for `field`, a decimal string for a reported `value`, JSON `null` for a blank cell, `>=` or `<=` for the rule operator, and a decimal string for the threshold.

For a saved submission, place each response under its task ID in a single JSON object.
