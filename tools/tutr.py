"""튜토리얼 화면(9958~9973)과 엔딩 편 제목(10785~10802)"""
import sys,os,struct,re;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import tutm,numpy as np,mkd,sd0,tx,kr,logor
from PIL import Image,ImageDraw
H=os.path.dirname(os.path.abspath(__file__));T=os.path.join(H,'..','trans')
def text():
    o={};k=None
    for l in open(T+'/tut.txt',encoding='utf8'):
        l=l.rstrip('\n')
        if l[:1]=='@':
            a,t=l[1:].split(' ',1);k=a
            if t[0]=='=':o[k]=o[t[1:]]
            else:o[k]=(t,[])
        else:o[k][1].append(l)
    return o
def big(t,f,ink,maxw,stroke=0,ss=4):
    """굵은 제목 -> 농도(잉크에 꼭 맞춤)"""
    F=kr.font(f,int(ink*1.12*ss));im=Image.new('L',(int(F.getlength(t))+80,int(ink*2*ss)));ImageDraw.Draw(im).text((40,ink*.3*ss),t,255,font=F,stroke_width=round(stroke*ss),stroke_fill=255)
    b=im.getbbox();im=im.crop(b);h=round(ink);w=round(im.width*h/im.height)
    return np.asarray(im.resize((min(w,int(maxw)),h),Image.LANCZOS))/255.
def ramp(P,bg,fg,used):
    """농도 0~1 -> 색 번호(원래 쓰인 회색 중 가까운 것)"""
    a=P[bg][:3].astype(float);b=P[fg][:3].astype(float);L=np.array([bg]+[u for u in used if u!=bg]);C=P[L][:,:3].astype(float)
    q=[bg]+[int(L[((C-(a+(b-a)*k/31))**2).sum(1).argmin()]) for k in range(1,32)];q[31]=fg
    return np.array(q,np.uint8)
def put(A,C,x,y):
    h,w=C.shape;s=A[y:y+h,x:x+w];np.maximum(s,C[:s.shape[0],:s.shape[1]],out=s)
def bodyimg(lines,y0,y1):
    for size,pitch,gap in((20,22,14),(20,22,9),(19,21,10),(19,21,6),(18,20,7),(18,20,4)):
        F=kr.font('Bd',size);R=[];y=0
        for l in lines:
            if not l:y+=gap;continue
            m=re.match(r'(\d\. |·)',l);ind=round(F.getlength(m.group())) if m else 0;s=l[m.end():] if m else l
            for j,x in enumerate(kr.wrap(s,284-ind,'Bd',size)):
                R.append((y,ind,x,m.group() if m and not j else ''));y+=pitch
        if y<=284:break
    else:print('넘침',lines[0],y)
    A=np.zeros((448,640));top=round(min(max(104,(y0+y1)/2-y/2),388-y))
    for yy,ind,x,m in R:
        im=Image.new('L',(296,34));d=ImageDraw.Draw(im);d.text((2,2),m,255,font=F);d.text((2+ind,2),x,255,font=F)
        put(A,np.asarray(im)/255.,345,top+yy-2)
    return A,size
_K=[]
def corner():
    """제목이 닿지 않는 쪽(9958 첫 장)의 오른쪽 위 모서리 색"""
    if not _K:
        o=sd0.dec(mkd.get(9958));z=tx.imgs(o)[0];_K.append(tx.pal(o,z[3]).astype(int)[:,:3][tx.pix(o,z[1],z[2])][20:56,414:470])
    return _K[0]
def page(o,z,t):
    ti=z[2];p=tx.pix(o,z[1],ti).copy();P=tx.pal(o,z[3]).astype(int);bg=p[380,300];r=p[104:390,344:];q=p[24:104,14:424];sz=0
    ys=np.where((r!=bg).any(1))[0]+104;ty=np.where((q!=bg).any(1))[0]+24;tx0=np.where((q!=bg).any(0))[0]+14
    u=np.unique(q);v,c=np.unique(q,return_counts=True);fg=v[[i for i in np.argsort(-c) if v[i]!=bg][0]];used=np.unique(np.concatenate([u,np.unique(r)]))
    v,c=np.unique(r,return_counts=True);lum=P[v][:,0];fb=v[lum.argmax()]
    A,sz=bodyimg(t[1],ys[0],ys[-1]+1);R=ramp(P,bg,fb,used);r[:]=R[np.rint(np.clip(A[104:390,344:],0,1)**.85*31).astype(int)]
    p[56:104,424:470]=bg;K=corner();c=P[:,:3];p[20:56,414:470]=((K[:,:,None]-c[None,None])**2).sum(3).argmin(2)   # 모서리에 걸친 원본 제목 흔적 지움
    ink=(ty[-1]+1-ty[0])*.86;C=big(t[0],'HE',ink,400,.9);A=np.zeros((448,640));put(A,C,22,round((ty[0]+ty[-1]+1-C.shape[0])/2));q[:]=ramp(P,bg,fg,used)[np.rint(A[24:104,14:424].clip(0,1)*31).astype(int)]
    return p,sz
def tut(dbg=None):
    X=text();out={}
    for i in range(9958,9974):
        o=bytearray(sd0.dec(mkd.get(i)))
        for n,z in enumerate(tx.imgs(o)):
            p,sz=page(o,z,X['%d.%d'%(i,n)]);p=tutm.fix(p,tx.pal(o,z[3])[:,:3],i,n);o[z[1]+12:z[1]+12+p.size]=p.tobytes()
            if dbg is not None:dbg.append((i,n,Image.fromarray(tx.pal(o,z[3])[:,:3].astype(np.uint8)[p]),sz))
        out[i]=bytes(o)
    return out
def logos(dbg=None):
    out={}
    for l in open(T+'/logo.txt',encoding='utf8'):
        i,*t=l.rstrip('\n').split('|');i=int(i);o=bytearray(sd0.dec(mkd.get(i)));c,q,s,mw,mh,tp=logor.comp(bytes(o));m=c!=1
        # 원본 줄 구간
        r=m.any(1);B=[];st=None
        for y,v in enumerate(list(r)+[False]):
            if v and st is None:st=y
            if not v and st is not None:B.append([st,y]);st=None
        while len(B)>sum(map(bool,t)):
            k=min(range(len(B)-1),key=lambda k:B[k+1][1]-B[k][0]);B[k:k+2]=[[B[k][0],B[k+1][1]]]
        ti=tx.tinfo(o,tp);cap=ti[0]//s*(ti[1]//s)
        for sc in(1,.95,.9,.86,.82,.78,.74):
            v=np.ones(c.shape,np.uint8)
            for (a,b),x in zip(B,[x for x in t if x]):
                hh=b-a-3;C=big(x,'HE',hh*(.9 if hh>50 else .92)*sc,540*sc,1.3 if hh>50 else .8);h,w=C.shape;y=round((a+b-3-h)/2);z=round((v.shape[1]-w)/2)
                # 그림자(오른쪽 아래) + 위에서 아래로 어두워지는 회색
                for d in(3,2,1):
                    q0=v[y+d:y+d+h,z+d:z+d+w];g=np.rint(1+C*3).astype(np.uint8);np.maximum(q0,g,out=q0)
                ref=[int(np.percentile(c[a+round((b-a-3)*(k+.5)/h)][m[a+round((b-a-3)*(k+.5)/h)]],85)) if m[a+round((b-a-3)*(k+.5)/h)].any() else 15 for k in range(h)]
                ref=np.convolve(np.pad(ref,3,'edge'),np.ones(7)/7,'valid')[:,None];q0=v[y:y+h,z:z+w];q0[:]=np.rint(q0*(1-C)+ref*C)
            tiles={bytes([1])*(s*s):0};M=np.zeros((mh,mw),np.uint16)
            for y in range(mh):
                for x in range(mw):M[y,x]=tiles.setdefault(v[y*s:y*s+s,x*s:x*s+s].tobytes(),len(tiles))
            if len(tiles)<=cap:break
        else:raise SystemExit('편 제목 타일 넘침 %s'%((i,len(tiles),cap),))
        S=np.ones((ti[1],ti[3]),np.uint8);n=ti[0]//s
        for z,k in tiles.items():S[k//n*s:k//n*s+s,k%n*s:k%n*s+s]=np.frombuffer(z,np.uint8).reshape(s,s)
        w=S.reshape(-1);w=(w[0::2]|w[1::2]<<4).tobytes();o[tp+12:tp+12+len(w)]=w;o[q:q+2*mw*mh]=M.tobytes();assert (logor.comp(bytes(o))[0]==v).all()
        out[i]=bytes(o)
        if dbg is not None:dbg.append((i,sc,c,v))
    return out
if __name__=='__main__':
    D=[];tut(D);print(sorted(set((d[3]) for d in D)));print([(d[0],d[1]) for d in D if d[3]<19])
    im=Image.new('RGB',(1920,1344));
    for k,j in enumerate((0,2,6,7,12,20,31,35,34)):im.paste(D[j][2].point(lambda v:min(255,v*2)),(k%3*640,k//3*448))
    im.save('out/a.png')
    D=[];logos(D);print([(d[0],d[1]) for d in D if d[1]<1]);im=np.zeros((480*3,640*4),np.uint8)
    for k,j in enumerate((0,2,3,9,17,6)):
        for n in(2,3):
            g=D[j][n]*17;im[k//2*480:k//2*480+g.shape[0],(k%2*2+n-2)*640:(k%2*2+n-1)*640]=g
    Image.fromarray(im).resize((1920,1080)).save('out/b.png')
