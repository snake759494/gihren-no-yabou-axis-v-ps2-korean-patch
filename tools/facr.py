"""세력 선택 배경 3483~3497 의 'ㅇㅇ〈원문〉' 큰 글자"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import numpy as np,cv2,mkd,sd0,tx,tutr
N=['미확인','지온 공국 편','지구연방 편','에우고 편','에우고·크와트로 편','티탄즈 편','티탄즈·시로코 편','액시즈 편','액시즈·그레미 편','정통 지온 편','신생 지온 편','네오 지온·캐스발 편','델라즈 플리트 편','네오 지온·샤아 편','템 레이 편']
BX=[(253,388),(188,452),(208,432),(210,432),(100,544),(176,466),(66,578),(220,424),(110,534),(186,454),(184,454),(30,610),(104,540),(80,564),(194,448)]
def spread(t,W):
    """원본 너비에 맞춰 자간을 넓힌 큰 글자"""
    g=tutr.big(t,'HE',47,W,1.1)
    if g.shape[1]>=W-6:return g
    n=len(t)-1;e=min(9,(W-2-g.shape[1])/n);import kr;from PIL import Image,ImageDraw
    S=4;F=kr.font('HE',int(47*1.12*S));im=Image.new('L',(int(F.getlength(t)+n*e*S*1.2)+160,47*2*S));d=ImageDraw.Draw(im);x=40.
    for c in t:d.text((x,47*.3*S),c,255,font=F,stroke_width=round(1.1*S),stroke_fill=255);x+=F.getlength(c)+e*S
    im=im.crop(im.getbbox());return np.asarray(im.resize((min(W,round(im.width*47/im.height)),47),Image.LANCZOS))/255.
def build(dbg=None):
    O=[];Z=[];C=[];M=[]
    for k in range(15):
        o=bytearray(sd0.dec(mkd.get(3483+k)));z=tx.imgs(o)[0];P=tx.pal(o,z[3])[:,:3].astype(np.uint8);a=tx.pix(o,z[1],z[2]);c=P[a];h,w=a.shape
        m=np.zeros((h,w),np.uint8);x0,x1=BX[k];r=c[68:136,x0-4:x1+6].min(2)>66;q=r.astype(np.uint8)
        # 글자와 이어진 밝은 화소만: 아주 밝은 씨앗에서 번짐
        n,lb=cv2.connectedComponents(q,connectivity=8);seed=c[68:136,x0-4:x1+6].min(2)>115;keep=np.unique(lb[seed]);q=np.isin(lb,keep[keep>0]).astype(np.uint8)
        m[68:136,x0-4:x1+6]=q;m=cv2.dilate(m,np.ones((3,3),np.uint8));sh=m.copy()
        for d in(1,2,3,4):sh=np.maximum(sh,np.roll(np.roll(m,d,0),d,1))
        O.append((o,z,P,a));C.append(c.astype(np.float32));M.append(sh>0)
    out={}
    for k in range(15):
        o,z,P,a=O[k];c=C[k].copy();m=M[k].copy();best=np.full(m.shape,1e9);src=c.copy()
        for j in range(15):
            if j==k:continue
            v=~M[k]&~M[j];d=np.abs(C[k]-C[j]).max(2)*v;K=(13,13);s=cv2.boxFilter(d.astype(np.float32),-1,K,normalize=False);n=cv2.boxFilter(v.astype(np.float32),-1,K,normalize=False)
            e=np.where(n>12,s/np.maximum(n,1),1e9);u=m&~M[j]&(e<9)&(e<best);src[u]=C[j][u];best[u]=e[u]
        ok=m&(best<1e8);c[ok]=src[ok];rest=(m&~ok).astype(np.uint8);c=cv2.inpaint(c.clip(0,255).astype(np.uint8),rest,3,cv2.INPAINT_TELEA).astype(np.float32);bg=c.copy()
        x0,x1=BX[k];g=spread(N[k],x1-x0);h,w=g.shape;y=102-h//2;x=round((x0+x1-w)/2)
        S=np.zeros(m.shape,np.float32)
        for dx in range(-1,4):
            for dy in range(-1,4):S[y+dy:y+dy+h,x+dx:x+dx+w]=np.maximum(S[y+dy:y+dy+h,x+dx:x+dx+w],g*(1 if (dx,dy)!=(-1,3) else .5))
        T=np.zeros(m.shape,np.float32);T[y:y+h,x:x+w]=g;white=C[k][72:132,x0:x1].max((0,1));c=c*(1-S[...,None])+0*S[...,None];c=c*(1-T[...,None])+white*T[...,None]
        ch=m|(S>0);v=c[ch];d=((v[:,None]-P[None].astype(np.float32))**2).sum(2);b=a.copy();b[ch]=d.argmin(1);ti=z[2];st=ti[3];buf=np.frombuffer(bytes(o[z[1]+12:z[1]+12+st*ti[1]]),np.uint8).reshape(ti[1],st).copy();buf[:,:ti[0]]=b;o[z[1]+12:z[1]+12+buf.size]=buf.tobytes();out[3483+k]=bytes(o)
        if dbg is not None:dbg.append((bg.astype(np.uint8),P[b],rest.sum(),m.sum()))
    return out
if __name__=='__main__':
    from PIL import Image
    D=[];build(D);print([(int(a),int(b)) for _,_,a,b in D]);im=Image.new('RGB',(1920,190*10));f=lambda x:Image.fromarray(np.minimum(x.astype(int)*2,255).astype(np.uint8))
    for k,(g,b,_,_) in enumerate(D):im.paste(f(g),(k%3*640,k//3*380));im.paste(f(b),(k%3*640,k//3*380+190))
    im.save('out/a.png')
