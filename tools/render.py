"""글자 그리기: 본문 격자 / 금색 이름 → 팔레트 번호 배열"""
import sys,os,re,functools,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import kr
from PIL import Image,ImageDraw
SS=4
def _split(t):  # 로마숫자·그리스 글자는 그대로 두 글꼴 공용
    return t
def cov(t,f,ink,maxw=None,mins=0,sx=1.0,sp=0):
    bw=1 if f=='HE' else 0
    """잉크 높이 ink(px)로 그린 농도 배열(높이는 위아래 여백 포함), 기준 위치 -> (배열, 잉크위)"""
    s=max(8,round(ink*SS/_ih(f)));F=kr.font(f,s)
    w=sum(F.getlength(c)+sp*SS for c in t) if sp else F.getlength(t)
    im=Image.new('L',(int(w)+8*SS,int(s*1.5)));d=ImageDraw.Draw(im);x=2*SS
    if sp:
        for c in t:d.text((x,0),c,255,font=F);x+=F.getlength(c)+sp*SS
    else:d.text((x,0),t,255,font=F,stroke_width=bw)
    bb=im.getbbox()
    if not bb:return np.zeros((1,1)),0
    y0,y1=_iy(f,s);h=im.height//SS
    im=im.crop((bb[0],0,bb[2],im.height));W=im.width/SS*sx
    if maxw and W>maxw:W=maxw
    W=max(1,round(W));k=im.resize((W,h),Image.BOX if W<=im.width/SS*1.01 else Image.LANCZOS,box=(0,0,im.width,h*SS))
    return np.asarray(k).astype(float)/255,y0/SS
@functools.lru_cache(None)
def _iy(f,s):
    im=Image.new('L',(s*3,s*2));ImageDraw.Draw(im).text((0,0),'한글',255,font=kr.font(f,s));b=im.getbbox();return b[1],b[3]
@functools.lru_cache(None)
def _ih(f):
    a,b=_iy(f,200);return (b-a)/200
def put(A,C,x,y):
    h,w=A.shape;ch,cw=C.shape;x0,y0=max(0,x),max(0,y);x1,y1=min(w,x+cw),min(h,y+ch)
    if x1>x0 and y1>y0:A[y0:y1,x0:x1]=np.maximum(A[y0:y1,x0:x1],C[y0-y:y1-y,x0-x:x1-x])
def join(s):
    """글자 인식이 문장 중간에 넣은 줄바꿈 제거"""
    L=s.split('\n');o=[L[0]]
    for l in L[1:]:
        p=o[-1].rstrip()
        if p and l and not re.search(r'[.!?…」】)』"~]$',p) and len(p)>8:o[-1]=p+' '+l.lstrip()
        else:o.append(l)
    return '\n'.join(o)
def body(t,w,h,top=15,cell=22,font='Bd',size=21,center=False):
    """본문 격자 그림(투명 0, 농도 1~top)"""
    A=np.zeros((h,w));rows=h//cell;t=join(t)
    if t[:3]=='CV:' and rows==1:     # 성우 칸: 원본처럼 CV를 붙이고 칸에 맞춰 좁힘
        if kr.font(font,size).getlength(t)*.85>w-1:size-=1
        L=[t];c=min(1,(w-3)/kr.font(font,size).getlength(t))
    else:L,c=kr.fit(t,w-1,rows,font,size)
    if not c:
        L=kr.wrap(t,(w-1)/.8,font,size);c=.8
        if len(L)>rows:print('넘침',w,h,t[:40]);L=L[:rows]
    F=kr.font(font,size);a,b=_iy(font,size);dy=round(10.5-(a+b)/2)
    for r,l in enumerate(L):
        if not l:continue
        lw=F.getlength(l);im=Image.new('L',(int(lw)+4,cell+8));ImageDraw.Draw(im).text((1,dy+4),l,255,font=F)
        if c<1:im=im.resize((max(1,round(im.width*c)),im.height),Image.LANCZOS)
        C=np.asarray(im)/255.;put(A[r*cell:(r+1)*cell],C,(w-C.shape[1])//2 if center else 0,-4)
    return np.rint(np.clip(A,0,1)**.8*top).astype(np.uint8)
def quant(A,S,P,main,dark,edge):
    """본체 농도 A, 그림자 농도 S → 팔레트 번호. P: 색표(0번 투명)"""
    P=P[:16,:3].astype(float);use=[k for k in range(1,len(P)) if P[k][2]<P[k][0]+60]  # 파란 색 제외
    m,d,e=(np.array(v,float) for v in(main,dark,edge))
    base=np.where(S[...,None]>.35,d,e);tgt=base*(1-A[...,None])+m*A[...,None]
    D=((tgt[:,:,None,:]-P[use][None,None])**2).sum(3);q=np.array(use)[D.argmin(2)]
    q[(A<.22)&(S<=.35)]=0
    return q.astype(np.uint8)
def shift(A,dx,dy):
    B=np.zeros_like(A);B[dy:,dx:]=A[:A.shape[0]-dy,:A.shape[1]-dx];return B
def gold(parts,w,h,P,x0,x1,align,shadow,gap=9):
    """parts=[(글, 글꼴, 잉크높이, 잉크위 y)] 가로로 이어 그림. x1까지 들어가게 가로로 좁힘"""
    C=[(cov(t,f,ih),y,i) for i,(t,f,ih,y) in enumerate(parts)]
    W=sum(c[0].shape[1] for c,_,_ in C)+gap*(len(C)-1);mw=x1-x0;s=1
    if W>mw:s=(mw-gap*(len(C)-1))/(W-gap*(len(C)-1));C=[(cov(t,f,ih,sx=s),y,i) for i,(t,f,ih,y) in enumerate(parts)];W=sum(c[0].shape[1] for c,_,_ in C)+gap*(len(C)-1)
    A=np.zeros((h,w));x=x0 if align=='l' else x1-W
    for (c,iy),y,_ in C:put(A,c,x,round(y-iy));x+=c.shape[1]+gap
    return finish(A,P,shadow),s
def finish(A,P,shadow):
    pc=P[:16,:3].astype(int);br=[k for k in range(1,len(pc)) if pc[k][0]>=pc[k][2]+20] or list(range(1,len(pc)))
    k=max(br,key=lambda k:pc[k][:2].sum());main=pc[k];lo=min(range(1,len(pc)),key=lambda k:pc[k].sum());dark=pc[lo]
    S=np.zeros_like(A)
    if shadow:
        for d in range(1,max(shadow)+1):S=np.maximum(S,shift(A,min(d,shadow[0]),min(d,shadow[1])))
    return quant(A,S,P,main,dark,dark)
DROP={'지구연방군 사양','티탄즈 사양','그레미군 사양','에우고 사양'}
def name(kind,t,w,h,P,i=0):
    if kind=='plan':return gold([(t,'HE',33,2)],w,h,P,12,416,'l',(2,3))
    if kind=='area':return gold([(t,'HE',30,4)],w,h,P,21,374,'l',(2,3))
    if kind=='char':return gold([(t,'Hv',26,4)],w,h,P,7,222,'l',None)
    b,_,v=t.partition('|')
    if kind=='list':
        if i!=1989:v='/'.join(x for x in v.split('/') if x not in DROP)
        if not v:return gold([(b,'Hv',25,4)],w,h,P,7,212,'l',None)
        A=np.zeros((h,w));r=1
        for t,ih,y in((b,17,3),('['+v+']',12,21)):
            g=1.3 if ih==17 else 1.1;c,iy=cov(t,'Hv' if ih==17 else 'Eb',ih,205,sx=g);put(A,c,7,round(y-iy));r=min(r,205/max(1,cov(t,'Eb',ih)[0].shape[1]))
        return finish(A,P,None),r
    if kind=='dic':
        L=[(b,'Hv',31,3)]+([('['+v+']','Eb',22,12)] if v else [])
        return gold(L,w,h,P,8,490,'r',(3,4),8)
