#!/usr/bin/env python3
"""Far-chip service time (ca->dv) over time, from ucie-req traces: lists stall episodes
(requests with soc > THRESH), merged when closer than 100 cycles. Usage: align-soc.py ERR [THRESH]"""
import re,sys
from collections import defaultdict,deque
pat=re.compile(r"ucie-req (\S+) (ca|dv)\s+(\d+)\s+(\d+)")
T=int(sys.argv[2]) if len(sys.argv)>2 else 40
op=defaultdict(deque); out=defaultdict(list)
for l in open(sys.argv[1],errors="replace"):
    m=pat.search(l)
    if not m: continue
    die=[p for p in m[1].split(".") if p.startswith("chiptop")][0]; k=(die,int(m[3])); c=int(m[4])
    if m[2]=="ca": op[k].append(c)
    elif op[k]:
        if len(op[k])>0:
            a=op[k][0]
            # dv can repeat; take first dv after ca
            op[k].popleft(); out[die].append((a,c-a))
for die in sorted(out):
    rs=sorted(out[die]); ep=[]
    for a,s in rs:
        if s>T:
            if ep and a-ep[-1][1]<100: ep[-1][1]=a; ep[-1][2]=max(ep[-1][2],s); ep[-1][3]+=1
            else: ep.append([a,a,s,1])
    print(f"{die} serves {len(rs)} requests; {len(ep)} stall episodes (soc>{T}):")
    prev=None
    for a,b,mx,n in ep:
        print(f"   at {a:7d} len {b-a:4d} maxsoc {mx:4d} n={n:3d}"+(f"  (+{a-prev} since last)" if prev else "")); prev=a
