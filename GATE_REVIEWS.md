# v0.1 gate reviews

| Gate | State | Evidence required to pass |
| --- | --- | --- |
| Foundation and fixture | Passed | Initial commits document scope, policy, and ten fictional records. Session 3 verified every fixture against the documented policy. |
| Reference evaluator | Passed 2026-11-30 | All ten fixture classifications match the policy. Exact decimal comparisons cover both sides of inclusive thresholds. Failure precedence preserves missingness. Invalid inputs stop the run before JSON is emitted. The evaluator runbook reproduces the fixture output. |
| Task set | Passed 2026-11-30 | [Source review](benchmark/ANSWER_REVIEW.md) checked all ten questions and expected answers directly against the CSV and policy. A subsequent field-by-field comparison with the evaluator matched all ten answers. |
| Scoring harness | Passed | Tests verified 10/10 for a correct submission, 8/10 for the mixed example, and rejection of malformed inputs and answer-key drift. The mixed result was reproduced from a fresh clone of the v0.1 tag. |
| Release | Passed 2026-11-30 | A fresh clone of `934a7f4` passed all 11 tests on Python 3.9.6 and reproduced the documented evaluator and scoring results. Local annotated tag `v0.1` points to that commit. |

For each review, record the date, commands or artifacts checked, and any discrepancy and fix. Rerun affected checks before marking the gate passed.

## ChatGPT pilot gate

The first response passed the format and score check. [Q01](pilot/run-01/README.md) matched all six checks. Q02–Q10 are pending.

## v0.2 baseline gate

Passed 2026-11-30. All ten independent no-tool API requests completed with `gpt-6.1-terra` at low reasoning effort. The verified run achieved 10/10 exact matches and 10/10 on each of the six checks, with no format issues. The local `baseline-run-01/` directory contains the prompt set, raw responses, run settings, and score report. All submitted answers matched the corresponding raw replies, and rescoring reproduced the saved report.

## Remaining v0.2 gates

| Gate | State | Evidence required |
| --- | --- | --- |
| Read-only retrieval | Passed | All ten source rows, the single exposed tool, and unknown-ID behavior were verified over stdio on Conda Python 3.13.5. |
| Paired run | Passed | Both conditions scored 10/10. Offline verification matched recorded settings and raw replies, checked all ten MCP lookups against the CSV, and reproduced both scores. |
| Results and release | Passed | [Results](RESULTS.md) document the paired scores and limitations. A fresh clone of `ec5e864` passed all 17 tests, the MCP stdio check, and offline verification of both original run directories. Local annotated tag `v0.2` points to that commit. |

## v0.3 source gate

Documentation is indexed for all three assay tracks. The [source review](references/SOURCE_REVIEW.md) records the remaining artifact and reuse checks. No assay-specific dataset or rule set has passed admission yet.

### Multi-record pilot gate

Offline gate passed. Five authored answers were checked against raw CSV values and the reference evaluator. The scorer separates findings from evidence and rejects malformed submissions. Both MCP modes passed stdio checks, including full listing, exact run filtering, and unknown IDs. The paired runner passed a mock API run with real MCP, including score reproduction. The [first live paired run](benchmark/v0.3/PILOT_RESULTS.md) was verified and exposed two response-contract issues. The clarified follow-up passed with 5/5 in both conditions and no format issues. The fictional pilot gate is complete. Admission of assay-derived datasets remains pending.

### Fictional OPA pilot

Offline gate passed. Three source-linked answers match the authored fixtures.
Real MCP stdio returns the same observations and citations as the inline
input. The paired runner passed a mock API check and reproduced both reports.
The [live comparison](benchmark/v0.3/opa-pilot/RESULTS.md) also passed with 3/3 in both conditions. The fictional OPA gate is complete. Native-export validation remains pending.

### OPA review and file-integrity gate

The authored fixture requires matching sample names and pinned source
fingerprints. Regression cases cover swapped coverage, wrong Info.csv sample
identity, truncated input, a missing file, and unverified unfingerprinted
inputs. The report names missing and absent observations separately. Native
run and library identity remain unverified. The OPA result verifier
reproduces both recorded scores and audits all MCP lookups.

### Harder evaluation gate

Before using scores to select a model or access method, freeze questions and
keys on data separate from prompt development. Include misleading shared
barcodes, a missing library, wrong-version input, endpoint-specific
missingness, and evidence that should trigger human review. Record each
condition's independent runs and classify findings, evidence, retrieval,
and format errors. Report latency, token usage, and tool calls alongside
scores. The existing OPA results are a workflow pilot.

### v0.3 synthetic release

The public release scope includes the fictional benchmarks, the OPA review
example, and reproducible scoring and MCP checks. Native Genexus compatibility,
real-library identity, and model or retrieval recommendations for deployment
remain separate validation goals.
