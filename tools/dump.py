"""모든 TX 를 out/im/ID_K.png 로"""
import sys,os,pickle;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import mkd,sd0,tx,hashlib
from PIL import Image
from multiprocessing import Pool
def one(i):
    o=sd0.dec(mkd.get(i));R=[]
    for k,(p,a,t,pl) in enumerate(tx.imgs(o)):
        w,h,bpp,st=t
        x=tx.pix(o,a,t);key=hashlib.md5(x.tobytes()+(tx.pal(o,pl).tobytes() if pl else b'')).hexdigest()
        g=bpp==4 and h%22==0 and w%22==0
        R.append((i,k,w,h,bpp,key,g,p))
        if not g:
            f='out/im/%s.png'%key
            if not os.path.exists(f):Image.fromarray(tx.rgb(o,a,t,pl)).save(f,compress_level=1)
    return R
if __name__=='__main__':
    os.makedirs('out/im',exist_ok=True)
    inv=pickle.load(open('out/inv.pkl','rb'));ids=[r[0] for r in inv if r[2]]
    with Pool(8) as p:R=[x for r in p.imap(one,ids,chunksize=30) for x in r]
    pickle.dump(R,open('out/dump.pkl','wb'))
    import collections
    N=[x for x in R if not x[6]];print(len(R),len(N),len({x[5] for x in N}))
    print(collections.Counter((x[4],x[2],x[3]) for x in N).most_common(60))
