# ChatGPT pilot run 01

- Prompt set commit: `b33d74c`. The user ran [Q01](../prompts/Q01.txt) in ChatGPT and supplied the reply.
- Visible model label: GPT-6.2 Sol. The pasted interface text lists effort options, so the selected effort was not independently verified.
- [Captured reply](Q01.raw.txt) includes the pasted interface text. Excess blank lines between the JSON and interface text were collapsed. [Scorer input](responses.json) contains the JSON object under Q01, with the interface text excluded and no answer fields edited.
- [Score report](score-report.json): Q01 matched all six checks. The other nine tasks are unsubmitted. The report uses ten tasks as its denominator.
- Reproduce with `python3 score_responses.py pilot/run-01/responses.json` from the repository root.
