import sys,os,pickle,hashlib;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import mkd,sd0,pset,numpy as np,collections
from PIL import Image
from multiprocessing import Pool
def one(i):
    d=mkd.get(i)
    if d[:4]!=b'SD0\0':return []
    o=sd0.dec(d);R=[]
    for p,b in pset.allp(o):
        try:D=pset.parse(o,b)
        except Exception as e:R.append((i,p,'ERR '+repr(e)));continue
        for j,T in enumerate(D['tex']):
            for k,(a,z,t) in enumerate(T):
                if not t:R.append((i,p,j,k,'?'+repr(z)));continue
                pl,x,ti=pset.img(o,D,j,k,0)
                key=hashlib.md5(x.tobytes()+bytes(str(x.shape),'ascii')).hexdigest()
                f='out/ps/%s.png'%key
                if not os.path.exists(f):
                    c=np.vstack([pl,np.zeros((256,3),np.uint8)])[:256];Image.fromarray(c[x].astype(np.uint8)).save(f,compress_level=1)
                R.append((i,p,j,k,ti,key,len(D['pal']),len(D['spr']),D['idx'][:4]))
    return R
if __name__=='__main__':
    os.makedirs('out/ps',exist_ok=True)
    with Pool(8) as P:R=[x for r in P.imap(one,sorted(mkd.files),chunksize=30) for x in r]
    pickle.dump(R,open('out/ps.pkl','wb'))
    E=[r for r in R if len(r)<9];print(len(R),'오류',len(E),E[:8])
    c=collections.OrderedDict()
    for r in R:
        if len(r)==9:c.setdefault((r[0],r[1]),[]).append(r[4][:3])
    u=len({r[5] for r in R if len(r)==9});print('고유',u)
