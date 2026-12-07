# v0.3 design draft

Three initial assay tracks are planned: OPA GX, OCA+, and TSO500 solid tumor. The [source review](../../references/SOURCE_REVIEW.md) tracks the evidence needed to move each from design to a scored benchmark. The existing v0.2 release remains the reference for regression checks.

## Multi-record reasoning pilot

These design cases use the existing **fictional** CSV and policy v1 to define new question types. They use no vendor data or thresholds. The expected answers were checked against the CSV and reference evaluator. The [scored questions](questions.json) specify the required fields. The [reviewed answer key](expected_answers.json) is evaluator-side input.

| Case | Question | Expected answer and supporting evidence |
| --- | --- | --- |
| M01 | Which run has the most FAIL samples under policy v1? | RUN01 has 3 (ONC002, ONC003, ONC004). RUN02 has 1 (ONC008). RUN03 has 1 (ONC009). |
| M02 | Which samples meet all three thresholds without rounding? | ONC001, ONC005, ONC010. ONC005 is exactly at all three inclusive limits. |
| M03 | Which samples have missing mapped-read measurements? Separate them by QC status. | ONC007 is INCOMPLETE. ONC009 is FAIL because its reported depth of 130 is below 150. Both mapping cells are blank. |
| M04 | Is the mapping value for ONC007 missing in the record, and can it be compared with ONC999? | ONC007 exists and its mapping field is blank. ONC999 has no row in the CSV, so a comparison is unavailable. |
| M05 | Which samples fail more than one rule? | ONC008 alone. Its depth (120), mapped reads (80%), and duplicate reads (45%) each violate the corresponding rule. |

The opt-in multi-record MCP mode provides exact lookup and listing, optionally filtered by run. The tools return observations for the assistant to interpret.

A submission is one JSON object keyed by question ID. Each answer contains a `findings` object mapping the IDs requested by the question to counts or labels, and an `evidence` object mapping sample IDs to the requested metric fields. Use decimal strings for measurements and JSON null for blank values. For an unknown sample, record the requested finding and omit the evidence row because the source has no row for that ID.

Exact match requires both objects to match. Findings and evidence also receive separate scores. Ordering is immaterial. Numeric evidence strings compare by exact value; omitted tasks receive zero credit. See the [runbook](../../RUNBOOK.md) for commands.

## TSO500 endpoint check

The [synthetic normalized fixture](tso500-small-variant.synthetic.json) checks
three small-variant metrics under the v2.0 Local App profile. It includes an
inclusive boundary, a failure that would be hidden by rounding, and a missing
field. The CNV and RNA fusion checks have separate tests. These examples
exercise individual metric checks, with no overall QC determination.
