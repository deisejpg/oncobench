# OncoBench v0.2 results

On November 30, 2026, GPT-6.1 Terra at low reasoning effort matched the answer key on all ten tasks in both conditions.

| Condition | Submitted | Exact matches | Evidence checks | Format issues |
| --- | ---: | ---: | ---: | ---: |
| Full CSV inline, no tools | 10 | 10/10 | 10/10 | 0 |
| One sample retrieved via MCP per task | 10 | 10/10 | 10/10 | 0 |

Both conditions also scored 10/10 on sample ID, run ID, status, failing fields, and missing fields. Every MCP request selected the intended sample, and every returned record matched the source CSV, including blank metrics.

The run used the same questions, fictional policy, answer format, model, reasoning effort, output cap per API turn, and scorer. The inline run supplied the whole CSV in one API turn. The retrieval run supplied the relevant record through MCP across two API turns. Each scored answer was verified against its raw API reply, and both reports were independently recomputed.

The inline condition reached the ceiling on this ten-task set. The observed accuracy difference was zero. One run per condition on this small fictional dataset cannot establish equivalence or show whether retrieval improves performance on harder tasks.

The inline run used commit `b37482a`. The MCP run used commit `2bf4ebe` and MCP SDK 1.26.0. Both used OpenAI SDK 2.48.0. See the [runbook](RUNBOOK.md) for reproduction and verification commands.
