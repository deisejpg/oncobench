# OncoBench runbook

## Quick start

Open a terminal in an existing OncoBench checkout (`cd /path/to/oncobench`).
If you received a repository URL, run `git clone <repository-url>` and enter the
cloned directory. On GitHub, you can also use **Code → Download ZIP** and
open a terminal inside the extracted folder. Use a Git checkout for live
benchmark commands, which record the commit ID.

**Generate a readable QC review offline** (Python 3.9+, no extra packages):

```sh
python3 opa_review_report.py > opa-example-review.md
python3 -m unittest -q
```

Open the Markdown in a text editor or Markdown preview. Compare it with the
[checked-in example](benchmark/v0.3/opa-pilot/EXAMPLE_REVIEW.md). Look for the
source file and line, reported missing values, and fields absent from the
supplied files.

**Set up MCP or the API benchmark** (Python 3.10+, network for installation).
Create a virtual environment from a compatible Python, then install the pinned
dependencies. The OpenAI SDK is needed only for API runs.

```sh
python3 --version
python3 -m venv .venv-mcp
.venv-mcp/bin/python -m pip install --only-binary=:all: -r requirements-mcp.txt
.venv-mcp/bin/python verify_mcp.py
.venv-mcp/bin/python verify_mcp.py --multi-record
# Optional: only if running a live benchmark.
.venv-mcp/bin/python -m pip install --only-binary=:all: -r requirements-api.txt
```

An existing Conda environment with Python 3.10+ also works. Activate it and
use `python` in place of `.venv-mcp/bin/python`. See
[the OPA comparison](#run-the-fictional-opa-comparison-v03-draft) for the API
command. Only the fictional fixtures are sent by the benchmark runner.

## Review your own OPA exports locally

Start with the **Sample Summary** `Info.csv` and its **matching DNA library**
coverage summary (`*.stats.cov.txt`). Check the run, sample, library, and
barcode against the upstream export before creating the manifest. Different
Genexus software and workflow versions may use layouts this prototype does
not recognize.

Keep the inputs outside the repository. Put `manifest.json` in the common
parent directory and declare one object per sample. For example:

```json
[
  {
    "run_id": "EXAMPLE-RUN",
    "sample_id": "EXAMPLE-SAMPLE",
    "library_id": "EXAMPLE-DNA-LIBRARY",
    "barcode": "EXAMPLE-BARCODE",
    "info": "sample/Info.csv",
    "coverage": "sample/example.stats.cov.txt"
  }
]
```

Use export identifiers and paths relative to the manifest. The sample ID
must agree with the `Sample Name` field when present. Files cannot be shared
across manifest rows. The prototype expects one manifest row per sample.

```sh
python3 opa_review_report.py /path/to/manifest.json > opa-review.md
```

With no fingerprints, the report flags the pairing for verification. For
repeat runs, record `info_sha256` and `coverage_sha256` in each manifest row
after checking the original associations. On macOS, use
`shasum -a 256 /path/to/export` for each file. Then pass
`--require-fingerprints`. The hashes detect changes or path swaps relative
to a trusted manifest. Run and library identities still come from the
manifest. Review those against the upstream export.

Read the generated file only after the command exits successfully. A source
conflict, fingerprint mismatch, malformed input, or missing manifest file
stops report generation with an error. Reported missing values and absent
fields are shown separately. This command is local and requires no API key.

## Verify the reference evaluator

1. Open a terminal in the OncoBench repository. Run `python3 --version` and use Python 3.9 or later. The evaluator uses the standard library.
2. Run `python3 -m unittest -v`. Proceed when all tests pass. The tests cover the reference classifications, exact thresholds, missing metrics, input errors, scoring, and answer-key drift.
3. Run `python3 qc_evaluator.py qc_samples.csv`. Expect a JSON array with ten records in CSV order. To save the output to a new file, run `python3 qc_evaluator.py qc_samples.csv > qc-results.json`.

## Read the results

Each result identifies the fictional sample and run, reports a status, and lists failing and missing fields. The evidence includes the value and applicable rule for each metric. Values and thresholds are JSON strings to retain decimal precision. A JSON `null` value indicates a blank metric cell.

Check these representative records against the [policy](QC_POLICY.md):

| Sample | Expected status | What to check |
| --- | --- | --- |
| ONC005 | PASS | All three metrics equal their inclusive limits. |
| ONC007 | INCOMPLETE | Mapped reads and duplicate reads are both missing. |
| ONC008 | FAIL | All three metrics violate their rules. |
| ONC009 | FAIL | Depth fails and mapped reads is still reported as missing. |

These are reference classifications for fictional records.

## Resolve an input error

If Python reports a missing file, check your current directory and CSV path. For a CSV validation error, use the reported file and line to locate the problem. Check the [data dictionary](DATA_DICTIONARY.md) for column names and bounds. Preserve blanks for missing metrics and use unique sample IDs. The command exits with status 2 and emits no JSON when input validation fails. If you redirected output, the shell may still create an empty file. Rerun the command and confirm a successful exit before using a saved result.

## Reproduce the scoring example from a clean checkout

From an existing OncoBench checkout, clone its committed files into a new directory:

```sh
git clone --no-hardlinks . ../oncobench-verify
cd ../oncobench-verify
git status --short
python3 --version
python3 -m unittest -v
python3 qc_evaluator.py qc_samples.csv
python3 score_responses.py benchmark/example_responses.json
```

Choose an unused destination if `../oncobench-verify` already exists. A clean checkout prints no paths for `git status --short`. Use Python 3.9 or later.

The example contains nine submitted responses and yields eight exact matches out of ten tasks. Q09 has the correct status and failing fields but omits missingness and supplies a value for a blank metric. Q10 is omitted. The per-check totals are 9 each for sample ID, run ID, status, and failing fields, and 8 each for missing fields and evidence.

## Score your own responses

1. For each question, supply the model with the sample ID, prompt, policy, CSV, and [response instructions](benchmark/README.md). Record the model and settings if you intend to compare runs.
2. Save the responses in a single JSON object keyed by task ID. Run `python3 score_responses.py path/to/responses.json`. To save a report, append `> score-report.json` and verify the command exits successfully before using the file.
3. Read `exact_matches` out of `total_tasks`. A task counts as exact when all six checks match. `correct_by_check` reports separate counts, also out of `total_tasks`. Omitted tasks contribute zero to each count. Field and evidence order are ignored, and decimal strings are compared by exact numeric value.

An incomplete evidence array is scored as incorrect evidence. Unknown task IDs, duplicate JSON keys, duplicate metric entries, malformed responses, and inconsistent benchmark files stop scoring with an error and no report. Correct the input or verify the benchmark files against the committed version before rerunning.

The task set covers ten fictional sample classifications under a single toy policy. Example scores verify the harness. Model performance estimates, clinical validity, and conclusions about tool assistance require separate evidence.

## Prepare and run a no-tool model baseline

1. Record the benchmark tag and commit, evaluation checkout commit, model ID and version, provider or runtime, date, system prompt if applicable, and generation settings. Record settings that the runtime does not expose.
2. Run `python3 export_baseline_prompts.py > baseline-prompts.json`. The output contains ten prompts keyed by task ID. Each includes the policy, CSV, response instructions, and one question.
3. Send each prompt in a fresh conversation or request with tools disabled. Keep the answer key, review table, earlier answers, and scoring output out of the model context. Save each original response and any runtime error. Use one response per task and record any deviation.
4. Save valid JSON response objects under their corresponding task IDs in `baseline-responses.json`. Preserve raw outputs that fail parsing and document the task IDs and errors. Omit those tasks from the submission so they remain visible as unsubmitted and count zero against all ten tasks. Preserve the original submission and any scorer validation errors.
5. Run `python3 score_responses.py baseline-responses.json > baseline-report.json`. Check the exit status before using the report. Keep the prompts, raw outputs, run settings, submitted JSON, and score report together.

The baseline measures a single model configuration on this ten-task set. Use the same configuration and task set for the tool-assisted comparison, and record any differences.

### Run all ten questions in one Terminal command

In a network-enabled Terminal, change to the OncoBench directory and run
`python3 run_api_baseline.py baseline-run-01`. Use a new output directory for
each run. The installed OpenAI Python SDK must be available to that Python
interpreter. The runner uses `OPENAI_API_KEY` if set and otherwise prompts for
the key without echoing it. The key goes in neither the command nor a source
file.

The runner uses GPT-6.1 Terra with low effort and no tools. It saves the prompt
set, request settings, raw API responses (including the returned model ID),
validation issues, and score report. An API error stops the run, preserves work
to that point, and leaves no final score report. An invalid model answer is
recorded in the format issue file and counts zero in the final report.

### Verify local MCP retrieval

The MCP verification requires Python 3.10 or newer and the SDK listed in
`requirements-mcp.txt`. In a network-enabled Terminal, use that Python to
create an isolated virtual environment, then run:

```sh
python3 -m venv .venv-mcp
.venv-mcp/bin/python -m pip install -r requirements-mcp.txt
.venv-mcp/bin/python verify_mcp.py
```

Run `python3 --version` first. If it points to an older Python, replace the
first `python3` command with the path to a newer interpreter. The verifier
starts `oncobench_mcp.py` as a local subprocess. It checks that the server
exposes one tool, retrieves all ten rows, and rejects an unknown sample ID.
It requires no API key. The benchmark API comparison is a separate step.

### Run the paired MCP-assisted condition

Use the Python 3.10+ environment that passed `verify_mcp.py`. From the project directory:

```sh
python -m pip install --only-binary=:all: -r requirements-api.txt
python -m unittest -q
python run_api_baseline.py --mcp mcp-run-01
```

The runner prompts for the key if needed. It uses the same GPT-6.1 Terra model,
low effort, and final scoring as the inline baseline. Each question starts
with the policy and response instructions. The first API turn requests a
single local lookup through MCP. A second API turn receives the result and
produces the final answer. The 2,048-token cap applies per API turn.

Keep the whole output directory. The initial API response, MCP result, final
API response, and exact prompts are saved with the final score and run settings.
If an API error stops the run, keep the partial artifacts and use a new output
directory for a retry. The MCP server uses local stdio and needs no public URL.

### Verify the completed comparison offline

With both completed run directories available, use:

```sh
python3 verify_comparison.py baseline-run-01 mcp-run-01
```

Pass absolute paths to verify from a fresh checkout. This checks the saved
prompts, model, settings, raw replies, MCP requests and results, and both
score reports. It requires no API key and performs no network calls. The
verifier expects a complete run with valid answers for all ten tasks and ten
successful lookups. If any answer or lookup failed, preserve the artifacts
and review the failure before drawing a comparison.

### Preview Ion Reporter amplicon observations (v0.3 draft)

From the repository root, run `python3 ion_amplicon_metrics.py /path/to/ampliconmetrics.csv` on a permitted export. The parser reads tab-separated `Region`, `Total`, and `TotalE2E`, retains row numbers, and derives `100 × TotalE2E / Total` per amplicon, rounded to six decimal places. The derived value is null when the assigned-read count is zero. Both integer counts are retained for exact calculations. The derived percentage is OncoBench's calculation and carries no assay acceptance threshold. This parser is verified on synthetic fixtures and still needs a representative versioned export.

### Preview selected TSO500 endpoint checks (v0.3 draft)

```sh
python3 tso500_endpoint_qc.py small_variant benchmark/v0.3/tso500-small-variant.synthetic.json
```

Expect `PASS` for median exon coverage, `FAIL` for percent exon coverage at
50×, and `MISSING` for median insert size. Each invocation takes normalized
metrics for one library and endpoint, with explicit workflow and library fields.
Use exact decimal strings and JSON null
for missing values. The implementation checks a subset of guidelines for
TSO500 v2.0 Local App. It does not emit a final assay or variant status. See
the [export references](references/README.md#export-files-and-field-definitions).

### Verify the fictional multi-record pilot (v0.3 draft)

```sh
python3 score_multirecord.py benchmark/v0.3/expected_answers.json
python verify_mcp.py --multi-record
```

The first command is a scorer self-check. Expect five exact matches. To score
model responses, pass a saved submission in the [documented response format](benchmark/v0.3/README.md).
The second command uses the MCP-enabled environment and verifies all-record
and run-filtered listing through local stdio. The standard `verify_mcp.py`
command checks the original single-tool interface.

### Run and review the paired multi-record pilot

From the repository root with the `oncobench-mcp` Conda environment active:

```sh
python run_multirecord_comparison.py multirecord-run-01
```

Use the same API credential setup as v0.2. The command runs five inline tasks
and five MCP tasks with the same model, reasoning effort, and output limit per
turn. The MCP arm requires an initial lookup and allows at most three lookups
per task. Each task starts from a fresh prompt. The run directory is ignored by
Git and must be new.

Start with `multirecord-run-01/comparison.json` for the two scores, then inspect
each arm's `format-issues.json` and `responses.json`. The MCP arm stores the
separate API and local tool replies for each turn. Verify scores offline with
`python3 score_multirecord.py multirecord-run-01/inline/responses.json` and repeat
for the `mcp` arm. Preserve partial artifacts if the runner stops. The pilot
uses the fictional fixture and scores each task's findings and evidence
separately.

### Preview OPA observations (v0.3 draft)

```sh
python3 opa_observations.py --info /path/to/Info.csv
python3 opa_observations.py --coverage /path/to/sample.stats.cov.txt
```

Each command emits JSON for one export with source lines. Review the
[OPA export notes](benchmark/v0.3/OPA_EXPORT_REVIEW.md) for supported layout
assumptions and validation gaps. The parser has been tested with synthetic
inputs. It extracts observations and leaves assay status and cross-file
identity joins to later review.

### Preview existing OPA call evidence (v0.3 draft)

```sh
python3 opa_variant_evidence.py snv /path/to/Snvindel.tsv
python3 opa_variant_evidence.py cnv /path/to/Cnv.tsv
python3 opa_variant_evidence.py fusion /path/to/Fusion.tsv
```

Each command reports the selected rows, source lines, and selection count for
one export. A zero selection indicates no rows met the implemented filter.
Use the [OPA review](benchmark/v0.3/OPA_EXPORT_REVIEW.md) for the supported
filters and limits. The parser has been tested against fictional examples.

### Run the fictional OPA comparison (v0.3 draft)

From the repository root in the `oncobench-mcp` environment:

```sh
python opa_pilot.py benchmark/v0.3/opa-pilot/expected_answers.json
python run_multirecord_comparison.py --opa-pilot opa-pilot-run-01
```

The first command is an offline self-check with three expected exact matches.
The second sends only the fictional pilot inputs and saves both conditions,
including raw replies and tool transcripts. Use the hidden API-key prompt if
needed. Review `opa-pilot-run-01/comparison.json` and rescore each arm with
`python opa_pilot.py opa-pilot-run-01/inline/responses.json` or the equivalent
`mcp/responses.json` path. Use a new output directory for each run.

For an offline audit of a completed OPA comparison, run
`python3 verify_opa_run.py opa-pilot-run-01`. It checks the saved prompts,
replies, tool records, and scores and reports API-response counts, tool
calls, token usage, and elapsed time when recorded. Historical runs have
no elapsed-time measurement.
