# Progress

## Current checkpoint

- Active release: v0.1.
- Sessions 1–2: repository foundation and synthetic QC dataset prepared.
- Next session: 3 — implement the reference QC evaluator.

### Session 3 checklist

- [ ] Load the CSV and handle blank cells explicitly.
- [ ] Implement the policy and return structured status, failing fields, and missing fields.
- [ ] Verify inclusive boundaries and failure precedence with tests.
- [ ] Commit the evaluator, tests, and updated checkpoint.

**Stop here:** do not start benchmark question authoring or MCP integration in session 3.

## Session log

| Session | Date | Outcome |
| --- | --- | --- |
| 1 | 2026-11-24 | Defined research question, v0.1 scope, release sequence and working-session rules. |
| 2 | 2026-11-24 | Created ten fictional QC records, a data dictionary, and toy rules covering pass, fail, missingness, and inclusive boundaries. |

## Resume prompt

> Open OncoBench, read PROGRESS.md and ROADMAP.md, and help me complete only the next working session. Explain decisions as we work, validate the deliverable, and update the checkpoint and commit when finished.
