import sys,os,re,struct,collections;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import mkd,sd0,tx,pset
from multiprocessing import Pool
def one(i):
    d=mkd.get(i)
    if d[:4]!=b'SD0\0':return i,{}
    o=sd0.dec(d);c={}
    for t in(b'TX\0\0',b'CMP0',b'PTN\0SET',b'PSET2',b'MRG\0'):
        c[t]=len(re.findall(re.escape(t),o))
    f=0;e=0
    if o[:4]==b'MRG\0':f=len(tx.imgs(o))
    for p,b in pset.allp(o):
        try:D=pset.parse(o,b);f+=len({a for T in D['tex'] for a,z,t in T})
        except:e+=1
    return i,dict(tot=c[b'TX\0\0']+c[b'CMP0'],f=f,e=e,h=o[:4],n=len(o),m=c[b'MRG\0'],ps=c[b'PTN\0SET']+c[b'PSET2'])
if __name__=='__main__':
    with Pool(8) as p:R=p.map(one,sorted(mkd.files),chunksize=30)
    import itertools
    bad=[(i,c) for i,c in R if c and c['tot']!=c['f']]
    print(len(bad))
    for i,c in bad[:12]+bad[12::max(1,len(bad)//40)]:print(i,c)
    d=open('fs/elf.bin','rb').read()
    for t in(b'TX\0\0',b'CMP0',b'PTN\0SET',b'PSET2',b'MRG\0',b'SD0\0'):print(t,[hex(m.start()) for m in re.finditer(re.escape(t),d)][:10])
