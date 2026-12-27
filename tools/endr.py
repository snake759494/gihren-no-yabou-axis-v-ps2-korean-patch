"""엔딩 스크롤 글(10563~10573) 다시 그리기. build() -> {id: 새 바이트}"""
import sys,os,struct;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import numpy as np,mkd,sd0,tx,mp,kr,render
from PIL import Image,ImageDraw
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','trans')
def text():
    o={};k=None
    for l in open(f'{T}/end.txt',encoding='utf8'):
        l=l.rstrip('\n')
        if l[0]=='@':k=tuple(map(int,l[1:].split('.')));o[k]=[]
        else:o[k].append(l)
    return o
def lines(t):
    r=t.max(1)>6;L=[];s=None
    for j,v in enumerate(list(r)+[False]):
        if v and s is None:s=j
        if not v and s is not None:
            if L and j-L[-1][0]<=23 and s-L[-1][1]<8:L[-1][1]=j
            else:L.append([s,j])
            s=None
    return L
def assign(cs):
    n=0;out=[]
    for j,c in enumerate(cs):
        ln=lines(c);rep=0
        if j:
            a=cs[j-1];A0=lines(a);end=np.where(a.max(1)>0)[0].max()+1;f=ln[0];ftr=f[0]<3 and f[1]-f[0]<18;ltr=A0[-1][1]-A0[-1][0]<18;sc=[]
            for r in range(1,min(6,len(A0)+1)):
                q=A0[-r];v=end-q[0]+f[0] if not ftr else end-(q[1] if q[1]-q[0]>=18 else q[0]+20)+f[1];m=(9,0)
                for d in range(-2,3):
                    u=v+d
                    if u<2 or u>min(end,len(c)):continue
                    A=a[end-u:end];B=c[:u];t=(A+B).sum()
                    if t>300:m=min(m,(np.abs(A-B).sum()/t,u))
                sc.append((m[0],r))
            s0,r0=min(sc);rep=r0 if s0<.45 else (1 if ftr or ltr else 0)
        ix=list(range(n-rep,n-rep+len(ln)));n=ix[-1]+1 if ix else n;out.append([(a,b,x) for (a,b),x in zip(ln,ix)])
    return n,out
def offs():
    # 엔딩마다 글 그림 세 장이 화면에 놓이는 세로 위치(ELF 0x27abb8)
    import iso;e=iso.get('SLPS_259.14')
    return [struct.unpack_from('<3H',e,0x27abb8-0xff000+6*i) for i in range(43)]
def centers(L,O):
    # 줄 번호 -> 화면 기준 가운데(두 장에 걸친 줄이 정확히 겹치도록 한 값만 씀)
    D={}
    for l,o in zip(L,O):
        for a,b,x in l:
            full=b-a>=18;v=o+((a+b)/2 if full else b-10.5 if a<3 else a+10.5)
            if x not in D or full and not D[x][0]:D[x]=(full,v)
    return {x:round(v) for x,(f,v) in D.items()}
def draw(c,L,txt,sx=1,Y=None,off=0,keep=None):
    h,w=c.shape;A=np.zeros((h,w));F=kr.font('Bd',21);y0,y1=render._iy('Bd',21);H=np.where(c.max(1)>0)[0].max()+1
    for k,(a,b,x) in enumerate(L):
        if keep is not None and x not in keep:continue
        t=txt[x];lw=F.getlength(t);im=Image.new('L',(int(lw)+4,40));ImageDraw.Draw(im).text((1,20-(y0+y1)/2),t,255,font=F);W=round(min(im.width,w-2)*sx)
        if W<im.width:im=im.resize((W,40),Image.LANCZOS)
        full=b-a>=18;top=a<3 and not full;yc=(b-10.5) if top and k==0 else a+10.5
        if full:yc=(a+b)/2
        if Y:yc=Y[x]-off
        px=1
        if x==0:xs=np.where(c[a:b].max(0)>6)[0];px=round((xs.min()+xs.max()+1-W)/2)
        C=np.asarray(im)/255.;y=round(yc)-20
        if not full and not top:C=C[:max(0,b-y)]
        render.put(A,C,px,y)
    return np.rint(np.clip(A,0,1)**.8*15).astype(np.uint8)
def build(dbg=None):
    T=text();out={};OF=offs()
    for i in range(10563,10574):
        o=bytearray(sd0.dec(mkd.get(i)));W=list(tx.walk(o));G={}
        for j,(m,b,e,p) in enumerate(W):
            if m==b'MP20':G.setdefault(p[0],[]).append((b,W[j+1][1]))
        for g,P in G.items():
            cs=[mp.comp(o,b,t).astype(int) for b,t in P];n,L=assign(cs);txt=T[i,g]
            if n!=len(txt):print('줄 수 다름',i,g,n,len(txt),[[(a,b,x) for a,b,x in l] for l in L]);continue
            O=OF[(i-10563)*4+g];Y=centers(L,O);own={}
            for j,l in enumerate(L):
                for a,b,x in l:
                    if b-a>=18:own.setdefault(x,j)
            keep=[{x for a,b,x in l if own.get(x,j)==j} for j,l in enumerate(L)]
            def fit(sx):
              R=[]
              for (b,t),c,l,of,kp in zip(P,cs,L,O,keep):
                mw,mh,tw,th,pw,ph,_=mp.info(o,b);ti=tx.tinfo(o,t);q=draw(c,l,txt,sx,Y,of,kp);tiles={bytes(1024):0};M=np.zeros((mh,mw),np.uint16)
                for y in range(mh):
                    for x in range(mw):M[y,x]=tiles.setdefault(q[y*32:y*32+32,x*32:x*32+32].tobytes(),len(tiles))
                if len(tiles)>ti[1]//32*(ti[0]//32):return None
                R.append((q,tiles,M))
              return R
            for sx in(1,.98,.96,.94,.92,.9,.88,.85,.82):
                R=fit(sx)
                if R:break
            else:raise SystemExit('타일 넘침 %s'%((i,g),))
            if sx<1:print('가로 좁힘',i,g,sx)
            for (b,t),c,(q,tiles,M) in zip(P,cs,R):
                mw,mh,tw,th,pw,ph,_=mp.info(o,b);ti=tx.tinfo(o,t)
                S=np.zeros((ti[1],ti[3]),np.uint8)
                for z,k in tiles.items():
                    yy,xx=k//tw*32,k%tw*32;S[yy:yy+32,xx:xx+32]=np.frombuffer(z,np.uint8).reshape(32,32)
                v=S.reshape(-1);v=(v[0::2]|v[1::2]<<4).tobytes();o[t+12:t+12+len(v)]=v;o[b+20:b+20+2*mw*mh]=M.tobytes()
                assert (mp.comp(bytes(o),b,t)==q).all()
                if dbg is not None:dbg.append((i,g,c,q))
        out[i]=bytes(o)
    return out
if __name__=='__main__':
    D=[];out=build(D);print(len(out),len(D))
    sel=[(10565,1),(10569,1),(10564,0),(10570,2)] if len(sys.argv)<2 else eval(sys.argv[1]);im=np.zeros((1700,1560),np.uint8);y=0
    for k in sel:
        R=[(c,q) for i,g,c,q in D if (i,g)==k];h=max(q.shape[0] for _,q in R)
        for j,(c,q) in enumerate(R):
            r=min(q.shape[0],1700-y)
            if r>0:im[y:y+r,j*520:j*520+min(512,q.shape[1])]=q[:r,:512]*17
        y+=h+6
    Image.fromarray(im[:y]).save('out/a.png')
