"""UI 스프라이트 글자 다시 그리기. build(f) -> {파일번호: 새 압축해제 바이트}"""
import sys,os,re,struct;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import numpy as np,mkd,sd0,tx,pset,render,kr
from scipy.ndimage import binary_dilation as dil,maximum_filter
from PIL import Image
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','trans')
def table():
    R={};g=None
    for l in open(f'{T}/ui.txt',encoding='utf8'):
        l=l.rstrip('\n')
        if l[:1]=='#':
            f,_,s=l[1:].partition(':');g=(int(f),(int(s),) if s else ());R[g]={}
        elif l:
            n,_,t=l.partition(' ')
            for k,x in enumerate(t.split('|')):R[g][int(n)+k]=x
    return R
def msgs():
    R={};k=None
    for l in open(f'{T}/msg.txt',encoding='utf8'):
        l=l.rstrip('\n');m=re.match(r'@(\d+)(?:=(\d+)/2)?$',l)
        if m:
            k=int(m[1]);R[k]=[]
            if m[2]:R[k]=[x.replace('슬롯 1','슬롯 2') for x in R[int(m[2])]]
        else:R[k].append(l)
    return R
# 글꼴, 정렬, 팔레트 묶음, 잉크높이 비율
G={(130,(3,)):('HB','c',[0,4,5],.95),(10501,(0,)):('Eb','sh',[11,14,15],.95),(1099,()):('Bd','btn',[0,1,2,4,5,6,7],.95),(1100,()):('Bd','c',range(1,16),.95),(3403,()):('Eb','c',range(1,15),.95),(3482,(0,)):('HE','c',None,.98),(9957,(3,)):('HE','l',None,.98),
 (1102,()):('Bd','m',None,.95),(3498,(0,)):('Eb','l',None,.95),(3498,(1,)):('Bd','frag',None,.95),(9974,()):('Eb','c',None,.95),(10250,(3,)):('Eb','pn',[3,4],.95),(1081,()):('Bd','l0',None,.93),(1098,(0,)):('HB','c',None,.95),(1098,(1,)):('HB','l',None,.95),(1682,(0,)):('Bd','l',None,.95)}
def feat(a,V):
    e=np.concatenate([a[0],a[-1],a[:,0],a[:,-1]]);bg=np.bincount(e).argmax();M=a!=bg
    if not M.any():return None
    c=np.bincount(a[M],minlength=16);lum=V.sum(1);core=max([k for k in range(16) if c[k]>=.04*c.sum()],key=lambda k:abs(lum[k]-lum[bg]))
    ring=M&dil(~M,np.ones((3,3)),border_value=0);rc=np.bincount(a[ring],minlength=16);ok=rc.argmax();d=V[core]-V[bg];pr=((V-V[bg])@d)/max(1e-9,d@d)
    out=ok if rc[ok]>.36*rc.sum() and pr[ok]<.8 else None
    B=pr[a]>(.5 if out is None else (1+pr[out])/2);ys,xs=np.where(B);yy,xx=np.where(M)
    return dict(bg=bg,core=core,out=out,body=(xs.min(),ys.min(),xs.max()+1,ys.max()+1),ink=(xx.min(),yy.min(),xx.max()+1,yy.max()+1),share=rc[ok]/rc.sum())
def paint(a,V,F,parts,r,sh=False):
    """parts=[(농도 배열,x,y)] → 색 번호"""
    h,w=a.shape;A=np.zeros((h,w))
    for C,x,y in parts:render.put(A,C,x,y)
    A=np.clip(A,0,1)**.85;b,c,o=V[F['bg']],V[F['core']],F['out'];t=np.repeat(b[None],h*w,0).reshape(h,w,-1)
    if o is not None:
        O=np.clip(np.maximum(render.shift(A,1,1),render.shift(A,2,2))*1.4,0,1)[...,None] if sh else np.clip(maximum_filter(A,footprint=np.ones((3,3)) if r<2 else np.array([[0,1,1,1,0]]+[[1]*5]*3+[[0,1,1,1,0]]))*1.6,0,1)[...,None];t=t*(1-O)+V[o]*O
    A=A[...,None];t=t*(1-A)+c*A
    use=sorted(set(F.get('use',np.unique(a)))|{F['bg']});D=((t[:,:,None]-V[use][None,None])**2).sum(3);q=np.array(use)[D.argmin(2)].astype(np.uint8)
    q[(A[...,0]<.02)&((O[...,0]<.02) if o is not None else True)]=F['bg'];return q
def vecs(o,D,ps):
    L=[]
    for k in (ps if ps is not None else range(len(D['pal']))):
        P=tx.pal(o,D['pal'][k]).astype(float)
        if len(P)==16 or ps is not None and len(P)>16:L.append(P[:16,:3])
    return np.hstack(L)
def one(a,V,t,font,al,k,F=None):
    if al=='pn':
        q=a.copy();R=(slice(17,44),slice(8,254));s=a[R].copy();bg=np.bincount(s.ravel()).argmax();s=np.pad(s,1,constant_values=bg);F=feat(s,V);L=V.sum(1);c=np.bincount(s.ravel(),minlength=16);F['out']=max((k for k in range(16) if L[k]<L[bg]*.8),key=lambda k:c[k],default=None)
        s2,_=one(np.where(s==bg,s,s),V,t,'Bd','sh',.95,F);q[R]=s2[1:-1,1:-1];return q,None
    if F is None and al=='frag':
        global FR
        F=feat(a,V)
        if t=='MC 기술':FR=F['core'],F['out']
        F['core'],F['out']=FR;F['use']=range(16)
    F=F or feat(a,V)
    if al=='sh' and F['out'] is None:
        L=V.sum(1);c=np.bincount(a.ravel(),minlength=16);F['out']=max((k for k in range(16) if k!=F['bg'] and L[k]<L[F['core']]*.45),key=lambda k:c[k],default=None)
    x0,y0,x1,y1=F['body'];X0,Y0,X1,Y1=F['ink'];r=max(0,min(3,y0-Y0)) if F['out'] is not None else 0;h,w=a.shape
    if F['out'] is not None and r==0:r=1
    if al=='frag':r=1
    ih=(y1-y0)*k;m=r+1
    if al=='frag':ih=18.5;y0,y1=(1,22) if h>=22 else (0,21)
    if al=='btn':ih=18.5;y0,y1=3,23   # 단추 글자는 모두 같은 높이
    if font=='HE' and h==30:ih=17.5;y0,y1=5,25
    if font=='HE' and h in(19,21):ih=16.5
    if font=='HB' and h==22:ih=17;y0,y1=1,21
    if al in('l0','l') and h==23:ih=18.5;y0,y1=3,22
    if al=='c2':ih=min(17.5,h-3);y0,y1=0,h
    mw=w-2*m if al!='l0' else w-13-m
    C,iy=render.cov(t,font,ih,mw);y=round((y0+y1)/2-ih/2-iy);sp=''
    W=C.shape[1];sh=al=='sh'
    if al=='frag' and render.cov(t,font,ih)[0].shape[1]>mw*1.18:   # 자리보다 긴 조각은 그림 폭을 늘림
        C=render.cov(t,font,ih)[0];W=C.shape[1];w=(W+2*m+3)//4*4;a=np.full((h,w),F['bg'],np.uint8);a[:,:0]=0;a[0,:16]=0;F=dict(F,use=range(16))
    if al=='btn' and len(t)==2 and W+6<x1-x0<80 and '가'<=t[0]:   # 두 글자 단추: 원본처럼 양끝 맞춤
        p=[render.cov(z,font,ih)[0] for z in t];return paint(a,V,F,[(p[0],x0,y),(p[1],x1-p[1].shape[1],y)],r),None
    if al=='btn':x=(x1-W) if x0>w-x1+3 and w<=70 else (x0+x1-W)//2;x=min(max(x,m),w-m-W)
    elif al=='l0':x=13
    elif al in('l','frag'):x=m
    elif al=='b':x=x0
    else:x=round((x0+x1-W)/2)
    x=max(m if al!='l0' else 13,min(x,w-m-W))
    return paint(a,V,F,[(C,x,y)],r,sh),(min(w,x+W+r+(9 if t[-1:]=='1' else 4)) if al=='frag' else None)
SEG={39:('자금','자원','으로 보충합니다'),41:('자원','을 회수할 수 있습니다'),51:('','턴 후에 개발이 끝납니다'),52:('개발 기간을','턴으로 단축합니다'),55:('이동할 곳을 설정했습니다【도착까지','T】'),80:('자금','자원','으로 개조합니다')}
def seg(n,a,V):
    F=feat(a,V);f='Bd';ih=18.5;P=[];h,w=a.shape
    def d(t,x,right=False,mx=None):
        C,iy=render.cov(t,f,ih,mx);P.append((C,x-C.shape[1] if right else x,round(12.5-ih/2-iy)))
    keep=[]  # 원본 괄호 그대로 둘 가로 구간
    if n in(39,80):
        g=[(57,182),(242,367)] if n==39 else [(52,178),(233,359)]
        s=SEG[n];d(s[0],g[0][0]-9,True);d(s[1],g[1][0]-9,True);d(s[2],g[1][1]+9,mx=w-3-g[1][1]-9);keep=[(g[0][0]-6,g[0][0]+1),(g[0][1],g[0][1]+7),(g[1][0]-6,g[1][0]+1),(g[1][1],g[1][1]+7)]
    if n==41:d('자원',57,True);d('을 회수할 수 있습니다',205,mx=w-3-205);keep=[(61,68),(195,202)]
    if n==51:d('턴 후에 개발이 끝납니다',90,mx=w-93);keep=[(26,33),(78,85)]
    if n==52:d('개발 기간을',129,True,115);d('턴으로 단축합니다',198,mx=w-201);keep=[(133,140),(186,193)]
    if n==55:d('이동할 곳을 설정했습니다 【도착까지',331,True,317);d('T】',381,mx=w-384)
    q=paint(a,V,F,P,0)
    for x,y in keep:q[:,x:y]=a[:,x:y]
    return q
def multi(a,V,L,font,k=.95,al='c',c0=None):
    """여러 줄 가운데 정렬. 원본 글자 줄의 위치에 맞춤"""
    F=feat(a,V);h,w=a.shape;M=a!=F['bg'];n=[l for l in L];R=2;pit=28;gap=10;ih=17
    tot=sum(pit if l else gap for l in L)-(pit-21)
    s=min(1,(h-2)/tot) if tot>h-2 else 1;P=[];y=max(0,(h-tot*s)/2)+10.5
    for l in L:
        if not l:y+=gap*s;continue
        C,iy=render.cov(l,font,ih,w-6);P.append((C,round((w-C.shape[1])/2) if al=='c' else 3,round(y-ih/2-iy)));y+=pit*s
    return paint(a,V,F,P,2)
LB={8,9,10,11,12,108,134,141,142,143,144,145,158,159,172,174,175,176,177}
def sym(a,V,s):
    """단추 기호는 원본 그대로 두고 뒤 글자만 바꿈"""
    h,w=a.shape;F=feat(a,V);c=27 if s[0]=='△' else 19;x=c+1;ih=12.6 if h<18 else 16;C,iy=render.cov(s[1:],'HB',ih,w-x-2);n=paint(a,V,F,[(C,x,round((h-ih)/2-iy))],1);q=a.copy();q[:,c-1:]=n[:,c-1:];return q
def lst(j,a,V,s):
    """목록·전투 화면(1102)"""
    h,w=a.shape
    if j==24:
        F=feat(a,V);P=[]
        for k,t in enumerate(s.split('/')):C,iy=render.cov(t,'Bd',18,w-3);P.append((C,round((w-C.shape[1])/2),round(23.6*k+10-9-iy)))
        return paint(a,V,F,P,1),None
    if j==31:
        F=feat(a,V);P=[]
        for k,t in enumerate(s):C,iy=render.cov(t,'Bd',18,19);P.append((C,round(w/8*(k+.5)-C.shape[1]/2),round(h/2-9-iy)))
        return paint(a,V,F,P,1),None
    if j==201:
        F=feat(a,V);C,iy=render.cov('외','Bd',16.5,20);D,jy=render.cov('명','Bd',16.5,20);q=a.copy();n=paint(a,V,F,[(C,14,round(h/2-8.2-iy)),(D,w-D.shape[1]-1,round(h/2-8.2-jy))],1);q[:,13:]=n[:,13:];return q,None
    if j==174:
        q,_=one(a[:,:130],V,s,'Bd','b',.95);r=a.copy();r[:,:130]=q;return r,None
    if j==203:
        r=a.copy();q,_=one(a[:,16:],V,s[1:],'Bd','c',.95);r[:,16:]=q;return r,None
    if j in(200,202):return one(a,V,s,'HE','sh',.95)
    return one(a,V,s,'Bd','b' if j in LB else 'c2',.95)
def pk(z,ti):
    z=z.reshape(-1);return z.astype(np.uint8).tobytes() if ti[2]==8 else (z[0::2]|z[1::2]<<4).tobytes()
def build(prev=None):

    out={};tb=table();S=[]
    def do(f,items):
        o=sd0.dec(mkd.get(f));A=dict(pset.allp(o));ch={}
        for p,b,fn in items(o,A):
            D=pset.parse(o,b);new={};nw={}
            for j,g in fn(D).items():
                t=D['tex'][j][0][2];ti=tx.tinfo(t,0);a=tx.pix(t+bytes(64),0,ti);q,w=g(a)
                st=ti[3]
                if q.shape[1]>ti[0]:
                    z=pk(q,ti);new[j]=b'TX\0\0'+struct.pack('<IHH',12+len(z),q.shape[1],ti[1])+z;nw[j]=w
                    if prev is not None:prev.append((f,p,j,np.pad(a,((0,0),(0,q.shape[1]-ti[0]))),q,w,D,o))
                    continue
                if w and w!=ti[0]:     # 게임은 스프라이트 폭으로 줄 간격을 셈하므로 그림 폭도 같게
                    c=-(-w//4)*4;z=np.zeros((ti[1],c),np.uint8);z[:,:min(c,ti[0])]=q[:,:min(c,ti[0])];z=pk(z,ti);new[j]=b'TX\0\0'+struct.pack('<IHH',12+len(z),w,ti[1])+z;nw[j]=w
                    if prev is not None:prev.append((f,p,j,a,q,w,D,o))
                    continue
                z=np.zeros((ti[1],st),np.uint8);z[:,:ti[0]]=q;new[j]=t[:12]+pk(z,ti)
                assert len(new[j])<=len(t);new[j]+=t[len(new[j]):]
                if w:nw[j]=w
                if prev is not None:prev.append((f,p,j,a,q,w,D,o))
            ch[p]=pset.rebuild(o,b,new,nw)
        r=ch[()] if () in ch else pset.mrgset(o,0,len(o),ch);out[f]=r
    for (f,p),t in tb.items():
        if f==1081:
            def items(o,A,t=t):
                for n in range(94):
                    if n==23:continue
                    b=A[(n,)]
                    def fn(D,n=n):
                        V=vecs(o,D,None)
                        if n in SEG:return {0:lambda a:(seg(n,a,V),None)}
                        return {0:lambda a:one(a,V,t[n],'Bd','l0',.93)}
                    yield (n,),b,fn
            do(f,items);continue
        if f==3498 and p==(1,):continue
        def items(o,A,f=f,t=t,p=p):
            for q in([p] if f!=3498 else [(0,),(1,)]):
                def fn(D,q=q):
                    font,al,ps,k=G[f,q];V=vecs(o,D,ps);R={j:(lambda a,s=s:one(a,V,s,font,al,k)) for j,s in tb[f,q].items()}
                    if f==1102:R={j:(lambda a,j=j,s=s:lst(j,a,V,s)) for j,s in tb[f,q].items()}
                    if f==3403:R[7]=lambda a:(panel(a,V),None);R[13]=lambda a:(keys(a,V),None)
                    return R
                yield q,A[q],fn
        do(f,items)
    def items(o,A):
        m=msgs()
        def f0(D):V=vecs(o,D,None);return {j:(lambda a,L=L:(multi(a,V,L,'HB'),None)) for j,L in m.items()}
        def f1(D):V=vecs(o,D,[0]);return {j:(lambda a,s=s:(sym(a,V,s),None)) for j,s in enumerate(['○예','×아니요','×뒤로','○계속','△시스템 데이터 설명','○종료','○진행'])}
        yield (0,),A[(0,)],f0
        yield (1,),A[(1,)],f1
    do(1098,items)
    def items(o,A):
        def f0(D):
            V=vecs(o,D,None);return {j:(lambda a,s=s:(rows(a,V,[s,'×종료']),None)) for j,s in enumerate(['○개발 예산 투입','○추가 예산 투입','○다음 보기'])}
        def f1(D):
            L=['적군에게서 입수한 개발 설계도를 바탕으로 병기를 개발한다. 적성 기술을 사용해 개발하므로 개발 기간이 길어질 것으로 예상된다.','적군에게서 입수한 개발 설계도를 바탕으로 한 병기 개발에 성공했다.\n적 병기이므로 운용 목적과 성능은 미지수다.','병기 개발 중.\n개발 예산을 추가로 투입하면 개발 기간을 【약 절반】으로 단축할 수 있다.','병기 개발 중.\n예산을 더 투입해도 개발 기간을 단축할 수 없다.','미지의 적성 기술이 쓰여서 이 병기는 개발할 수 없다.','첩보부가 적군의 개발 설계도 입수에 성공했다.\n적 병기이므로 운용 목적과 성능은 미지수다.']
            return {j:(lambda a,s=s:(render.body(s,a.shape[1],a.shape[0]),None)) for j,s in enumerate(L)}
        yield (0,),A[(0,)],f0
        yield (1,),A[(1,)],f1
    do(1682,items)
    return out
def rows(a,V,L):
    F=feat(a,V);P=[]
    for r,s in enumerate(L):
        C,iy=render.cov(s,'Bd',18,a.shape[1]-4);P.append((C,2,round((12 if r==0 else 44)-9-iy)))
    return paint(a,V,F,P,1)
def keys(a,V):
    q=a.copy();s=a[:,55:].copy();F=feat(s,V);P=[]
    for r,t in enumerate(('결정','뒤로','표시 전환')):C,iy=render.cov(t,'Bd',18,84);P.append((C,1,round((12,44,76)[r]-9-iy)))
    q[:,55:]=paint(s,V,F,P,1);return q
def panel(a,V):
    q=a.copy();L=V.sum(1)
    for y0,t in((31,'부대 수'),(58,'사관 수')):
        s=a[y0+1:y0+24,9:90];bg=np.bincount(s.ravel()).argmax();u=np.where(s!=bg);F=feat(np.pad(s,1,constant_values=bg),V);F['out']=None
        C,iy=render.cov(t,'Bd',18,78);q[y0+1:y0+24,9:90]=paint(s,V,F,[(C,2,round(11.5-9-iy))],0)
    return q
if __name__=='__main__':
    import pickle,time;pv=[];t=time.time();out=build(pv);print({k:(len(v),len(sd0.dec(mkd.get(k)))) for k,v in out.items()},round(time.time()-t,1))
    pickle.dump(out,open('out/ui.pkl','wb'))
    def sheet(fn,sel,W,H,pi=None,z=1):
        im=Image.new('RGB',(W,H),(90,0,90));x=y=rh=0
        for f,p,j,a,q,w,D,o in pv:
            if not sel(f,p,j):continue
            P=tx.pal(o,D['pal'][pi[f] if pi and f in pi else 0])[:,:3].astype(int);P=np.vstack([P,np.zeros((256-len(P),3),int)]);g=np.vstack([P[a],np.full((2,a.shape[1],3),60),P[q]]);g=np.minimum(g*2,255).astype('uint8')
            if w:g[-3:,w-1]=(255,0,0)
            g=Image.fromarray(g).resize((g.shape[1]*z,g.shape[0]*z),0)
            if x+g.width>W:x=0;y+=rh+5;rh=0
            if y+g.height>H:break
            im.paste(g,(x,y));x+=g.width+5;rh=max(rh,g.height)
        im.crop((0,0,W,min(H,y+rh+3))).save(fn)
    sheet('out/a.png',lambda f,p,j:f==1099 or f==1100,1500,1500,{1100:5})
    for n in(0,39,46,28,5,26):sheet('out/q%d.png'%n,lambda f,p,j:f==1102,1300,900,{1102:n})
    sheet('out/b.png',lambda f,p,j:f in(3403,3482,9957,9974,10250,1682,130,10501),1500,1600,{3403:5,10250:3,10501:11})
    sheet('out/c.png',lambda f,p,j:f in(3498,),1300,1400)
    sheet('out/d.png',lambda f,p,j:f in(1081,),1300,2000)
    sheet('out/e.png',lambda f,p,j:f in(1098,),1500,2000)
