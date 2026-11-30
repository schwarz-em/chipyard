#!/usr/bin/env python3
"""Per-copy breakdown of ucie-req traces: each die's requests in chunks of N (default 512,
one 4 KiB copy), with mean step times, span (first av to last md) and in-flight count.
Usage: align-req.py ERRFILE [N]"""
import re,sys
from collections import defaultdict,deque
from statistics import mean
STEPS=["av","af","ra","ca","dv","cd","rd","md"]; REQ={"av","af","rd","md"}
SEG=[("wait","av","af"),("linkA","af","ra"),("rxA","ra","ca"),("soc","ca","dv"),("dwait","dv","cd"),("linkD","cd","rd"),("rxD","rd","md"),("total","av","md")]
pat=re.compile(r"ucie-req (\S+) (\w\w)\s+(\d+)\s+(\d+)")
N=int(sys.argv[2]) if len(sys.argv)>2 else 512
ev=[]
for l in open(sys.argv[1],errors="replace"):
    m=pat.search(l)
    if m:
        die=[p for p in m[1].split(".") if p.startswith("chiptop")][0]
        ev.append((int(m[4]),STEPS.index(m[2]),die,m[2],int(m[3])))
ev.sort(); dies=sorted({e[2] for e in ev}); other={dies[0]:dies[1],dies[1]:dies[0]}
reqs=defaultdict(list); op=defaultdict(deque)
for c,_,die,e,s in ev:
    rq=die if e in REQ else other[die]; q=op[(rq,s)]
    if e=="av":
        if not any("af" not in r for r in q):
            r={"av":c}; q.append(r); reqs[rq].append(r)
        continue
    if e=="dv" and any("dv" in r and "cd" not in r for r in q): continue
    if e=="af" and all("af" in r for r in q):
        r={"av":c}; q.append(r); reqs[rq].append(r)
    for r in q:
        if e not in r: r[e]=c; break
    while q and "md" in q[0]: q.popleft()
for die in dies:
    rs=[r for r in reqs[die] if all(s in r for s in STEPS)]
    print(f"{die}: {len(rs)} requests")
    print("  "+" ".join(f"{n:>7}" for n,_,_ in SEG)+"    span  start")
    # split on idle gaps > 300 first, then into chunks of N
    groups=[]; st=0
    for i in range(1,len(rs)+1):
        if i==len(rs) or rs[i]["av"]-rs[i-1]["av"]>300:
            groups.append(rs[st:i]); st=i
    for g in groups:
        for j in range(0,len(g),N):
            b=g[j:j+N]
            if len(b)<32: continue
            print("  "+" ".join(f"{mean(r[e]-r[s] for r in b):7.2f}" for _,s,e in SEG)+f"  {max(r['md'] for r in b)-b[0]['av']:6d}  {b[0]['av']} n={len(b)}")
