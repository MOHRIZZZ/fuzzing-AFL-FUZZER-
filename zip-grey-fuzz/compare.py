#!/usr/bin/env python3
# Fair metric: coverage on (grey) vs off (black). Report raw disagreements,
# distinct disagreement signatures (dedup), and distinct known ambiguity classes.
import subprocess, glob, struct, sys, statistics, collections, os
BIN='./zipdiff5'
def u16(b,o): return struct.unpack_from('<H',b,o)[0] if o>=0 and o+2<=len(b) else 0
def u32(b,o): return struct.unpack_from('<I',b,o)[0] if o>=0 and o+4<=len(b) else 0
def parse(b):
    lfh={}; p=0
    while (p:=b.find(b'PK\x03\x04',p))>=0:
        nl=u16(b,p+26); lfh[p]=b[p+30:p+30+nl]; p+=4
    cdh=[]; p=0
    while (p:=b.find(b'PK\x01\x02',p))>=0:
        nl=u16(b,p+28); off=u32(b,p+42); cdh.append((b[p+46:p+46+nl],off)); p+=4
    eo=b.rfind(b'PK\x05\x06'); total=u16(b,eo+10) if eo>=0 else None
    return lfh,cdh,total,b.count(b'PK\x05\x06')
def views(f):
    out=subprocess.run([BIN,f],capture_output=True,text=True,timeout=10).stdout.splitlines()
    acc={}; rej=[]
    for x in out:
        p=x.split()
        if len(p)>=2 and p[1]=='ACCEPT': acc[p[0]]=tuple(sorted(p[2:]))
        elif len(p)>=2 and p[1]=='REJECT': rej.append(p[0])
    return acc,tuple(sorted(rej))
def classes(b,acc):
    L=set()
    if len(set(acc.values()))<=1: return L
    lfh,cdh,total,neocd=parse(b); cdn=[n for n,_ in cdh]
    names=list(lfh.values())+cdn
    if any(n.endswith(b'/') or n.endswith(b'\\') for n in names): L.add('A4')
    if len(cdn)!=len(set(cdn)) or len(lfh)!=len(set(lfh.values())): L.add('B1')
    for n,off in cdh:
        if off in lfh and lfh[off]!=n: L.add('A3')
    if lfh and cdh and set(lfh.values())!=set(cdn): L.add('A3')
    if total is not None and total!=len(cdh): L.add('C3')
    if neocd>1: L.add('C2')
    nm={p:frozenset(n.split('=')[0] for n in v) for p,v in acc.items()}
    if len(set(nm.values()))==1: L.add('A2')
    if any(n.split('=')[0].endswith('/') for v in acc.values() for n in v): L.add('A4')
    if len({len(v) for v in acc.values()})>1: L.add('C1/C3')
    return L
def run(d):
    cr=[f for f in glob.glob(f'{d}/**/crashes/id*',recursive=True)]
    sigs=set(); cls=set()
    for f in cr:
        try: b=open(f,'rb').read(); acc,rej=views(f)
        except Exception: continue
        if len(set(acc.values()))<=1: continue      # only real accepter-disagreements
        sigs.add((tuple(sorted(acc.values())),rej))
        cls|=classes(b,acc)
    return len(cr), len(sigs), cls
agg=collections.defaultdict(list)
for d in sorted([x for x in glob.glob('cmp/*') if os.path.isdir(x)]):
    mode=d.split('/')[-1].rsplit('_',1)[0]; raw,sig,cls=run(d)
    agg[mode].append((raw,sig,len(cls),cls))
    print(f'{d:14} raw={raw:4}  distinct_sigs={sig:4}  distinct_classes={len(cls)} {sorted(cls)}')
print('\n=== AVERAGES over repeats ===')
for mode,rows in sorted(agg.items()):
    raw=[r[0] for r in rows]; sig=[r[1] for r in rows]; dc=[r[2] for r in rows]; allc=set().union(*[r[3] for r in rows]) if rows else set()
    print(f'{mode:6} avg_raw={statistics.mean(raw):6.1f}  avg_distinct_sigs={statistics.mean(sig):5.1f}  avg_distinct_classes={statistics.mean(dc):.1f}  union={sorted(allc)}')
