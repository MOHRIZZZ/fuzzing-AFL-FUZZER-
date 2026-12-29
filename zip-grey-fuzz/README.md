# Grey-box differential fuzzing of ZIP parsers

This is a small experiment. It gives the same ZIP file to two C libraries,
libzip and minizip, and looks for files that both libraries open but read
differently. When that happens it is a parsing gap, the kind that can be
abused to hide content from one program while another program sees it.

The USENIX Security 2025 paper "My ZIP isn't your ZIP" studied these gaps
with black-box fuzzing. In its limitation section the authors note that a
coverage-guided (grey-box) fuzzer might reach more cases. This project tries
that: it builds both libraries with AFL++ instrumentation so the fuzzer can
see which code runs and steer toward new paths.

## What is in here

- `main.c` runs one ZIP through both libraries and compares the files they extract.
  It calls abort() when they both accept the file but disagree, so AFL++ records it.
- `r_libzip.c`, `r_minizip.c` are the two readers, each a thin wrapper.
- `view.h` is the shared data structure.
- `setup.sh` installs AFL++ and fetches the two libraries.
- `build.sh` builds everything with afl-clang-fast.
- `seeds.py` writes a few valid ZIP files to start from.
- `zip.dict` is a list of ZIP magic bytes to help the fuzzer.
- `triage.py` groups the saved crashes so duplicates are shown once.

Tested versions: libzip cec7f0b, zlib v1.3.1.

## How to run (GitHub Codespaces or any Linux)

```
sh setup.sh        # once
sh build.sh        # builds ./zipdiff-grey
python3 seeds.py   # makes the seeds folder
afl-fuzz -i seeds -o out -x zip.dict -m none -- ./zipdiff-grey
```

Leave it running. The line "saved crashes" on the AFL++ screen counts the
disagreements found so far. Codespaces stops when idle, so restart the same
afl-fuzz command with `-i -` in place of `-i seeds` to continue:

```
afl-fuzz -i - -o out -x zip.dict -m none -- ./zipdiff-grey
```

## Looking at what it found

```
python3 triage.py                 # group the crashes
./zipdiff-grey out/default/crashes/id:000000*   # show one in detail
```

For each saved ZIP, check whether the disagreement is already one of the 14
types in the paper, or something not listed. Report anything that looks like
a real security gap to the library privately before writing about it.
