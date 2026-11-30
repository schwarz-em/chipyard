import re,sys
from collections import defaultdict
pat=re.compile(r"aln-l2 \S*(chiptop\d)\S* (\w\w)\s+(\d+)\s+(\d+)\s+([0-9a-f]+)\s+(\d+)")
f=sys.argv[1]; wins=[tuple(map(int,w.split('-'))) for w in sys.argv[2:]]
pend={}; st=defaultdict(lambda:[0,0,0,0])
for l in open(f,errors='replace'):
    m=pat.search(l)
    if not m: continue
    c=int(m[6]); ch=m[1]
    k,op,src,addr=m[2],int(m[3]),int(m[4]),int(m[5],16)
    if k=='ia' and op in(0,1,4): pend[(ch,src)]=(c,op,addr)
    elif k=='id' and (ch,src) in pend and op in (0,1):
        c0,o,ad=pend.pop((ch,src))
        for i,(a,b) in enumerate(wins):
            if a<=c0<b:
                kind='put' if o in(0,1) else 'get'
                if src>=384 or src in(320,322): kind='other'
                s=st[(i,ch,kind)]; s[0]+=1; s[1]+=c-c0; s[2]=max(s[2],c-c0); s[3]+= (c-c0)>=40
for k in sorted(st):
    s=st[k]; print("win%d %s %-5s n=%4d mean %6.2f max %3d n>=40: %d"%(k[0],k[1],k[2],s[0],s[1]/s[0],s[2],s[3]))
