# Project state and next steps

## The research question
Does a grey-box (coverage-guided) differential fuzzer find ZIP parsing
disagreements faster, or find more of them, than the paper's black-box ZipDiff,
in the same time budget? (A "no" is still a publishable result.)

## What is built and working
- 5 instrumented C parsers: libzip, minizip, libarchive, minizip-ng, zziplib.
- `main5.c` harness; `zipdiff5` (any disagreement) and `zipdiff5-strict`
  (all accepting parsers must be non-empty).
- `classify.py`: labels each disagreement as a known paper type or UNKNOWN.
- Tested on a small cloud machine; RAM use is tiny. No 128 GB needed.

## Findings so far (honest)
- 2 similar parsers (libzip+minizip): only the trivial "empty archive" gap.
- 3 parsers (added libarchive): ~52 disagreements in 8 min, but all known types
  (verified one by hand: filename stored twice, LFH vs CDH -> paper type A3).
- 5 parsers: run in progress at last save.
- No new ambiguity type found yet. This is normal; easy gaps come first.

## Next steps
1. Long runs (hours, repeated 5x) and read only the UNKNOWN candidates.
2. Tighten the harness / classifier so known types are filtered automatically.
3. Measure grey-box vs black-box fairly (same time, several runs, statistics).
4. Only if a real gap appears: find a real app it fools, report privately, ask CVE.

## Practical
- Target venue: a workshop (USENIX WOOT / FUZZING) or a Q1 journal
  (Computers & Security, Empirical Software Engineering). Not main USENIX/S&P for a first paper.
- Get a mentor / co-author ("Sir"). It makes acceptance far more likely.
- Related work to cite before submitting: the 2025 ZipDiff paper, and the 2026
  USENIX follow-up on archive symlinks (different branch, but cite it).

## Run 1 result (5 parsers, 8 min, grey-box strict)
- 21 million executions, 201 disagreements saved.
- Classifier verdict: ALL 201 map to the paper's known ambiguity types
  (A2 size, A3 filename, A4 directory, B1 duplicate, C1/C3 count/positioning, C2 multi-EOCDR).
- UNKNOWN (new) types found: 0.
- Full breakdown: results/run-5parser-8min.txt
- Reading: short grey-box runs on these 5 C parsers rediscover the known classes
  fast but surface no new class. This is a real (if modest) result on its own.
  To strengthen it: long runs (hours x5), and a fair head-to-head vs black-box ZipDiff.

## Run 2 result (same 5 parsers, resumed to ~33 min total)
- 48 million executions total, 223 disagreements.
- Classifier verdict: still ALL known types, UNKNOWN (new) = 0.
- So a longer run did not surface a new class either. Evidence is pointing to:
  "grey-box on these 5 C parsers rediscovers the known ambiguity classes and
  finds no new class." That is a legitimate (if negative) result.
- To turn this into a paper it now needs the FAIR COMPARISON, not more of the same:
  run grey-box vs a black-box baseline for equal time, 5 repeats each, and compare
  how fast / how many distinct known classes each reaches. That measured difference
  is the actual contribution.
