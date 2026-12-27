import numpy as np,sys,pickle
from PIL import Image,ImageDraw,ImageFont
G=np.load('out/gly.npy').astype(float)
A,C=pickle.load(open('out/cells.pkl','rb'))
print('농도 분포',np.bincount(G.astype(int).ravel(),minlength=16))
ch=[]
for r in range(1,95):
    for c in range(1,95):
        try:s=bytes([r+0xa0,c+0xa0]).decode('euc_jp')
        except:
            try:s=bytes([(r-1)//2+(0x81 if r<63 else 0xc1),((c+0x3f+(c>63)) if r%2 else c+0x9e)]).decode('cp932')
            except:continue
        ch.append(s)
ch=[c for c in dict.fromkeys(ch)];print(len(ch))
def feats(font,sz,dx,dy):
    f=ImageFont.truetype(*font,sz);O=[]
    for c in ch:
        im=Image.new('L',(22,22));ImageDraw.Draw(im).text((dx,dy),c,255,font=f,anchor='lt' if 0 else 'la');O.append(np.asarray(im,float).ravel())
    return np.array(O)
from scipy.ndimage import gaussian_filter
def nz(X):
    X=gaussian_filter(X.reshape(-1,22,22),(0,.8,.8)).reshape(-1,484);X=X-X.mean(1,keepdims=True);return X/(np.linalg.norm(X,axis=1,keepdims=True)+1e-6)
g=nz(G);best=None
import itertools
fonts=[(('C:/Windows/Fonts/'+n,i)) for n,i in(('msgothic.ttc',0),('YuGothB.ttc',0),('YuGothM.ttc',0),('meiryob.ttc',0))]
sc=np.full((len(G),len(ch)),-1.0)
for fn,ix in fonts:
    for sz in(20,21,22):
        try:f0=ImageFont.truetype(fn,sz,index=ix)
        except Exception as e:print(fn,e);break
        tr=[]
        a,d=f0.getmetrics()
        for dx in(0,1):
            for dy in range(-6,3):
                O=[]
                sub=range(0,len(ch),1)
                for c in ch:
                    im=Image.new('L',(22,22));ImageDraw.Draw(im).text((dx,dy),c,255,font=f0);O.append(np.asarray(im,float).ravel())
                S=g@nz(np.array(O)).T;tr.append((np.median(S.max(1)),dx,dy,S))
        m=max(tr,key=lambda t:t[0]);print(fn,sz,m[:3],flush=True)
        if best is None or m[0]>best:best=m[0]
        for t in sorted(tr,key=lambda t:-t[0])[:2]:sc=np.maximum(sc,t[3])
top=np.argsort(-sc,1)[:,:4]
pickle.dump([(''.join(ch[k] for k in top[i]),[float(sc[i,k]) for k in top[i]]) for i in range(len(G))],open('out/gocr.pkl','wb'))
