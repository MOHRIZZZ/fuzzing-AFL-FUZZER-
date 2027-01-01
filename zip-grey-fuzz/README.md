# Grey-box differential fuzzing of ZIP parsers

This experiment gives the **same ZIP file** to several C libraries that open ZIP
archives, and looks for files that two or more of them **accept but read
differently**. A difference like that is the root of real attacks: one program
(say an antivirus) sees safe content, another (the unpacker) sees something else.

The USENIX Security 2025 paper "My ZIP isn't your ZIP" studied these gaps with a
**black-box** fuzzer (it only looked at parser outputs). In its limitations it
notes a coverage-guided (**grey-box**) fuzzer might reach more cases. This project
tests that idea: every library is built with AFL++ instrumentation, so the fuzzer
sees which code runs and steers toward new paths.

## The parsers (all C, so AFL++ can instrument them)
1. libzip
2. minizip (zlib contrib)
3. libarchive (used by macOS Archive Utility, CMake, bsdtar)
4. minizip-ng
5. zziplib (mmapped reader)

## How it works
- `main5.c` runs one ZIP through all 5 libraries and compares what they extract.
  It calls abort() when 2+ accept the file but disagree, so AFL++ saves it.
- `zipdiff5` fires on any disagreement. `zipdiff5-strict` only fires when every
  accepting parser extracted at least one file (it ignores the easy
  "one side sees an empty archive" case, to hunt the harder content gaps).
- `classify.py` labels each saved disagreement as a known paper type
  (A3 filename confusion, A4 directory, B1 duplicate name, C2/C3 positioning),
  or flags it **UNKNOWN** — those are the ones worth investigating.

## Run it (GitHub Codespaces or any Linux)
```
sh setup.sh        # once: installs AFL++, clones the 5 libraries
sh build.sh        # builds zipdiff5 and zipdiff5-strict
python3 seeds.py   # makes starting ZIPs
afl-fuzz -i seeds -o out -x zip.dict -m none -- ./zipdiff5-strict
```
Leave it running; watch "saved crashes". To continue after Codespaces times out:
```
afl-fuzz -i - -o out -x zip.dict -m none -- ./zipdiff5-strict
```

## Look at what it found
```
python3 classify.py out          # group by known type, list UNKNOWN candidates
./zipdiff5 out/default/crashes/id:000000*   # show one in detail
```

## Status (honest)
The infrastructure works: 5 instrumented parsers, a strict harness, and a
classifier. Early runs found many disagreements, but so far **all map to the
paper's known ambiguity types** (mostly A3 filename confusion). No new type yet.
The goal now is long runs + the classifier surfacing anything it cannot label.
See PROGRESS.md for the full state and next steps.
