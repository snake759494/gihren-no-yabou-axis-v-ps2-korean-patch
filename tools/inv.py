import sys,os,pickle;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import mkd,sd0,tx
from multiprocessing import Pool
def one(i):
    d=mkd.get(i)
    if d[:4]!=b'SD0\0':return i,None,[],0
    o=sd0.dec(d)
    if o[:4]!=b'MRG\0':return i,bytes(o[:8]),[],len(o)
    try:return i,b'MRG',tx.imgs(o),len(o)
    except Exception as e:return i,repr(e),[],len(o)
if __name__=='__main__':
    with Pool(8) as p:R=p.map(one,sorted(mkd.files),chunksize=40)
    pickle.dump(R,open('out/inv.pkl','wb'))
