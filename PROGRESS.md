# Progress

## Current checkpoint

- The OPA review now validates Sample Name and optional source fingerprints. Swapped and truncated fixture files fail validation. The [human-readable report](benchmark/v0.3/opa-pilot/EXAMPLE_REVIEW.md) displays missing and absent measurements with source lines. The current paired results can be audited offline with `verify_opa_run.py`.

- The [fictional OPA pilot](benchmark/v0.3/opa-pilot/README.md) has three scored tasks and verified inline/MCP inputs. The [verified live comparison](benchmark/v0.3/opa-pilot/RESULTS.md) scored 3/3 in both conditions.

- OPA has a prototype observation extractor for selected Info.csv and coverage fields, tested on synthetic layouts. Selected SNV/indel, CNV, and fusion evidence now have a tested single-file extraction path. Native export validation and sample identity across files are pending. See the [OPA tracker review](benchmark/v0.3/OPA_EXPORT_REVIEW.md).

- v0.3 is scoped for publication as a synthetic research release. Native export validation remains open.
- The v0.3 source review now includes native assay exports. The Ion Reporter amplicon parser is implemented and tested on fictional rows. Selected TSO500 Local App v2.0 endpoint checks are implemented and tested using normalized synthetic inputs. Representative exports and native OPA GX and TSO500 input mappings are still pending.

- v0.3 is in source review and task implementation. The five fictional multi-record questions, verified key, scorer, and opt-in MCP listing passed offline review. The paired runner passed a mock API run with real MCP. The first live pilot scored 4/5 in both arms. The [results](benchmark/v0.3/PILOT_RESULTS.md) explain the misses. The clarified follow-up scored 5/5 in both conditions, with all replies and tool results verified. OPA GX is the first release track. OCA+ and TSO500 are follow-ons. The TSO500 controls project is a candidate; a usable metrics artifact, workflow version, and reuse terms remain to be verified.

- Local releases `v0.1` and `v0.2` are tagged at `934a7f4` and `ec5e864`. All planned v0.2 gates passed.
- Sessions 1–5 completed the foundation, fictional dataset, reference evaluator, reviewed benchmark tasks, and scoring harness.
- The no-tool API baseline is verified at 10/10 for `gpt-6.1-terra` with low reasoning effort. The paired MCP run also scored 10/10.
- The ChatGPT pilot verified the response format on Q01. Its ten prompts are ready in [pilot/](pilot/README.md). [Q01 passed all six checks](pilot/run-01/README.md). The completed API baseline provides all ten responses for the comparison.
- The local MCP lookup and server adapter are implemented. All ten CSV rows pass the lookup check. The stdio verification passed on Conda Python 3.13.5. The assisted runner has been tested with a mocked API and real local MCP. The live run was verified against the saved tool calls, CSV, and scorer. See [results](RESULTS.md).
- [Gate reviews](GATE_REVIEWS.md) records completed reviews and release criteria.

## Session log

| Session | Date | Outcome |
| --- | --- | --- |
| 1 | 2026-11-24 | Defined research question, v0.1 scope, release sequence and working-session rules. |
| 2 | 2026-11-24 | Created ten fictional QC records, a data dictionary, and toy rules covering pass, fail, missingness, and inclusive boundaries. |
| 3 | 2026-11-30 | Implemented the Python evaluator, validated all ten cases and invalid inputs, and verified the evaluator runbook on Python 3.9.6. |
| 4 | 2026-11-30 | Authored ten questions, checked all expected answers against the CSV and policy, and confirmed agreement with the evaluator. |
| 5 | 2026-11-30 | Implemented saved-response scoring and verified correct, mixed, and malformed submissions. |
| 6 | 2026-11-30 | Reproduced the evaluator and scoring examples from clean commit `79f3562` and verified all 11 tests. Verified the final commit and tagged it locally as `v0.1`. |
| 7 | 2026-11-30 | Added and tested the no-tool baseline prompt exporter and documented the run procedure. |

## Resume prompt

> Open OncoBench, read PROGRESS.md and ROADMAP.md, and help me complete only the next working session. Explain decisions as we work, validate the deliverable, and update the checkpoint and commit when finished.
