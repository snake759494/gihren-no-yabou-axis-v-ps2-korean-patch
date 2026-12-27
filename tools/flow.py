"""대사: 칸 띠 + 줄 표. flow(글, 칸 최대폭, 원래 줄 수, 전체 칸) -> (줄목록, 줄마다 칸 수, 가로 배율)"""
import sys,os,re,math;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import numpy as np,kr,render
from PIL import Image,ImageDraw
F,SZ='Bd',21
def words(t):
    t=render.join(t).replace('\n',' ');t=re.sub(r' +',' ',t).strip();return t.split(' ') if t else ['']
def wrap(w,W,n):
    """n줄 이하로 고르게 나눔(문장 끝에서 끊기 우선). 못 나누면 None"""
    N=len(w);g=[[None]*(N+1) for _ in range(N+1)]
    def width(a,b):
        if g[a][b] is None:g[a][b]=kr.tw(' '.join(w[a:b]),F,SZ)
        return g[a][b]
    best=None;tot=width(0,N)
    for L in range(1,n+1):
        if tot>W*L*1.02:continue
        ideal=min(W,max(tot/L,W*.62));C=[(0,())]+[None]*N
        for _ in range(L):
            D=[None]*(N+1)
            for b in range(1,N+1):
                for a in range(b-1,-1,-1):
                    if width(a,b)>W:break
                    if C[a] is None:continue
                    s=width(a,b);c=((ideal-s)/22)**2 if b<N else (max(0,s-ideal)/22)**2+(25 if s<44 and b-a<=1 and L>1 else 0)
                    if b<N and re.search(r'[.!?…~]$',w[b-1]):c-=12
                    elif b<N and re.search(r'[,」】]$',w[b-1]):c-=5
                    c+=C[a][0]
                    if D[b] is None or c<D[b][0]:D[b]=(c,C[a][1]+((a,b),))
            C=D
        if C[N]:
            r=[' '.join(w[a:b]) for a,b in C[N][1]];return r
    return best
def cells(s,sx=1):return max(1,math.ceil((kr.tw(s,F,SZ)*sx-1.5)/22))
def flow(t,mx,n,cap):
    w=words(t)
    for sx in(1,.97,.94,.91,.88,.85,.82,.79,.76):
        r=wrap(w,(mx*22-1)/sx,n)
        if r:
            c=[min(mx,cells(x,sx)) for x in r]
            if sum(c)<=cap:return r,c,sx
    return None
def draw(lines,c,sx,w,h):
    n=sum(c);S=np.zeros((22,max(n*22,22)));x=0;y0,y1=render._iy(F,SZ)
    for s,k in zip(lines,c):
        l=kr.tw(s,F,SZ);im=Image.new('L',(max(1,math.ceil(l)+4),40));d=ImageDraw.Draw(im);d.text((0,11-(y0+y1)/2),s,255,font=F_())
        if sx<1:im=im.resize((max(1,round(im.width*sx)),40),Image.LANCZOS)
        q=np.asarray(im)[:22]/255.;m=min(q.shape[1],k*22);S[:,x:x+m]=q[:,:m];x+=k*22
    A=np.zeros((h,w),np.uint8);q=np.rint(np.clip(S,0,1)**.85*15).astype(np.uint8)
    for j in range(n):r,k=divmod(j,15);A[r*22:r*22+22,k*22:k*22+22]=q[:,j*22:j*22+22]
    return A
def F_():return kr.font(F,SZ)
MX={0:20,1:20,2:20,3:25}
if __name__=='__main__':
    import bodyt,mkd,sd0,tx,linet,random,collections
    P,O=map(int,sys.argv[1:3]);C=collections.Counter();bad=[];D=collections.Counter();ch=[]
    for x in bodyt.S[P::O]:
        if x['i']<3483 or x['c']!=15:continue
        o=sd0.dec(mkd.get(x['i']));f=linet.find(o,x['k'])
        if not f:continue
        m=o[list(tx.walk(o))[0][1]];r=flow(bodyt.BS[x['s']],MX[m],len(f[3]),x['r']*15)
        if not r:bad.append((x['i'],m,f[3],x['r'],bodyt.BS[x['s']]));continue
        C[r[2]]+=1;D[len(r[0])-len(f[3])]+=1;ch.append((m,f[3],r[0],r[1]))
    print(C,D,'실패',len(bad),bad[:4])
    random.seed(P)
    for z in random.sample(ch,6):print(z)
