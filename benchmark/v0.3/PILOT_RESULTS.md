# First live multi-record pilot

The run used GPT-6.1 Terra at low effort, the fictional fixture, and the questions and prompts at commit `2628067`. The original artifacts are in the local ignored folder `multirecord-run-01/`. All ten final API replies completed.

| Condition | Valid submissions | Exact matches | Findings | Evidence |
| --- | ---: | ---: | ---: | ---: |
| Inline CSV | 4/5 | 4/5 | 4/5 | 4/5 |
| MCP retrieval | 5/5 | 4/5 | 5/5 | 4/5 |

- **Inline M04:** The model identified both labels correctly in a nested object, alongside several unrequested summaries. The scorer rejected the response because findings must map IDs directly to counts or labels. The two labels were not extracted and rescored.
- **MCP M01:** The run counts matched the key. The response included an extra blank mapped-read value for ONC009 alongside the low-depth evidence. The question asks for observed values that caused failure. The strict evidence comparison marked the response wrong for evidence.
- Recomputed both scores from the saved submissions and confirmed each against the original report. Checked raw final replies, format issues, and MCP tool results against the CSV.

The overall exact scores tied. This five-task pilot does not establish an advantage for either condition. The follow-up prompts clarify the output shape and requested evidence. A rerun should use a new artifact directory and be reported separately since the prompt changed.

## Follow-up with clarified instructions

The follow-up used commit `b097f76` and kept the original model, reasoning effort, data, answer key, and scorer. The raw artifacts are in the local ignored folder `multirecord-run-02/`.

| Condition | Valid submissions | Exact matches | Findings | Evidence |
| --- | ---: | ---: | ---: | ---: |
| Inline CSV | 5/5 | 5/5 | 5/5 | 5/5 |
| MCP retrieval | 5/5 | 5/5 | 5/5 | 5/5 |

All ten final replies completed without format issues. Inline M04 used the requested flat findings object. MCP M01 cited only the values that violated thresholds. Both reports were independently recomputed from the saved submissions, which matched the raw replies. All six MCP results matched the CSV or the expected unknown-ID error. Four tasks requested the full list. M04 looked up both sample IDs and correctly distinguished a blank metric from an absent sample.

Both conditions reached the scoring ceiling on the follow-up. Because the wording changed and each condition ran once per prompt version, the score change is descriptive and cannot isolate the effect of the edits from run-to-run variation. These results apply to the fictional pilot.
