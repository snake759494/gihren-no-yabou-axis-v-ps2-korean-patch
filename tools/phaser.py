"""페이즈 로고(ELF 0x146f90 의 SD0) 4종. blob() -> 원래 자리에 들어갈 새 SD0 바이트"""
import sys,os,struct;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import numpy as np,iso,sd0,tx,pset,tutr
A=0x146f90;N=0x661c;T=['전략 페이즈','행동 설정 페이즈','공격 실행 페이즈','적 사고 페이즈']
def new():
    e=iso.get('SLPS_259.14');o=bytes(sd0.dec(e[A:A+N]));b=dict(pset.allp(o))[(0,)];D=pset.parse(o,b);ch={}
    for j,t in enumerate(T):
        raw=bytearray(D['tex'][j][0][2]);P,a,ti=pset.img(o,D,j);w,h,bpp,st=ti;L=P.astype(int).sum(1);bg=a[0,0] if (a==a[0,0]).sum()>50 else np.bincount(a.ravel()).argmax()
        ys,xs=np.where(a!=bg);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
        ink=(y1-y0)*.9;C=tutr.big(t,'HE',ink,(x1-x0),.7);H,W=C.shape;C=np.pad(C,((0,h-H),(0,0)));C=np.roll(C,round((y0+y1-H)/2),0);X=np.zeros((h,w));X[:,x1-W:x1]=C[:,:W]
        q=np.full((h,w),bg,np.uint8);use=np.unique(a)
        for y in range(h):   # 줄마다 원본의 가장 밝은 색 = 세로 명암
            r=[a[z][a[z]!=bg] for z in range(max(0,y-1),min(h,y+2))];r=np.concatenate(r)
            top=np.percentile(L[r],85) if len(r)>6 else L[use].max()*.8
            lv=X[y]*top;k=np.array([use[np.abs(L[use]-v).argmin()] for v in lv]);q[y]=np.where(X[y]<.04,bg,k)
        n=np.zeros((h,st),np.uint8);n[:,:w]=q;ch_=(n[:,::2]|n[:,1::2]<<4).tobytes() if bpp==4 else n.tobytes();raw[12:12+len(ch_)]=ch_;ch[j]=bytes(raw)
    r=pset.rebuild(o,b,ch);return o,b,r
def blob():
    o,b,r=new();x=pset.mrgset(o,0,len(o),{(0,):r});z=sd0.enc(x);assert bytes(sd0.dec(z))==bytes(x) and len(z)<=N,(len(z),N);return bytes(z)+bytes(N-len(z)),len(z)
if __name__=='__main__':
    from PIL import Image
    z,n=blob();print(n,N);e=iso.get('SLPS_259.14');W=Image.new('RGB',(640,400));y=0
    for s in(e[A:A+N],z):
        o=bytes(sd0.dec(s));b=dict(pset.allp(o))[(0,)];D=pset.parse(o,b)
        for j in range(4):P,a,t=pset.img(o,D,j);W.paste(Image.fromarray(P[a]),(0 if s is not z else 320,j*50))
    W.resize((1280,800)).crop((0,0,1280,420)).save('out/a.png')
