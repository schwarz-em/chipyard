import re,sys
from collections import defaultdict
pat=re.compile(r"aln-l2 \S*(chiptop\d)\S* (\w\w)\s+(\d+)\s+(\d+)\s+([0-9a-f]+)\s+(\d+)")
f,chip,a,b,step=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5])
pend={}; bins=defaultdict(lambda:{'g':[], 'p':[], 'gl':[], 'pl':[]})
for l in open(f,errors='replace'):
    m=pat.search(l)
    if not m or m[1]!=chip: continue
    c=int(m[6])
    if not a-200<=c<b+200: continue
    k,op,src,addr=m[2],int(m[3]),int(m[4]),int(m[5],16)
    if k=='ia' and op in(0,1,4) and src<320: pend[src]=(c,op,addr)
    elif k=='id' and src in pend and op in(0,1):
        c0,o,ad=pend.pop(src)
        if not a<=c0<b: continue
        B=bins[(c0-a)//step]; t='g' if o==4 else 'p'
        B[t].append((ad>>6)&0x3f); B[t+'l'].append(c-c0)
med=lambda x: sorted(x)[len(x)//2] if x else -1
avg=lambda x: sum(x)/len(x) if x else 0
print(chip,"bin  get:set n lat | put:set n lat")
for i in sorted(bins):
    B=bins[i]
    print("%7d  g set %02x n=%3d lat %5.1f | p set %02x n=%3d lat %5.1f %s"%(a+i*step,med(B['g']),len(B['g']),avg(B['gl']),med(B['p']),len(B['p']),avg(B['pl']), "<<same" if B['g'] and B['p'] and abs(med(B['g'])-med(B['p']))<=1 else ""))
