#!/usr/bin/env python3
"""Summarise aln-l2 lines in a cycle window. Usage: align-l2.py ERR START END [list]"""
import re,sys
from collections import Counter
pat=re.compile(r"aln-l2 \S*(chiptop\d)\S* (\w\w)\s+(\d+)\s+(\d+)\s+([0-9a-f]+)\s+(\d+)")
a,b=int(sys.argv[2]),int(sys.argv[3]); lst=len(sys.argv)>4
cnt=Counter(); ev=[]
for l in open(sys.argv[1],errors='replace'):
    m=pat.search(l)
    if not m: continue
    c=int(m[6])
    if a<=c<b:
        cnt[(m[1],m[2],int(m[3]))]+=1
        if m[2] in('oa','oc','ib','ic'): ev.append((c,m[1],m[2],int(m[3]),int(m[4]),m[5]))
for k in sorted(cnt): print(k,cnt[k])
if lst:
    for e in ev: print(*e)
