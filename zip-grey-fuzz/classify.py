#!/usr/bin/env python3
# Label each disagreement as a known paper type (A3/A4/B1/C2/C3) or flag UNKNOWN.
import subprocess, glob, struct, collections, sys
BIN='./zipdiff5-strict'; OUT=sys.argv[1] if len(sys.argv)>1 else 'out5'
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
def labels(b):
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
def harness(f):
    out=subprocess.run([BIN,f],capture_output=True,text=True).stdout.splitlines()
    return [(p[0],p[1]) for x in out if len(p:=x.split())>=2 and p[1] in ('ACCEPT','REJECT')]
cr=sorted(glob.glob(f'{OUT}/default/crashes/id*')); cnt=collections.Counter(); unknown=[]
for f in cr:
    b=open(f,'rb').read(); rows=harness(f); L=labels(b)
    if any(s=='REJECT' for _,s in rows) and any(s=='ACCEPT' for _,s in rows):
        L.add('accept/reject split (paper excludes)')
    tag=', '.join(sorted(L)) if L else 'UNKNOWN (candidate!)'
    cnt[tag]+=1
    if not L: unknown.append(f)
print(f'{len(cr)} disagreements\n')
for k,v in cnt.most_common(): print(f'{v:4}  {k}')
print(f'\n=== UNKNOWN candidates: {len(unknown)} ===')
for f in unknown[:12]:
    print('---',f.split("/")[-1]); print(subprocess.run([BIN,f],capture_output=True,text=True).stdout)
