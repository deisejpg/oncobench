# Replication log

## 2026-11-24 · Foundation and fixture

- Foundation commit `636f6e2` established the research question, scope, and roadmap.
- Dataset commit `77f729d` added ten fictional records, the data dictionary, and the QC policy.
- The original prompt for those sessions was unavailable in the local session records reviewed.

## 2026-11-30 · Reference evaluator

- The evaluator work continued in a local checkout based on the original fixture commit.
- [Evaluator source](qc_evaluator.py) implements policy v1 with exact decimal comparisons and rejects malformed input before emitting a result. [Tests](test_qc_evaluator.py) record the manually derived expected outcomes for all ten samples.
- Python 3.9.6, standard library only. Run `python3 -m unittest -v` and `python3 qc_evaluator.py qc_samples.csv`. Five tests passed. The CLI produced three `PASS`, five `FAIL`, and two `INCOMPLETE` reference classifications.
- See the [gate reviews](GATE_REVIEWS.md) for evidence and [runbook](RUNBOOK.md) for replication steps.

## 2026-11-30 · Benchmark tasks and scoring

- Authored the task file and answer key from the [direct source review](benchmark/ANSWER_REVIEW.md). After that review, compared every answer field with the evaluator. All ten matched.
- [Scorer](score_responses.py) checks six response components per task. It compares decimal strings by exact numeric value and treats omitted tasks as zero against the full ten-task denominator. Malformed submissions stop the run with an error.
- [Mixed example](benchmark/example_responses.json) starts with the authored answer key, removes Q09's missing-field entry, replaces its blank mapping value with `85`, and omits Q10. It yields 8 exact matches with 9 submissions. The full answer key used as input yields 10 exact matches. Both are harness fixtures.
- Run `python3 -m unittest -v` and `python3 score_responses.py benchmark/example_responses.json`. The suite passed 11 tests on Python 3.9.6.
- Clean checkout review cloned commit `79f3562` into a fresh temporary directory with `git clone --no-hardlinks`. Git status was clean before and after verification. The 11 tests passed on Python 3.9.6, and parsed JSON checks confirmed the evaluator counts, all six mixed-example check totals, and the correct-submission total. [Runbook commands](RUNBOOK.md).

## 2026-11-30 · v0.1 tag and baseline preparation

- Rechecked all 11 tests and the mixed score at `934a7f4`, created the local annotated tag `v0.1`, and verified the tag points to that commit.
- Added [baseline prompt export](export_baseline_prompts.py). Its test stages only the model input files and exporter in a temporary directory and verifies all ten prompts. The full suite now has 12 tests.
- Added baseline execution and data retention steps to the [runbook](RUNBOOK.md). Model and runtime selection are pending.

## Baseline runtime selection

- Selected [GPT-6.1 Terra](https://developers.openai.com/api/docs/models/gpt-6.1-terra) with the [Responses API](https://developers.openai.com/api/reference/resources/responses/methods/create). The baseline will use one independent request per question and omit tools. Record the requested and returned model IDs and the generation settings.
- A read-only Codex CLI probe in an empty temporary directory failed to initialize its in-process app-server client with an `Operation not permitted` error. No API key was configured in the workspace environment. No baseline requests were sent and no model scores were recorded.

## ChatGPT pilot preparation

- Generated the ten standalone prompts in `pilot/prompts/` using `export_baseline_prompts.py`. Verified the files against fresh exporter output.
- The browser access host was unavailable when opening ChatGPT and listing browsers. No questions were submitted. The pilot currently has no model replies or scores.

## ChatGPT pilot · Q01

- Recorded the user-supplied [reply and model label](pilot/run-01/README.md). The selected effort remains unverified. Preserved the answer and trailing interface text with excess blank lines collapsed, then extracted the JSON without editing any answer fields.
- Ran the scorer on the one-response submission and verified six correct checks for Q01 and nine unsubmitted tasks. The report uses the full ten-task denominator.

## API setup and local runner

- The workspace Python has OpenAI SDK 2.48.0. The session had no configured key and a credential-free probe could not resolve the API hostname.
- Added `run_api_baseline.py` for a network-enabled Terminal. It reads the key from the environment or a hidden prompt, sends independent requests with no tools, saves raw API replies, and scores the validated submission. The mock verification exercised all ten tasks and a malformed response. No live API calls were made.

## Verified no-tool API baseline

- Run `baseline-run-01/` started on 2026-11-30 at 20:27:56 UTC from commit `b37482a` using OpenAI Python SDK 2.48.0. All ten replies returned `gpt-6.1-terra`. Settings used low reasoning effort, no tools, `store: false`, and a 2,048-token output cap.
- Compared the recorded prompts with fresh exporter output and checked that each submitted answer matched the JSON extracted from its raw API response. Recomputed the saved report with `python3 score_responses.py baseline-run-01/responses.json`.
- Result was 10/10 exact matches, 10/10 on each of the six checks, and zero format issues. Run artifacts are retained locally. Only the verification summary was committed.

## v0.1 release audit and v0.2 plan

- Verified the annotated v0.1 tag at `934a7f4` by cloning it into a new directory. All 11 release tests passed and the mixed example scored 8/10 with nine responses. The CSV, policy, questions, key, evaluator, and scorer matched the release versions. The current baseline independently rescored to the saved report.
- Fixed stale entries for the scoring gate and the manual pilot. Added the remaining acceptance criteria and recorded the baseline ceiling and difference in how source rows are supplied.

- Implemented a read-only local MCP adapter over the validated CSV. Three new tests compare all row values with the source, reject unknown IDs, and check that returning a row cannot modify the source snapshot. All 15 tests pass on Python 3.9.6.
- Added `verify_mcp.py` for the stdio contract. Reviewed the SDK's structured output implementation and corrected the verifier to expect the typed mapping directly. The protocol check itself is pending because the [pinned MCP SDK](https://pypi.org/project/mcp/1.26.0/) requires Python 3.10+ and is not installed in this workspace.

## MCP stdio verification and paired runner

- Reproduced the user's successful `python verify_mcp.py` run using the Conda environment's Python 3.13.5 and MCP 1.26.0. The Pydantic settings warning was present and the verifier exited successfully.
- Added an assisted runner that replaces the inline CSV with a single model-requested lookup over local stdio. The final API turn replays the reasoning and function-call items and receives the MCP result. Verified the call ID and null handling using a mock API and the real MCP process. No live assisted calls have been made.

## Verified paired API run

- The user completed the live MCP run from `2bf4ebe`. Local run folders `baseline-run-01/` and `mcp-run-01/` retain the original artifacts. The MCP runner used OpenAI SDK 2.48.0 and MCP SDK 1.26.0.
- `python3 verify_comparison.py baseline-run-01 mcp-run-01` verified ten intended sample lookups, raw replies, matched shared settings, and both saved scores. Both conditions had ten exact matches and zero format issues. See [results](RESULTS.md) for the comparison and limitations.
- A fresh clone of `ec5e864` passed all 17 tests and the stdio verifier on Conda Python 3.13.5. Running the offline comparison against the original artifact directories produced byte-identical reports. The working tree in the verification clone was clean. Created and checked local annotated tag `v0.2` at that commit. This verification reused the recorded API artifacts.

## 2026-12-01 · v0.3 scope and publication preparation

- Added the reference index and source review. Illumina's controls inventory confirms a TSO500 BaseSpace demo project; lookup of the project landing page did not expose a readable file list. OPA GX and OCA+ references document workflows and examples; no downloadable QC exports were verified.
- Drafted five multi-record cases using the v0.2 fictional fixture and compared all expected outputs with the fixture and evaluator. Updated the roadmap, gate reviews, and project landing page.
- Checked the Git remote and GitHub connection. The existing remote is local and the connected repository search found no OncoBench match. Raw API result directories are excluded from Git; the results summary stays tracked.

## 2026-12-01 · Native exports and publication timing

- User clarified that publication should follow completion, and suggested deriving QC tables from vendor CSV/TSV exports, coverage metrics, and endpoint evidence.
- Verified native export documentation for Genexus coverageAnalysis, Ion Reporter amplicon and QC packages, and DRAGEN TSO500 metrics. Indexed the links and recorded actual-file validation gaps.
- Added the Ion Reporter amplicon parser for documented counts, with an explicitly derived percentage and synthetic tests for malformed input and zero assigned reads.

## v0.3 TSO500 endpoint checks

- Used the Illumina TSO500 v2.0 Local App guide, document 1000000095997 v02, printed pages 23–24, to implement selected small-variant, CNV, and RNA fusion metric checks. The native report parser remains pending an example for that exact software version.
- Added a normalized synthetic small-variant fixture and tests for exact comparisons, endpoint-specific thresholds, missingness, and invalid data.

## v0.3 multi-record scoring and retrieval

- Mapped the five fictional draft questions to structured findings and evidence objects. Reviewed the key against the CSV and ran a regression test that tracks the rule calculations and raw values. The scorer gave 5/5 on the key and distinguished findings from evidence in a mixed submission.
- Added an opt-in `list_samples` MCP tool with an exact run filter. Verified full and filtered rows, blanks, and unknown IDs. Both `python verify_mcp.py` and `python verify_mcp.py --multi-record` passed on Conda Python 3.13.5. All 28 tests passed. No model run was made for this pilot.

## v0.3 paired multi-record runner

- Added one command for five inline and five tool-assisted tasks using the existing model configuration. The MCP condition requires at least one lookup and has a three-lookup cap per task. Saved per-turn API and MCP transcripts, exact prompts, settings, response validation issues, and per-arm scores.
- Verified both conditions with mocked API replies and a real local MCP server, including a full list and an unknown-sample tool result. Both scores were reconstructed from the saved JSON. The live pilot awaits a network-enabled Terminal and API credentials.

## First live multi-record pilot

- Audited `multirecord-run-01/` from commit `2628067`. Both reports reproduced as 4/5 exact. Inline M04 failed schema validation, and MCP M01 cited an extra blank metric. See [pilot results](benchmark/v0.3/PILOT_RESULTS.md).
- Tightened shared response instructions and clarified M01 and M04. The original prompt artifacts, scores, answer key, and scoring policy are preserved. A follow-up run is pending.

## Verified multi-record follow-up

- Verified `multirecord-run-02/` from commit `b097f76`. Both arms scored 5/5 on exact matches, findings, and evidence with no validation issues. Checked prompts, shared settings, raw final replies, recomputed scores, and all six tool results. The original 4/5 run remains separately documented in [pilot results](benchmark/v0.3/PILOT_RESULTS.md).

## OPA tracker review and observation extraction

- Reviewed the tracker shared in chat as a design input. Implemented selected Info.csv and coverage-summary extraction from the discussed labels and block structure. Added synthetic tests for exact field matching, DNA/RNA separation, missing values, units, invalid counts, duplicate observations, and source lines. The original tracker was not committed.
- Documented unresolved sample joining, variant subset, output schema, and rule provenance questions in the [OPA export review](benchmark/v0.3/OPA_EXPORT_REVIEW.md). The full suite passed all 33 tests. Representative native exports remain unverified.

## OPA tracker corrections

- Implemented single-file evidence summaries with scoped call filters, independent SNV column aliases, positive CNV evidence, and source lines. Checked zero selection separately from unavailable or malformed input. Kept the observation parser's existing missingness behavior.
- Used invented TSV rows for all verification. The full suite passed 37 tests. Cross-file sample and library joins and software-specific call semantics await native export validation.

## OPA public export search

- Checked vendor manuals, a published control-run demonstration, and indexed public data repositories for a paired OPA GX native export. Confirmed the vendor file descriptions, but did not verify a public downloadable pair.
- Added a labeled fictional pair and ran both OPA parser commands against it. Verified missing MAPD, zero RNA control count, and exact decimal coverage values. No native compatibility or assay QC result is claimed.

## Fictional OPA identity case

- Added a second authored sample/coverage pair and an explicit manifest with distinct run, sample, and DNA library IDs but a reused fictional barcode. The fixture test checks that missing MAPD and reported zero remain attached to their respective runs along with their own coverage. This exercises the fixture's explicit associations without inferring native joins.

## Fictional OPA scorer and paired runner

- Added three questions covering shared-barcode identity, missing versus zero MAPD, and DNA/RNA read evidence. Checked exact evidence paths, lines, and values against the fixture.
- Added an opt-in OPA MCP lookup. The stdio test caught a missing structured result from the SDK for a bare dictionary annotation. The typed return produced the expected record, and the rerun passed.
- The paired mock API run exercised two sequential lookups for each cross-run question and one for the DNA/RNA question. Both saved scores reproduced at 3/3. No live OPA API results were created.

## Verified fictional OPA live comparison

- Rescored the user's `opa-pilot-run-01/` from commit `924a95b`. Confirmed the generated prompts, shared model settings, all six raw final replies, and all five MCP retrieval responses. Both conditions scored 3/3 on exact match, findings, and evidence with no format issues.
- Recorded the [results and limitations](benchmark/v0.3/opa-pilot/RESULTS.md) and closed the fictional OPA pilot gate. Native export validation remains open.

## 2026-12-03 · Director review follow-through

- Added an OPA input loader that verifies Sample Name and hashes the same bytes it parses. Pinned the authored fixture and verified rejection of swapped, truncated, missing, and mislabeled sources.
- Added a local Markdown review and a checked-in example. Updated the README audience and goal, and put setup, offline review, and own-data instructions at the start of the runbook.
- Added an offline OPA run verifier and elapsed-time capture for new paired runs. Reproduced the original scores and validated all five recorded MCP results. The historical arms consumed 4,847 and 6,538 input tokens respectively, with three and eight API responses.
- Added a harder evaluation gate and clarified OPA-first scope. Native run/library validation and repeated held-out model results remain open.

## v0.3 publication preparation

- Prepared the synthetic research release, linked the reviewer example from the README, and added release notes. Marked pinned fixture files to preserve their bytes across checkout settings.
- The publication snapshot has a GitHub noreply author address. Earlier commit IDs identify the private development artifacts used for the recorded runs. Raw API runs remain local.
