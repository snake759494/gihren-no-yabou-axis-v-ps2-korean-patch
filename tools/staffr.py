"""엔딩 출연진·스태프 명단(10774~10784) 왼쪽 칸(배역·직책)과 제작사 다시 그리기. build() -> {id: 새 바이트}"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import numpy as np,mkd,sd0,tx,mp,kr,render
from PIL import Image,ImageDraw
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','trans','staff.txt')
def load():
    F={};P=[]
    for i in range(10774,10785):
        o=F[i]=bytearray(sd0.dec(mkd.get(i)));W=list(tx.walk(o))
        for j,(m,b,e,p) in enumerate(W):
            if m==b'MP20':P.append((i,b,W[j+1][1],mp.comp(o,b,W[j+1][1]).astype(int)))
    return F,P
def stitch(P):
    y=[0]
    for (_,_,_,a),(_,_,_,b) in zip(P,P[1:]):
        H=a.shape[0];m=(9,0)
        for u in range(3,60):
            A=a[H-u:,:512];B=b[:u];t=(A+B).sum()
            if t>300:m=min(m,(np.abs(A-B).sum()/t,u))
        y.append(y[-1]+H-(m[1] if m[0]<.2 else 0));P_=m
    G=np.zeros((y[-1]+400,512),int)
    for v,(_,_,_,c) in zip(y,P):G[v:v+c.shape[0],:c.shape[1]]=np.maximum(G[v:v+c.shape[0],:c.shape[1]],c)
    return y,G
def rows(s):
    r=s.max(1)>5;L=[];a=None
    for j,v in enumerate(list(r)+[False]):
        if v and a is None:a=j
        if not v and a is not None:
            if L and j-L[-1][0]<=23:L[-1][1]=j
            else:L.append([a,j])
            a=None
    return L
def items(G):
    # (줄 위, 아래, 왼쪽 x, 오른쪽 x): 306 앞에서 시작하는 덩어리
    R=[]
    for a,b in rows(G):
        x=np.where(G[a:b].max(0)>5)[0];l=x[x<306]
        if len(l):
            g=np.where(np.diff(x)>40)[0];e=x[g[0]]+1 if len(g) and x[g[0]]<306 else (x[x<306].max()+1 if (x>=309).any() and not ((x>=300)&(x<309)).any() else x.max()+1);R.append((a,b,int(x[0]),int(e)))
    return R
RIGHT={'디버그':(309,'BEC 품질관리실'),'제작':(302,'(주)선라이즈')}
def text():return [t for l in open(T,encoding='utf8') for t in l.rstrip('\n').split('|')]
def label(G,a,b,x0,t,center=None,right=None):
    F=kr.font('Eb',21);y0,y1=render._iy('Eb',21);w=round(F.getlength(t))
    im=Image.new('L',(w+4,40));ImageDraw.Draw(im).text((1,20-(y0+y1)/2),t,255,font=F)
    if center:x0=round(center-im.width/2)
    lim=(right or 512)-x0
    if im.width>lim:print('좁힘',t,lim/im.width);im=im.resize((lim,40),Image.LANCZOS)
    A=np.zeros(G.shape);render.put(A,np.asarray(im)/255.,x0,round((a+b)/2)-20);q=np.rint(np.clip(A[a-12:b+12],0,1)**.8*15).astype(int);G[a-12 if a>12 else 0:b+12]=np.maximum(G[max(a-12,0):b+12],q)
def compose(G):
    R=items(G);X=text();assert len(R)==len(X),(len(R),len(X));G=np.vstack([np.zeros((20,512),int),G]);N=G.copy()
    for (a,b,l,r),t in zip(R,X):N[a+17:b+23,max(0,l-4):r+3]=0
    for (a,b,l,r),t in zip(R,X):
        if t in RIGHT and l<5 and r<306 and b<14500:N[a+17:b+23,300:]=0
    for (a,b,l,r),t in zip(R,X):
        a+=20;b+=20
        c=(l+r)/2 if l>100 and r!=446 else None
        label(N,a,b,l-1 if l>20 else 2,t,c,None if r>306 or c else 306)
        if t in RIGHT and b<14500:label(N,a,b,*RIGHT[t])
    return N[20:]
def build(dbg=None):
    F,P=load();y,G=stitch(P);N=compose(G)
    if dbg is not None:dbg+=[G,N]
    for v,(i,b,t,c) in zip(y,P):
        o=F[i];mw,mh,tw,th,pw,ph,_=mp.info(o,b);ti=tx.tinfo(o,t);q=N[v:v+c.shape[0],:c.shape[1]];tiles={}
        M=np.zeros((mh,mw),np.uint16);cap=ti[1]//ph*(ti[0]//pw);n0=int(mp.info(o,b)[6].max())+1
        if c[:0].size==0:pass
        for yy in range(mh):
            for xx in range(mw):M[yy,xx]=tiles.setdefault(q[yy*ph:yy*ph+ph,xx*pw:xx*pw+pw].astype(np.uint8).tobytes(),len(tiles))
        assert len(tiles)<=cap,(i,len(tiles),cap)
        S=np.zeros((ti[1],ti[3]),np.uint8)
        for z,k in tiles.items():S[k//tw*ph:k//tw*ph+ph,k%tw*pw:k%tw*pw+pw]=np.frombuffer(z,np.uint8).reshape(ph,pw)
        s=S.reshape(-1);s=(s[0::2]|s[1::2]<<4).tobytes();o[t+12:t+12+len(s)]=s;o[b+20:b+20+2*mw*mh]=M.tobytes()
        assert (mp.comp(bytes(o),b,t)==q).all()
    return {i:bytes(o) for i,o in F.items()}
if __name__=='__main__':
    D=[];build(D);N=(np.clip(D[1],0,15)*17).astype(np.uint8);H=1900;I=[N[k*H:k*H+H] for k in range(9)];I=[np.vstack([x,np.zeros((H-len(x),512),np.uint8)]) for x in I]
    for n in range(2):Image.fromarray(np.hstack(I[n*5:n*5+5])).save('out/sr%d.png'%n)
