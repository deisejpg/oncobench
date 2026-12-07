# Fictional OPA paired results

The live run used GPT-6.1 Terra at low reasoning effort and the three source-linked OPA questions at commit `924a95b`. The original artifacts are retained locally in the ignored directory `opa-pilot-run-01/`.

| Condition | Submitted | Exact matches | Findings | Evidence | Format issues |
| --- | ---: | ---: | ---: | ---: | ---: |
| Inline observations | 3/3 | 3/3 | 3/3 | 3/3 | 0 |
| MCP exact sample lookup | 3/3 | 3/3 | 3/3 | 3/3 | 0 |

Both conditions distinguished missing MAPD from a measured zero, kept coverage attached to the correct run despite barcode reuse, and cited the correct DNA and RNA read-count observations. O01 and O02 each retrieved both samples. O03 retrieved CONTROL-DEMO-02. All five tool results matched the inline records, including relative source paths, line numbers, and values.

The saved prompts matched the runner output. All six raw final replies matched the scored submissions, and both scores were independently recomputed from the saved submissions. See the [runbook](../../../RUNBOOK.md) for the scorer commands.

One run in each condition on three fictional tasks reached the scoring ceiling. These results verify the pilot workflow. Native Genexus export layouts, automated file matching, and other assay tracks require separate validation.

## Retrieval overhead

The offline verifier counted usage reported by the API across all turns.
Final MCP responses are counted once, as the last turn for each task.

| Condition | API responses | MCP calls | Input tokens | Output tokens |
| --- | ---: | ---: | ---: | ---: |
| Inline observations | 3 | 0 | 4,847 | 222 |
| MCP exact sample lookup | 8 | 5 | 6,538 | 347 |

This fixture was small enough to fit inline. In this run MCP used more
requests and tokens for the same score. Historical elapsed time and billed
cost were not captured. New runs record elapsed time separately.
