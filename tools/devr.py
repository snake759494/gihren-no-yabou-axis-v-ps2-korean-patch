"""개발 계획 설명(trans/dev.txt), 앞 항목과 같은 이름, 인물 도감 이름, 소개 카드(trans/card.txt), 저장 슬롯"""
import sys,os,pickle,struct,hashlib;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import numpy as np,cv2,mkd,sd0,tx,pset,render,tutr,kr
H=os.path.dirname(os.path.abspath(__file__));T=H+'/../trans/'
def enc4(a,ti,t):
    z=np.zeros((ti[1],ti[3]),np.uint8);z[:,:ti[0]]=a;z=z.reshape(-1);n=t[:12]+(z[0::2]|z[1::2]<<4).tobytes();return n+t[len(n):]
def descmap():
    """{(파일, 텍스처번호): 글} — 원본 그림이 같으면 같은 글"""
    f=H+'/../out/n176.pkl';u=pickle.load(open(f,'rb'));L=[l.rstrip('\n').split(' ',1) for l in open(T+'dev.txt',encoding='utf8')];M={}
    for (h,fs),(i,t) in zip(u.items(),L):assert fs[0]==int(i),(fs[0],i);M[h]=t
    return M
def desc(i,o,M):
    """개발 계획 파일의 PSET 설명 -> 새 파일"""
    for p,b in pset.allp(o):
        D=pset.parse(o,b);new={}
        for j,t in enumerate(D['tex']):
            q=t[0][2];ti=tx.tinfo(q,0);h=hashlib.md5(q).hexdigest()[:12]
            if h in M:new[j]=enc4(render.body(M[h],ti[0],ti[1]),ti,q)
        if new:return pset.mrgset(o,0,len(o),{p:pset.rebuild(o,b,new)}) if p else pset.rebuild(o,b,new)
    return o
def cards():
    L={int(l.split(' ',1)[0]):l.strip().split(' ',1)[1].split('|') for l in open(T+'card.txt',encoding='utf8')};seen={};out={};cur=None
    for i in range(9820,9957):
        o=sd0.dec(mkd.get(i))
        if o[:4]!=b'PSET':continue
        D=pset.parse(o,0);c,k,t=D['tex'][0][0];ti=tx.tinfo(t,0)
        if ti[0]!=450:continue
        if i in L:cur=L[i]
        h=hashlib.md5(t).hexdigest();N=seen.setdefault(h,cur);a=tx.pix(t+bytes(64),0,ti).copy();P=tx.pal(o,D['pal'][0]);C=P[a][...,:3].astype(int);w=C.min(2)>=110;R=[]
        for y in range(198,240):
            x=0
            while x<450:
                if w[y,x]:
                    e=x
                    while e<450 and w[y,e]:e+=1
                    if e-x>=125:R.append((x,e,y))
                    x=e
                else:x+=1
        G={}
        for x,e,y in R:
            k=min(G,key=lambda z:abs(z-x)) if G else None
            if k is None or abs(k-x)>12:G[x]=[(e,y)]
            else:G[k].append((e,y))
        B=[]
        for x in sorted(G):
            ys=sorted({y for e,y in G[x]});y1=ys[-1];
            up=[y for y in ys if y1-34<y<y1-18]
            if not up:raise SystemExit('상자 없음 %d %s'%(i,ys))
            B.append((x,G[x][0][0],max(up)+1,min(y for y in ys if y>max(up)+10)))
        assert len(B)==len(N),(i,B,N)
        for (x,e,y0,y1),s in zip(B,N):
            y0+=1;y1-=1;x0,x1=x+3,e-3;q=a[y0:y1,x0:x1];bg=np.bincount(q.ravel()).argmax();cb=P[bg][:3].astype(float);g=tutr.big(s,'HE',21,x1-x0-8,.55);h,W=g.shape
            A=np.zeros(q.shape);yy=(q.shape[0]-h)//2;xx=(q.shape[1]-W)//2;A[yy:yy+h,xx:xx+W]=g;t3=cb*(1-A[...,None])+np.array([128,128,128.])*A[...,None];ok=np.arange(1,len(P))
            z=ok[((t3[:,:,None]-P[ok][None,None,:,:3])**2).sum(3).argmin(2)].astype(np.uint8);z[A<.03]=bg;a[y0:y1,x0:x1]=z
        s=np.zeros((ti[1],ti[3]),np.uint8);s[:,:ti[0]]=a;r=t[:12]+s.tobytes();r+=t[len(r):];assert len(r)==len(t);assert k_ok(o,c,t);out[i]=bytes(o[:c])+r+bytes(o[c+len(t):])
    return out
def k_ok(o,c,t):return bytes(o[c:c+len(t)])==t
def slots(o):
    """130번 (1,) 저장 슬롯: 〈원문〉/〈원문〉/〈원문〉/〈원문〉. o=이미 고친 130번"""
    b=dict(pset.allp(o))[(1,)];D=pset.parse(o,b);new={}
    for j in range(1,10):
        t=D['tex'][j][0][2];ti=tx.tinfo(t,0);a=tx.pix(t+bytes(64),0,ti).copy();S=a.copy();bt=np.bincount(a.ravel(),minlength=16);hi=int(bt[3:7].argmax())+3
        for (x0,y0,x1,y1),s in(((8,12,60,34),'난이도'),((8,60,74,82),'턴 수'),((55,81,106,101),'턴'),((8,109,86,131),'플레이 시간')):
            r=a[y0:y1,x0:x1];m=cv2.dilate((r>hi).astype(np.uint8),np.ones((3,3),np.uint8));u=(cv2.inpaint((r*16).astype(np.uint8),m,4,cv2.INPAINT_TELEA)/16.);u=np.where(m>0,np.where(u<(2+hi)/2,2,hi),r).astype(float)
            C,iy=render.cov(s,'HE',16.5,x1-x0-2);A=np.zeros(r.shape);render.put(A,C,3 if s!='턴' else 4,round((y1-y0)/2-8.25-iy));A=np.clip(A,0,1)**.85;a[y0:y1,x0:x1]=np.rint(u+(15-u)*A)
        new[j]=enc4(a,ti,t)
    return pset.mrgset(o,0,len(o),{(1,):pset.rebuild(o,b,new)})
if __name__=='__main__':
    from PIL import Image
    c=cards();ks=sorted(c);print(len(ks));W=Image.new('RGB',(1840,1000));f=lambda x:Image.fromarray(np.minimum(x.astype(int)*2,255).astype('uint8'))
    for n,i in enumerate(ks[::3][:44]):
        o=c[i];D=pset.parse(o,0);t=D['tex'][0][0][2];a=tx.pix(t+bytes(64),0,tx.tinfo(t,0));W.paste(f(tx.pal(o,D['pal'][0])[a][100:,:,:3]).crop((0,100,450,136)),(n%4*460,n//4*40))
    o=slots(sd0.dec(mkd.get(130)));b=dict(pset.allp(o))[(1,)];D=pset.parse(o,b)
    for j in range(1,10):t=D['tex'][j][0][2];W.paste(f(tx.pal(o,D['pal'][0])[tx.pix(t,0,tx.tinfo(t,0))][...,:3]).resize((198,260)),((j-1)*204,450))
    M=descmap();x=0
    for i in(1103,1139,1300,1417,1669,1342,1303):
        o=desc(i,sd0.dec(mkd.get(i)),M)
        for p,b in pset.allp(o):
            D=pset.parse(o,b)
            for t in D['tex']:q=t[0][2];W.paste(f(tx.pal(o,D['pal'][0])[tx.pix(q,0,tx.tinfo(q,0))][...,:3]),(x,730));x+=180
    W.save('out/a.png')
