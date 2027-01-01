#!/usr/bin/env python3
# Honest classifier: a disagreement among ACCEPTING parsers must have a known
# structural cause, else it is an UNKNOWN candidate. A pure accept-vs-reject
# split (accepters agree) is labelled separately (the paper excludes it).
import subprocess, glob, struct, collections, sys
BIN='./zipdiff5'; OUT=sys.argv[1] if len(sys.argv)>1 else 'out5'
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
def structural(b):
    lfh,cdh,total,neocd=parse(b); L=set()
    names=list(lfh.values())+[n for n,_ in cdh]
    if any(n.endswith(b'/') or n.endswith(b'\\') for n in names): L.add('A4 directory')
    cdn=[n for n,_ in cdh]
    if len(cdn)!=len(set(cdn)) or len(lfh)!=len(set(lfh.values())): L.add('B1 duplicate-name')
    for n,off in cdh:
        if off in lfh and lfh[off]!=n: L.add('A3 filename-confusion')
    if lfh and cdh and set(lfh.values())!=set(cdn): L.add('A3 filename-confusion')
    if total is not None and total!=len(cdh): L.add('C3 count-confusion')
    if neocd>1: L.add('C2 multiple-EOCDR')
    return L
def views(f):
    out=subprocess.run([BIN,f],capture_output=True,text=True).stdout.splitlines()
    acc={}; rej=0
    for x in out:
        p=x.split()
        if len(p)>=2 and p[1]=='ACCEPT': acc[p[0]]=frozenset(p[2:])
        elif len(p)>=2 and p[1]=='REJECT': rej+=1
    return acc,rej
cr=sorted(glob.glob(f'{OUT}/default/crashes/id*')); cnt=collections.Counter(); unknown=[]
for f in cr:
    b=open(f,'rb').read(); acc,rej=views(f)
    accepters_differ = len(set(acc.values()))>1
    names_per={p:frozenset(n.split('=')[0] for n in v) for p,v in acc.items()}
    same_names=len(set(names_per.values()))==1
    S=set(structural(b))
    if accepters_differ:
        if same_names: S.add('A2 size/content-confusion')  # same files, different bytes
        allout=[n for v in acc.values() for n in v]
        if any(n.split('=')[0].endswith('/') or n.split('=')[0].endswith(chr(92)) for n in allout): S.add('A4 directory')
        if len({len(v) for v in acc.values()})>1: S.add('C1/C3 entry-count')  # parsers find different # of files
        tag=', '.join(sorted(S)) if S else 'UNKNOWN (candidate!)'
        if not S: unknown.append(f)
    else:
        tag='accept/reject split only (paper excludes)'
    cnt[tag]+=1
print(f'{len(cr)} disagreements\n')
for k,v in cnt.most_common(): print(f'{v:4}  {k}')
print(f'\n=== UNKNOWN candidates (accepters differ, no known cause): {len(unknown)} ===')
for f in unknown[:15]:
    print('---',f.split("/")[-1]); print(subprocess.run([BIN,f],capture_output=True,text=True).stdout)
