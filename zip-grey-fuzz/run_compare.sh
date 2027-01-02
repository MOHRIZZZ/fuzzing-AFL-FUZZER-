#!/bin/sh
# Fair A/B: identical harness, coverage ON (grey) vs OFF (-n, black). Same seeds, same time.
cd "$(dirname "$0")"
export AFL_SKIP_CPUFREQ=1 AFL_I_DONT_CARE_ABOUT_MISSING_CRASHES=1 AFL_NO_UI=1 AFL_SKIP_BIN_CHECK=1 AFL_NO_AFFINITY=1
T=${1:-480}; REPS=${2:-3}
rm -rf cmp; mkdir cmp
for rep in $(seq 1 $REPS); do
  for mode in grey black; do
    flag=""; [ "$mode" = black ] && flag="-n"
    timeout -s KILL $T afl-fuzz $flag -i seeds_fair -t 1000 -o cmp/${mode}_${rep} -x zip.dict -m none -- ./zipdiff5f-strict >/dev/null 2>&1
  done
done
python3 compare.py | tee cmp/summary.txt
