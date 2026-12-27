import sys;sys.path.insert(0,'tools');import mkd,sd0,pset,tx,numpy as np
from PIL import Image,ImageDraw
L=eval(sys.argv[2]);im=Image.new('RGB',(1500,1500),(90,0,90));d=ImageDraw.Draw(im);y=0
for f,p,j in L:
    o=sd0.dec(mkd.get(f));b=dict(pset.allp(o))[p];D=pset.parse(o,b);t=D['tex'][j][0][2];a=tx.pix(t+bytes(64),0,tx.tinfo(t,0))[:30,:140];x=0;h=a.shape[0]*2
    tv=[]
    for q,pp in enumerate(D['pal']):
        P=tx.pal(o,pp).astype(int);P=np.vstack([P,np.zeros((256-len(P),4),int)])[:,:3];g=P[a];tv.append((round(float(np.abs(np.diff(g,axis=1)).mean()/max(1,g.std())),3),q))
        r=Image.fromarray(np.minimum(g*2,255).astype('uint8')).resize((a.shape[1]*2,h),0)
        if x+r.width+20>1500:x=0;y+=h+3
        d.text((x,y),str(q),(255,255,0));im.paste(r,(x+16,y));x+=r.width+20
    y+=h+8;print(f,p,j,sorted(tv)[:6])
im.crop((0,0,1500,y)).save(sys.argv[1])
