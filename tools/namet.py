"""이름 그림 전부 그려 보고 좁힘 비율 통계 + 견본"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import mkd,sd0,tx,nload,render,random,numpy as np
from PIL import Image
K=[('plan',426,0,'plan'),('area',380,0,'area'),('char',224,0,'char'),('list',214,0,'mech'),('dic',511,865,'mech')]
random.seed(5);y=0;im=Image.new('RGB',(1560,2000),(90,0,0));f=lambda a,P:Image.fromarray(np.minimum(np.vstack([P[:,:3],np.zeros((256-len(P),3),int)])[a].astype(int)*3//2+20,255).astype('uint8'))
for kind,w,ad,src in K:
    D=nload.load(src);bad=[]
    if '-a' in sys.argv or 1:
        ids=sorted(D);x=0;pick=set(random.sample(ids,6))
        for i in ids:
            o=sd0.dec(mkd.get(i+ad));q=[z for z in tx.imgs(o) if z[2][0]==w]
            if not q:print('없음',kind,i,D[i]);continue
            p,t,ti,pl=q[0];P=tx.pal(o,pl);a,s=render.name(kind,D[i],w,ti[1],P,i)
            if s<.72:bad.append((round(s,2),i,D[i]))
            if i in pick:
                k=1.5;z=lambda r:r.resize((int(r.width*k),int(r.height*k)),0)
                g=z(f(tx.pix(o,t,ti),P));im.paste(g,(0,y));im.paste(z(f(a,P)),(780,y));y+=g.height+3
    print(kind,len(D),'많이 좁힘',len(bad),sorted(bad)[:12])
im.crop((0,0,1560,y)).save('out/a.png')
