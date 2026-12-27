import sys,os,re,struct,collections;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import mkd,sd0
from multiprocessing import Pool
def mrg(o):
    n,=struct.unpack_from('<I',o,8);of=struct.unpack_from('<%dI'%n,o,12);T=struct.unpack_from('<I',o,4)[0]
    E=list(of[1:])+[T]
    return [(a,b) for a,b in zip(of,E)]
def one(i):
    d=mkd.get(i)
    if d[:4]!=b'SD0\0':return i,'BSS'
    o=sd0.dec(d)
    if o[:4]!=b'MRG\0':return i,repr(o[:4])
    return i,'M'+str([ (bytes(o[a:a+4]).decode('latin1') if o[a:a+3].isalpha() else o[a:a+4].hex())  for a,b in mrg(o)][:12])
if __name__=='__main__':
    with Pool(8) as p:R=p.map(one,sorted(mkd.files),chunksize=40)
    c=collections.Counter(s for i,s in R)
    f=collections.defaultdict(list)
    for i,s in R:f[s].append(i)
    for s,n in c.most_common(45):print(n,s[:150],f[s][:5],f[s][-1])
    print(len(c))
