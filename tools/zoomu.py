import sys;sys.path.insert(0,'tools');import mkd,sd0,pset,tx,numpy as np
from PIL import Image
L=[(1099,(),0,0),(1099,(),66,0),(1100,(),34,0),(1100,(),60,0),(1100,(),59,0),(1100,(),73,0),(1100,(),75,0),(1682,(0,),0,0),(1682,(1,),1,0),(3403,(),7,0),(3403,(),13,0),(3403,(),14,0),(3403,(),34,0),(3403,(),48,0),(3403,(),62,0),(3482,(0,),2,0),(3482,(0,),34,0),(9957,(3,),1,0),(1081,(2,),0,0)]
im=Image.new('RGB',(1500,1900),(90,0,90));x=y=rh=0
for f,p,j,_ in L:
    o=sd0.dec(mkd.get(f));b=dict(pset.allp(o))[p];D=pset.parse(o,b);c=D['tex'][j][0];t=c[2]+bytes(64);ti=tx.tinfo(c[2],0);a=tx.pix(t,0,ti)
    PP=[tx.pal(o,q) for q in D['pal']];n=[len(q) for q in PP];sp=D['spr'][j]
    B=np.bincount(a.ravel(),minlength=16)
    print(f,p,j,ti,sp,'팔레트',len(PP),n[:4],'많은색',[(int(k),int(B[k])) for k in B.argsort()[::-1][:8] if B[k]])
    P=PP[0][:,:3];g=np.vstack([P,np.zeros((256-len(P),3),int)])[a[:60,:150]];
    if f==1099 and j==0:
        for q in range(len(PP)):print('   ',q,PP[q][:16].tolist())
    g=Image.fromarray(np.minimum(g.astype(int)*2,255).astype('uint8'));g=g.resize((g.width*4,g.height*4),0)
    if x+g.width>1500:x=0;y+=rh+5;rh=0
    im.paste(g,(x,y));x+=g.width+6;rh=max(rh,g.height)
im.crop((0,0,1500,y+rh)).save('out/a.png')
