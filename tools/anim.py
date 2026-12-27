"""anim.py : 전투 그림(260~1077)에서 글자일 법한 가로로 긴 텍스처 훑기 -> out/b.png"""
import sys;sys.path.insert(0,'tools');import mkd,sd0,tx,pset,numpy as np
from multiprocessing import Pool
from PIL import Image
def f(i):
    try:o=bytes(sd0.dec(mkd.get(i)))
    except Exception:return i,[]
    R=[];p=0
    while (p:=o.find(b'PSET',p))>=0:
        try:
            D=pset.parse(o,p)
            for j,q in enumerate(D['tex']):
                t=q[0][2];ti=tx.tinfo(t,0) if t[:2]==b'TX' else None
                if ti and ti[0]>=ti[1]*2.2 and ti[0]>=24 and 7<=ti[1]<=60:
                    P,a,_=pset.img(o,D,j);P=np.vstack([P,np.zeros((256,3),np.uint8)]);R.append((ti[0]*ti[1],len(R),P[a]))
        except Exception:pass
        p+=4
    return i,[x[2] for x in sorted(R,key=lambda x:-x[0])[:2]]
if __name__=='__main__':
    with Pool(5) as p:L=p.map(f,range(260,1078),16)
    W=Image.new('RGB',(1900,2600),(50,0,50));x=y=n=0
    for i,I in L:
        for im in I:
            im=Image.fromarray(im);s=min(1,90/im.width,30/im.height);im=im.resize((max(1,int(im.width*s)),max(1,int(im.height*s))))
            if x+92>1900:x=0;y+=33
            W.paste(im,(x,y));x+=93;n+=1
    W.crop((0,0,1900,y+34)).save('out/b.png');print(n,y)
