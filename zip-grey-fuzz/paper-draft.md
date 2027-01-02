# Coverage-Guided Differential Fuzzing of ZIP Parsers: Does Coverage Buy More Disagreements, or More Kinds?

*(working draft — a first, honest version. Numbers are from our own runs and are reproducible from the repo.)*

## Abstract
ZIP files are parsed by many independent libraries, and those libraries do not
always agree on what a file contains. Such *semantic gaps* between parsers have
real security impact: one program (say a scanner) can see safe content while
another (the extractor) sees something else. Prior work (ZipDiff, USENIX
Security 2025) found these gaps with a **black-box** differential fuzzer. That
paper noted a coverage-guided (**grey-box**) fuzzer might do better, but did not
test it. We build a grey-box differential fuzzer over five C ZIP libraries and
run a controlled comparison against a black-box baseline using the same harness,
seeds, and time. We find that grey-box fuzzing does **not** produce more
disagreements than black-box fuzzing for this shallow-bug domain — in fact
black-box saves far more — but grey-box reaches a **wider variety of the known
ambiguity classes**, consistently including rarer ones that black-box misses.
The honest takeaway: for ZIP parser disagreements, coverage guidance buys
*diversity of bug types*, not raw volume.

## 1. Introduction
- Archive formats are parsed by many tools; disagreements enable scanner/AV
  bypass, path confusion, and inconsistent extraction.
- ZipDiff (2025) catalogued 14 ambiguity types using black-box differential
  fuzzing and suggested grey-box as future work.
- Question: **does coverage guidance actually help for differential fuzzing of
  ZIP parsers, and on what metric?**
- Contributions:
  1. A grey-box differential harness over five instrumented C ZIP libraries.
  2. A controlled grey-box vs black-box comparison (same harness/seeds/time).
  3. An automatic classifier mapping each disagreement to a known ambiguity
     class, used as the fair, save-policy-independent metric.
  4. An honest negative-leaning result + a reproducible artifact.

## 2. Background
- ZIP structure: local file headers, central directory, EOCD, ZIP64.
- Ambiguity classes (from ZipDiff): A2 size, A3 filename, A4 directory,
  B1 duplicate name, C1/C3 count/positioning, C2 multiple EOCD, etc.
- Black-box vs grey-box (coverage-guided) fuzzing; AFL++.

## 3. Method
- Five C libraries, each built with AFL++ instrumentation: libzip, minizip
  (zlib contrib), libarchive, minizip-ng, zziplib.
- Differential harness: feed one input to all five; record each library's view
  (file names, sizes, content hash); flag a disagreement when >=2 libraries
  accept but disagree. A strict mode requires every accepting library to be
  non-empty (ignores the trivial empty-archive gap).
- Reliability: a 300 ms per-run watchdog so one slow/looping parser cannot
  stall the campaign; fork-mode harness for identical input delivery in both
  arms.
- Classifier: parse the raw bytes + the libraries' views to label each
  disagreement as a known ambiguity class, or flag UNKNOWN.
- Comparison: grey-box = AFL++ with coverage; black-box = AFL++ `-n` (no
  coverage). Same harness binary, same seed corpus, same budget, 3 repeats.

## 4. Results
### 4.1 What kinds of disagreements appear
Across campaigns (21M–48M executions), hundreds of disagreements were found and
**all mapped to ZipDiff's known ambiguity classes** (A2, A3, A4, B1, C1/C3, C2).
No new class was observed. (A first classifier flagged some UNKNOWN candidates;
on inspection each was a known class the classifier had not yet been taught to
detect — e.g. A2 file-size confusion.)

### 4.2 Grey-box vs black-box (3 repeats, equal 8-minute budget)
| metric | black-box | grey-box |
|---|---|---|
| executions in 8 min | ~0.41M | ~1.6M |
| raw crashes saved | ~2415 | ~115 |
| distinct disagreement signatures | ~153 | ~86 |
| **distinct ambiguity classes reached** | **4.7** | **6.7** |

- Raw and signature counts are **dominated by each tool's crash-saving policy**:
  black-box (no coverage) saves every crash; grey-box only saves crashes that
  reach new coverage. So those counts are not a fair capability comparison.
- The **save-policy-independent** metric is how many ambiguity *classes* each
  arm exercises. Grey-box wins consistently (6.7 vs 4.7) and reached B1
  (duplicate-name) in all three runs while black-box reached it in none.

### 4.3 Reading
For shallow, structurally-simple bugs like ZIP parser disagreements, blind
black-box fuzzing is already very effective at volume (consistent with ZipDiff's
black-box success). Coverage guidance's measurable benefit here is **broader
class coverage**, not more disagreements.

## 5. Limitations (honest)
- Equal *time* favors whichever arm runs faster; an equal-*executions*
  comparison is the stronger design (attempted; to be completed).
- Each arm is deduplicated by its own saved-crash set; a single common dedup
  (our classifier signature) over *all* encountered disagreements would be
  cleaner.
- Five libraries, one format, short budgets; >=5 repeats and longer budgets
  needed for statistical weight.
- No new ambiguity class and (so far) no memory-safety bug found; a dedicated
  per-library ASan campaign is ongoing.

## 6. Future work
- Equal-executions comparison; more repeats; longer budgets.
- More parsers and other archive formats (TAR, 3MF which is ZIP-based).
- Per-library ASan fuzzing for memory-safety bugs (responsible disclosure if
  found).

## 7. Artifact
All code, seeds, classifier, and raw results are in the repository, with a
PROGRESS.md recording every run honestly.

---
*Author: (you). Intended mentor/co-author: (Sir). Target: a security workshop
(e.g. WOOT) or a Q1 journal. arXiv preprint first.*
