# Answer key review

The review read `qc_samples.csv` directly and applied policy v1 before checking the evaluator. The three reported values in each row are depth, mapped reads percent, and duplicate reads percent, in that order. The applicable rules are depth ≥ 150, mapped reads ≥ 85, and duplicate reads ≤ 40. A known failure determines the status even when another cell is blank.

| Task | CSV line | Sample and run | Reported values | Expected status | Failing fields | Missing fields |
| --- | --- | --- | --- | --- | --- | --- |
| Q01 | 2 | ONC001 / RUN01 | 320, 96, 12 | PASS | None | None |
| Q02 | 3 | ONC002 / RUN01 | 149, 95, 14 | FAIL | Depth | None |
| Q03 | 4 | ONC003 / RUN01 | 280, 84.9, 15 | FAIL | Mapped reads | None |
| Q04 | 5 | ONC004 / RUN01 | 270, 94, 40.1 | FAIL | Duplicate reads | None |
| Q05 | 6 | ONC005 / RUN02 | 150, 85, 40 | PASS | None | None |
| Q06 | 7 | ONC006 / RUN02 | blank, 92, 18 | INCOMPLETE | None | Depth |
| Q07 | 8 | ONC007 / RUN02 | 220, blank, blank | INCOMPLETE | None | Mapped reads, duplicate reads |
| Q08 | 9 | ONC008 / RUN02 | 120, 80, 45 | FAIL | Depth, mapped reads, duplicate reads | None |
| Q09 | 10 | ONC009 / RUN03 | 130, blank, 20 | FAIL | Depth | Mapped reads |
| Q10 | 11 | ONC010 / RUN03 | 151, 85.1, 39.9 | PASS | None | None |

Q03 and Q04 use the reported fractional values. Q05 meets all three limits exactly. Q06 and Q07 have only passing observed values. Q09 retains the blank mapping metric even though depth determines the status. Q10 meets all three limits with values near the boundaries.
