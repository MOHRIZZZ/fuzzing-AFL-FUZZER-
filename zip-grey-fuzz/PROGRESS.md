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

## The fair comparison (grey-box vs black-box)
Goal: same harness, same seeds, same time; the ONLY difference is coverage feedback.
- Grey-box: afl-fuzz normal (coverage ON).
- Black-box: afl-fuzz -n (coverage OFF, blind random mutation).
- Both use zipdiff5f-strict (fork mode + 300ms per-run watchdog so a looping
  parser can never stall the fuzzer) and the same seeds_fair corpus.
- run_compare.sh runs 3 repeats of each side; compare.py reports, per run,
  raw crashes, DISTINCT disagreement signatures (dedup), and distinct known classes.
- Why distinct, not raw: black-box can't dedup (no coverage), so it saves many
  copies of the same shallow bug. Raw count flatters it; diversity is the honest metric.

## Pilot result (1 run each, not yet the 3-rep average)
| metric | black-box | grey-box |
|---|---|---|
| raw crashes | 438 | 103 |
| distinct disagreements | 31 | 67 |
| ambiguity classes reached | 4 (A2,A3,C2,C3) | 7 (all, incl. A4,B1,C1/C3) |
Reading: black-box makes MORE raw crashes but they collapse to a few easy types;
grey-box finds ~2x more DISTINCT disagreements and reaches EVERY class, including
the rarer ones black-box missed. Contribution = "coverage buys diversity, not volume."
A 3-repeat equal-time (8 min) run is in progress to confirm this holds.

## Known issue handled
One of the 5 C parsers infinite-loops on some malformed ZIPs (a real DoS in its
own right). The watchdog (300ms/run) stops it from stalling the fuzzer. Worth
isolating later: which parser, which input -> possible separate bug report.

## 3-repeat equal-time result (CORRECTS the pilot above)
The pilot's clean "grey finds 2x more distinct" did NOT fully hold at 8 min x3.
Honest averages (3 reps each):
| metric | black-box | grey-box | fair? |
|---|---|---|---|
| executions in 8 min | ~0.41M | ~1.6M | (grey ran more) |
| raw crashes saved | 2415 | 115 | NO - save policy differs |
| distinct signatures | 153 | 86 | NO - save policy differs |
| distinct ambiguity CLASSES | 4.7 | 6.7 | YES - semantic |
- Black saves every crash (no coverage dedup) -> huge raw/sig counts; grey's
  coverage mode only saves new-coverage crashes -> small counts. So count metrics
  are confounded by tool policy, not capability.
- The unbiased metric (how many ambiguity CLASSES get exercised) favors grey
  consistently: 6.7 vs 4.7, and grey hit B1 (duplicate-name) in all 3 runs while
  black hit it in none.
- Defensible paper claim (narrow, honest): for shallow ZIP-parser disagreements
  black-box is already strong (matches the paper); coverage's benefit is broader
  CLASS diversity, not volume.
- To firm it up: equalize by EXECUTIONS not time; dedup both sides with one common
  signature; >=5 repeats; longer budgets. See results/compare-3rep-8min.txt.

## Real-bug hunt, attempt 1 (honest)
- Corrected an earlier over-claim: the overnight "freeze" was NOT a confirmed
  library bug. Tested 800 saved inputs against all 5 parsers individually:
  zero crashes, zero freezes. No reproducible bug there.
- Fuzzed zziplib ALONE with AddressSanitizer, 25 min: 0 crashes, 0 hangs.
  Coverage was modest (simple mmapped-API harness), so not exhaustive, but
  nothing surfaced.
- Reality: the big libs (libzip, libarchive) are fuzzed nonstop by OSS-Fuzz, so
  a fresh CVE there is unlikely. A real bug hunt = longer runs, better-coverage
  harnesses per library, ASan, many hours. Possible but a gamble.
- Solid deliverable remains the honest grey-vs-black comparison (class diversity).

## Bug hunt (ASan) -- honest negative
Ran AddressSanitizer fuzzing on single parsers to look for a real
memory-safety crash (not just a disagreement):
- zziplib: ~90 min, ~10.9M execs -> 0 crashes, 0 hangs.
- minizip: ~90 min, ~10.4M execs -> 0 crashes, 0 hangs.
No memory bug found at this budget. These libs are already in OSS-Fuzz,
so the easy bugs are gone. Details: results/bughunt_asan.txt.
The project's real result remains the DIFFERENTIAL one (parsers disagree
on identical input), which reproduces today.
