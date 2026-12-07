# OPA QC observation review

Input: fictional OPA control exports.

This report summarizes observed and missing measurements for review.
Confirm the run and library association in the upstream export before using these measurements.

| Run | Sample | DNA library | Sample name | Source fingerprints |
| --- | --- | --- | --- | --- |
| DEMO-RUN-01 | CONTROL-DEMO-01 | DEMO-DNA-01 | Matched Info.csv | Matched manifest |
| DEMO-RUN-02 | CONTROL-DEMO-02 | DEMO-DNA-02 | Matched Info.csv | Matched manifest |

## CONTROL-DEMO-01

**Reported as missing:** dna mapd. Review the source rows below.
**Not found in these inputs:** coverage amplicon coverage uniformity, coverage amplicons with 100 reads, coverage amplicons with 1 reads, coverage amplicons with 500 reads. Check the export and workflow applicability.

| Scope | Measurement | Reported value | Source |
| --- | --- | --- | --- |
| dna | mapd | Missing | Info.csv, line 3 |
| dna | mapped reads | 510000 reads | Info.csv, line 4 |
| dna | mean aq20 read length | 58 bp | Info.csv, line 5 |
| dna | mean read length | 54 bp | Info.csv, line 6 |
| rna | expression controls detected | 0 count | Info.csv, line 8 |
| rna | mapped fusion reads | 19000 reads | Info.csv, line 9 |
| rna | mean read length | 40 bp | Info.csv, line 10 |
| coverage | end to end reads | 49.999 percent | control-demo-01.stats.cov.txt, line 1 |
| coverage | assigned amplicon reads | 484000 reads | control-demo-01.stats.cov.txt, line 2 |
| coverage | mean base depth | 420.1 x | control-demo-01.stats.cov.txt, line 3 |
| coverage | target bases at 1x | 99.8 percent | control-demo-01.stats.cov.txt, line 4 |
| coverage | target bases at 100x | 96.2 percent | control-demo-01.stats.cov.txt, line 5 |
| coverage | target bases at 500x | 51.5 percent | control-demo-01.stats.cov.txt, line 6 |
| coverage | base coverage uniformity | 92.4 percent | control-demo-01.stats.cov.txt, line 7 |

## CONTROL-DEMO-02

**Reported as missing:** rna expression controls detected. Review the source rows below.
**Not found in these inputs:** coverage amplicon coverage uniformity, coverage amplicons with 100 reads, coverage amplicons with 1 reads, coverage amplicons with 500 reads, coverage base coverage uniformity, coverage mean base depth, coverage target bases at 100x, coverage target bases at 1x, coverage target bases at 500x, dna mean aq20 read length. Check the export and workflow applicability.

| Scope | Measurement | Reported value | Source |
| --- | --- | --- | --- |
| dna | mapd | 0 ratio | run-02/Info.csv, line 3 |
| dna | mapped reads | 380000 reads | run-02/Info.csv, line 4 |
| dna | mean read length | 47 bp | run-02/Info.csv, line 5 |
| rna | expression controls detected | Missing | run-02/Info.csv, line 7 |
| rna | mapped fusion reads | 23000 reads | run-02/Info.csv, line 8 |
| rna | mean read length | 39 bp | run-02/Info.csv, line 9 |
| coverage | end to end reads | 75 percent | run-02/control-demo-02.stats.cov.txt, line 1 |
| coverage | assigned amplicon reads | 350000 reads | run-02/control-demo-02.stats.cov.txt, line 2 |
