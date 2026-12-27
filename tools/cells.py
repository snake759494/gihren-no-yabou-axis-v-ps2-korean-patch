"""22x22 격자 글 그림을 모아 글자 모양별로 묶는다 → out/cells.pkl {img:(i,k,rows,cols,[gid])}, out/gly.npy"""
import sys,os,pickle;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import mkd,sd0,tx,numpy as np
from multiprocessing import Pool
def one(i):
    o=sd0.dec(mkd.get(i));R=[]
    for k,(p,a,t,pl) in enumerate(tx.imgs(o)):
        w,h,bpp,st=t
        if bpp!=4 or h%22 or w%22:continue
        x=tx.pix(o,a,t).reshape(h//22,22,w//22,22).transpose(0,2,1,3)
        P=tx.pal(o,pl)[:16].tobytes() if pl else b''
        R.append((i,k,h//22,w//22,x.astype(np.uint8).reshape(-1,484),P,p))
    return R
if __name__=='__main__':
    inv=pickle.load(open('out/inv.pkl','rb'));ids=[r[0] for r in inv if any(x[2][2]==4 for x in r[2])]
    G={};L=[];C=[];pals={}
    with Pool(8) as p:
        for R in p.imap(one,ids,chunksize=40):
            for i,k,r,c,x,P,path in R:
                g=[]
                for q in x:
                    b=q.tobytes()
                    if b not in G:G[b]=len(L);L.append(q);C.append(0)
                    g.append(G[b]);C[G[b]]+=1
                pals[P]=pals.get(P,0)+1
                yield_=(i,k,r,c,g,path);A.append(yield_) if 'A' in globals() else globals().__setitem__('A',[yield_])
    pickle.dump((A,C),open('out/cells.pkl','wb'));np.save('out/gly.npy',np.array(L))
    print(len(A),len(L),sum(1 for c in C if c==1),len(pals),sorted(pals.values())[-5:])
    import collections;print(collections.Counter((a[3],a[2]) for a in A).most_common(40))
