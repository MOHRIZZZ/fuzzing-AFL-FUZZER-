#!/usr/bin/env python3
# Group the saved crashes so duplicates of the same disagreement are shown once.
import subprocess, sys, os, glob
crashes = sorted(glob.glob('out/default/crashes/id*'))
if not crashes:
    print('no crashes yet'); sys.exit(0)
groups = {}
for f in crashes:
    out = subprocess.run(['./zipdiff-grey', f], capture_output=True, text=True).stdout.splitlines()
    def side(p):
        l = next((x[8:].strip() for x in out if x.startswith(p)), 'REJECT')
        parts = l.split()
        status = parts[0] if parts else 'REJECT'   # ACCEPT or REJECT
        names = ' '.join(sorted(w.split('=')[0] for w in parts[1:]))
        return f'{status}: {names}' if names else f'{status}: (0 files)'
    key = (side('libzip:'), side('minizip:'))
    groups.setdefault(key, []).append(f)
print(f'{len(crashes)} crash files, {len(groups)} distinct kinds\n')
for i, (k, fs) in enumerate(sorted(groups.items(), key=lambda x: -len(x[1])), 1):
    print(f'KIND {i}  ({len(fs)} files)')
    print(f'   libzip : {k[0]}')
    print(f'   minizip: {k[1]}')
    print(f'   example    : {fs[0]}\n')
