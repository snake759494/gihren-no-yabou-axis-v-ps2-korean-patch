"""타이틀 화면(2538) 로고 아래 작은 한글 자막"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import numpy as np,mkd,sd0,tx,mp,kr
from PIL import Image,ImageDraw
from scipy.ndimage import maximum_filter,gaussian_filter
L=[('기동전사 건담 기렌의 야망 액시즈의 위협 V','Bd',18,41,245)]
def build(dbg=None):
    o=bytearray(sd0.dec(mkd.get(2538)));W=[w for w in tx.walk(o)];bm=[w for w in W if w[3]==(13,)][0][1];bt=[w for w in W if w[3]==(12,)][0][1];bp=[w for w in W if w[3]==(11,)][0][1]
    c=mp.comp(bytes(o),bm,bt);mw,mh,tw,th,pw,ph,m=mp.info(o,bm);P=tx.pal(o,bp)[:,:3].astype(float);im=P[c];S=4;A=np.zeros((c.shape[0]*S,c.shape[1]*S),np.uint8);I=Image.fromarray(A);d=ImageDraw.Draw(I)
    for t,f,sz,x,y in L:d.text((x*S,y*S),t,255,font=kr.font(f,sz*S),stroke_width=1,stroke_fill=255)
    T=np.asarray(I.resize((c.shape[1],c.shape[0]),Image.BOX))/255.;O=np.clip(maximum_filter(T,3)*.95+gaussian_filter(maximum_filter(T,3),1.2)*.7,0,1)
    n=im*(1-O[...,None])+np.array([28,12,6.])*O[...,None];n=n*(1-T[...,None])+np.array([126,122,108.])*T[...,None];ch=O>.02;v=c.copy();px=n[ch];v[ch]=((px[:,None]-P[None])**2).sum(2).argmin(1)
    ti=tx.tinfo(o,bt);s=np.frombuffer(bytes(o[bt+12:bt+12+ti[3]*ti[1]]),np.uint8).reshape(ti[1],ti[3]).copy();u=set()
    for y in range(mh):
        for x in range(mw):
            k=int(m[y,x]&0x3fff);q=v[y*ph:y*ph+ph,x*pw:x*pw+pw]
            if (q!=c[y*ph:y*ph+ph,x*pw:x*pw+pw]).any():assert (m&0x3fff==k).sum()==1;s[k//tw*ph:k//tw*ph+ph,k%tw*pw:k%tw*pw+pw]=q
    o[bt+12:bt+12+s.size]=s.tobytes()
    if dbg is not None:dbg.append(P[mp.comp(bytes(o),bm,bt)])
    return {2538:bytes(o)}
if __name__=='__main__':
    D=[];build(D);Image.fromarray(np.minimum(D[0]*2,255).astype('uint8')).save('out/a.png')
