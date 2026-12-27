"""sheet2.py 출력 시작 끝 [최소폭 최대폭 [축소]] : 손대지 않은 고유 그림 모아 보기(id 표시)"""
import sys,pickle;sys.path.insert(0,'tools');import tx,mkd,sd0,pset,numpy as np
from PIL import Image,ImageDraw
def pics(i,want):
    o=sd0.dec(mkd.get(i))
    for z in tx.imgs(o):
        k=('T',)+z[0]
        if k in want:yield k,tx.rgb(o,*z[1:])[...,:3]
    if any(k[0]=='P' for k in want):
        for p,b in pset.allp(o):
            D=pset.parse(o,b);C={}
            for j,t in enumerate(D['tex']):
                for n,q in enumerate(t):
                    k=('P',)+p+(j,n)
                    if k in want:
                        ti=tx.tinfo(q[2],0);a=tx.pix(q[2]+bytes(64),0,ti);need=a.max()+1
                        P=next((x for x in (tx.pal(o,y) for y in D['pal']) if len(x)>=(17 if ti[2]==8 else 16)),None)
                        if P is None:P=np.repeat(np.arange(256)[:,None],3,1)//2
                        yield k,P[np.minimum(a,len(P)-1)][...,:3]
if __name__=='__main__':
    out,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);lo,hi=(int(x) for x in sys.argv[4:6]) if len(sys.argv)>5 else (0,9999);sc=float(sys.argv[6]) if len(sys.argv)>6 else 1
    R=pickle.load(open('out/audit.pkl','rb'));u=set();S=[];W=1900;H=1900;cur=Image.new('RGB',(W,H),(70,0,70));d=ImageDraw.Draw(cur);x=y=h=0;n=0
    for i in range(a,b+1):
        w=set()
        for k,t,hs,c in R[i] or []:
            if not c and t and hs not in u and lo<=t[0]<=hi and t[1]>=8:u.add(hs);w.add(k)
        if not w:continue
        try:L=list(pics(i,w))
        except Exception as e:print(i,e);continue
        first=1
        for k,c in L:
            im=Image.fromarray(np.minimum(c.astype(int)*2,255).astype('uint8'))
            if sc!=1:im=im.resize((max(1,int(im.width*sc)),max(1,int(im.height*sc))),Image.LANCZOS)
            ww=max(im.width,28 if first else 0)
            if x+ww>W:x=0;y+=h+2;h=0
            if y+im.height+10>H:S.append(cur);cur=Image.new('RGB',(W,H),(70,0,70));d=ImageDraw.Draw(cur);x=y=h=0
            if first:d.text((x,y),str(i),(255,255,0))
            cur.paste(im,(x,y+10));x+=ww+2;h=max(h,im.height+10);first=0;n+=1
    S.append(cur)
    for k,s in enumerate(S):s.save('out/%s_%d.png'%(out,k))
    print(out,n,'장',len(S),'쪽')
