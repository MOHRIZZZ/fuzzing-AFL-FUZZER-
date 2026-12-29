#!/usr/bin/env python3
# Group the saved crashes so duplicates of the same disagreement are shown once.
import subprocess, sys, os, glob
crashes = sorted(glob.glob('out/default/crashes/id*'))
if not crashes:
    print('no crashes yet'); sys.exit(0)
groups = {}
for f in crashes:
    out = subprocess.run(['./zipdiff-grey', f], capture_output=True, text=True).stdout.splitlines()
    lz = next((l[8:].strip() for l in out if l.startswith('libzip:')), '')
    mz = next((l[8:].strip() for l in out if l.startswith('minizip:')), '')
    # key = just the file names each side saw, so same shape groups together
    key = (' '.join(sorted(w.split('=')[0] for w in lz.split())) or 'REJECTED',
           ' '.join(sorted(w.split('=')[0] for w in mz.split())) or 'REJECTED')
    groups.setdefault(key, []).append(f)
print(f'{len(crashes)} crash files, {len(groups)} distinct kinds\n')
for i, (k, fs) in enumerate(sorted(groups.items(), key=lambda x: -len(x[1])), 1):
    print(f'KIND {i}  ({len(fs)} files)')
    print(f'   libzip saw : {k[0]}')
    print(f'   minizip saw: {k[1]}')
    print(f'   example    : {fs[0]}\n')
