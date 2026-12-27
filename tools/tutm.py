"""튜토리얼 쪽(9958~9973) 안 작은 화면 그림의 글자. shots(i,n,rgb) -> 새 rgb (그림 자리 (12,128) 기준 좌표)"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import numpy as np,kr
from PIL import Image,ImageDraw
SS=4
def lab(a,box,t,al='l',sz=10,font='Bd',gapw=None,x=None,keep=False,col=None,fl=False):
    """box 안을 줄마다 양끝 배경색으로 채우고 글자를 새로 씀"""
    x0,y0,x1,y1=box;s=a[y0:y1,x0:x1];L=s.sum(2);k=max(3,int(L.size*.02));c=s.reshape(-1,3)[np.argsort(L.ravel())[-k:]].mean(0) if col is None else np.array(col,float)
    if not keep:
        l=np.median(s[:,:2],1);r=np.median(s[:,-2:],1);w=np.linspace(0,1,x1-x0)[None,:,None];near=(np.abs(l-r).max(1)<26)[:,None,None];s[:]=l[:,None] if fl else np.where(near,r[:,None],l[:,None]*(1-w)+r[:,None]*w)
    hi=np.median(s.sum(2))>230;F=kr.font(font,int(sz*SS));W=x1-x0;H=y1-y0
    def one(t,w=None):
        b=F.getbbox(t);im=Image.new('L',(int(F.getlength(t))+4*SS,int(sz*2*SS)));ImageDraw.Draw(im).text((SS,sz*.35*SS),t,255,font=F,stroke_width=0 if hi else 1);bb=im.getbbox();im=im.crop((bb[0],0,bb[2],im.height))
        n=round(im.width/SS);n=min(n,w or 9999);return np.asarray(im.resize((n,im.height//SS),Image.LANCZOS))/255.
    # 세로 기준: '가' 의 잉크 가운데
    g=one('개');ys=np.where(g.max(1)>.3)[0];cy=(ys[0]+ys[-1]+1)/2;top=round((y0+y1)/2-cy)
    if gapw:p=[(one(t[0]),x0 if x is None else x),(one(t[1]),None)];p[1]=(p[1][0],(x0 if x is None else x)+gapw-p[1][0].shape[1])
    else:
        C=one(t,W-2);p=[(C,{'l':x0+2,'c':x0+(W-C.shape[1])//2,'r':x1-2-C.shape[1]}[al] if x is None else x)]
    if hi:   # 밝은 줄: 글자 둘레를 어둡게
        for C,px in p:
            M=np.zeros(a.shape[:2]);h,w=C.shape;M[top:top+h,px:px+w]=C
            from scipy.ndimage import maximum_filter
            E=np.clip(maximum_filter(M,size=3)*1.1,0,1);E[:y0]=0;E[y1:]=0;E[:,:x0]=0;E[:,x1:]=0;a*=1-E[...,None]*.72
        c=np.maximum(c,[124,124,124])
    for C,px in p:
        h,w=C.shape
        for y in range(h):
            if y0-1<=top+y<y1+1:
                d=a[top+y,px:px+w];m=np.clip(C[y,:d.shape[0]],0,1)[:,None]**.85;d[:]=d*(1-m)+c*m
M1=['정보','군사','개발','특별','시스템','종료'];M2=['부대','이동','발사','돌입','생산','개조','보충','폐기','MAP']
YA=[41,57,73,89,105,121,138,154,170];YB=[37,54,71,88,105,121]
def menu(a,L,Y,hi,dx=0,sz=10.5):
    for k,(t,y) in enumerate(zip(L,Y)):
        h=8 if k==hi else 0;x=22+dx+h
        if len(t)==2:lab(a,(x-1,y-6,x+30,y+7),t,sz=sz,gapw=27,x=x,fl=True)
        else:lab(a,(x-(5 if t=='시스템' else 1),y-6,x+32,y+7),t,'c',sz,fl=True)
PR='커맨드를 선택해 주십시오 【START 버튼→HELP】'
R=['연설','임시 자금 징수','임시 자원 징수','자원 매각']
def funds(a,B=False):
    q=(69,206,93,220) if B else (76,202,98,216);lab(a,q,'자금','c',10);q=(193,206,218,220) if B else (195,202,218,216);lab(a,q,'자원','c',10)
def mapA(a,L=M1,hi=0):lab(a,(27,14,264,28),PR,sz=11);menu(a,L,YA,hi);funds(a)
OFF={9968:-1,9970:-2,9971:-2,9972:-2}
def plan(a,names,B=True):
    if B:lab(a,(17,10,200,24),'특별 플랜을 선택해 주십시오',sz=11);menu(a,M1,YB,3,-10);lab(a,(75,40,146,55),'특별 플랜',sz=12.5,x=78);y0,dy,x=64,13.7,71
    else:lab(a,(26,14,200,28),'특별 플랜을 선택해 주십시오',sz=11);menu(a,M1,YA,3);lab(a,(81,43,150,56),'특별 플랜',sz=12.5,x=84);y0,dy,x=66,13.2,77
    for k,t in enumerate(names+R):y=round(y0+dy*k);lab(a,(x,y-5,x+130,y+6),t,sz=10.5)
    funds(a,B)
def shifted(a,n,b,f):
    q=np.roll(a,-f,0);plan(q,n,b);a[:]=np.roll(q,f,0)
def force(a):
    lab(a,(35,29,130,46),'지온 공국',sz=15);lab(a,(222,32,272,44),'사이드 3','c',10)
    lab(a,(19,53,56,66),'수입',sz=12.5);lab(a,(19,74,56,87),'생산',sz=12.5)
    for t,y in(('기초 기술 LV',103),('MS 기술 LV',121),('MA 기술 LV',139),('적성 기술 LV',157)):lab(a,(19,y-6,94,y+8),t,sz=12.5)
    for t,y in(('특별 에리어 수',60),('제압 에리어 수',78),('부대 수',99)):lab(a,(164,y-6,246,y+8),t,sz=12.5)
    for t,x,y in(('차량',164,139),('항공',240,139),('항주',164,157),('함선',240,157)):lab(a,(x,y-6,x+30,y+8),t,sz=12.5)
def dev(a):
    for k,(t,y) in enumerate(zip(M1,(19,39,61,81,102,123))):
        x=13+(10 if k==2 else 0)
        if len(t)==2:lab(a,(x-2,y-7,x+38,y+9),t,sz=14,gapw=36,x=x,fl=True)
        else:lab(a,(x-5,y-7,x+43,y+9),t,'c',14,fl=True)
    for k,(t,y) in enumerate((('기초 연구 예산 투입',30),('MS 연구 예산 투입',50),('MA 연구 예산 투입',71),('신병기 개발',92))):lab(a,(84,y-7,209,y+8),t,'c',13.5)
    lab(a,(89,121,180,137),'개발부 능력',sz=15)
    for t,y in(('기초 기술 LV',151),('MS 기술 LV',168),('MA 기술 LV',186),('적성 기술 LV',203)):lab(a,(84,y-6,160,y+8),t,sz=12.5)
def area(a):
    mapA(a,M2,5);lab(a,(93,44,160,57),'P-아메리카',sz=10)
    for t,y in(('수입',66),('생산',80),('부대 수',95)):lab(a,(75,y-5,110,y+7),t,sz=10.5)
def ter(a,t):lab(a,(223,178,264,191),t,sz=9.5)
def special(a):
    lab(a,(128,12,200,26),'기렌 자비','c',10.5,'HE');lab(a,(227,9,318,24),'세력을 선택해 주십시오',sz=11.5)
    from scipy.ndimage import binary_dilation,gaussian_filter
    m=np.zeros(a.shape[:2],bool);R=(slice(150,184),slice(90,242));m[R]=(a[R].min(2)>62)&(a[R].max(2)-a[R].min(2)<40);m[:168,101:225]=False
    m=binary_dilation(m,iterations=2);m[:168,101:225]=False;m[:169,100:226]=False;w=(~m).astype(float);w[:169,100:226]=0;q=a.copy()
    for g in(1,2,4,8):
        d=gaussian_filter(w,g);n=np.stack([gaussian_filter(q[...,c]*w,g) for c in range(3)],2);ok=m&(d>.03);q[ok]=(n/np.maximum(d,1e-6)[...,None])[ok];w=np.maximum(w,ok);m&=~ok
    a[:]=q;t=a[:169].copy();lab(a,(100,157,230,182),'지온 공국 편','c',21,'HE',keep=True,col=(125,125,125));a[:169]=t
P={(9960,1):(['V 작전'],0),(9961,0):(['베이징 공략 작전'],1),(9962,1):(['제1차 강하 작전'],1),(9963,0):(['제2차 강하 작전'],1),(9964,1):(['사이드 2 해방 작전'],1),(9965,0):(['신형 건담 개발 계획'],1),(9966,0):(['자브로 공략 작전'],1),(9967,1):(['사이드 4 진압 작전','사이드 1 진압 작전'],1),(9968,0):(['신형 건담 개발 계획'],1),(9970,0):(['아 바오아 쿠 섬멸 작전'],1),(9971,0):(['솔로몬 공략 작전'],1),(9972,0):(['지구 강하 작전'],1)}
F={(9958,0):lambda a:ter(a,'평지'),(9958,1):lambda a:ter(a,'평지'),(9959,0):lambda a:ter(a,'산악'),(9973,0):special}
for k in((9960,0),(9962,0),(9964,0),(9967,0),(9969,0)):F[k]=mapA
for k in((9960,2),(9963,1),(9965,1),(9968,1),(9970,1)):F[k]=dev
for k in((9960,3),(9962,2),(9964,2),(9967,2),(9969,1)):F[k]=force
for k in((9961,1),(9963,2),(9965,2),(9968,2),(9970,2)):F[k]=area
for k,(n,b) in P.items():F[k]=lambda a,n=n,b=b,f=OFF.get(k[0],0):shifted(a,n,b,f)
def fix(p,P3,i,n):
    """p=색 번호 640x448, P3=팔레트 RGB. 작은 그림 부분만 바꿔 돌려줌"""
    q=p[128:372,12:338];a=P3[q].astype(float);b=a.copy();F[(i,n)](b);ch=np.abs(a-b).max(2)>.5;v=b[ch];D=((v[:,None]-P3[None].astype(float))**2).sum(2);r=q.copy();r[ch]=D.argmin(1);p=p.copy();p[128:372,12:338]=r;return p
if __name__=='__main__':
    import mkd,sd0,tx,hashlib
    L=[];S=set();sel=sys.argv[1:]
    for i in range(9958,9974):
        o=sd0.dec(mkd.get(i))
        for n,z in enumerate(tx.imgs(o)):
            P3=tx.pal(o,z[3])[:,:3];p=tx.pix(o,z[1],z[2]);h=hashlib.md5(P3[p[128:372,12:338]].tobytes()).hexdigest()
            if h in S or sel and f'{i}.{n}' not in sel:continue
            S.add(h);L.append(Image.fromarray(P3[fix(p,P3,i,n)][128:372,12:338]).point(lambda v:min(255,v*2)))
    k,c=(3,2) if sel else (1,5);W=Image.new('RGB',(c*330*k,-(-len(L)//c)*248*k))
    for j,m in enumerate(L):W.paste(m.resize((326*k,244*k),0),(j%c*330*k,j//c*248*k))
    W.save('out/a.png')
