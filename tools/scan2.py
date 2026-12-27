import sys,os,re;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import mkd,sd0
from multiprocessing import Pool
W=['〈원문〉','〈원문〉','〈원문〉','〈원문〉','〈원문〉','〈원문〉','〈원문〉','〈원문〉']
K=[(w,e,w.encode(e)) for w in W for e in('cp932','euc-jp','utf-8','utf-16-le')]
def one(i):
    d=mkd.get(i)
    if d[:4]!=b'SD0\0':return i,{}
    o=sd0.dec(d);r={}
    for w,e,b in K:
        n=o.count(b)
        if n:r[w,e]=n
    return i,r
if __name__=='__main__':
    with Pool(8) as p:
        for i,r in p.imap(one,sorted(mkd.files),chunksize=40):
            if r:print(i,len(r),sum(r.values()),sorted({e for w,e in r}))
