"""sheet.py id... : 원본 파일 안 그림을 모아 out/a.png"""
import sys;sys.path.insert(0,'tools');import mkd,sd0,tx,pset,numpy as np
from PIL import Image,ImageDraw
I=[]
for q in sys.argv[1:]:
    a,_,b=q.partition('-')
    for i in range(int(a),int(b or a)+1):
        o=sd0.dec(mkd.get(i))
        for z in tx.imgs(o):
            if z[2]:I.append((f'{i} {z[0]}',Image.fromarray(tx.rgb(o,z[1],z[2],z[3]))))
        try:
            for p,b in pset.allp(o):
                D=pset.parse(o,b)
                for j in range(len(D['tex'])):
                    try:P,x,t=pset.img(o,D,j);P=np.vstack([P,np.zeros((256-len(P),3),np.uint8)]);I.append((f'{i} P{p}{j}',Image.fromarray(P[x])))
                    except Exception:pass
        except Exception as e:print(i,e)
x=y=h=0;W=Image.new('RGB',(1900,1800),(60,0,60));d=ImageDraw.Draw(W)
for t,im in I:
    w=min(im.width,470);im=im.resize((w,max(1,im.height*w//im.width)))
    if x+max(w,90)>1900:x=0;y+=h+4;h=0
    W.paste(im,(x,y+11));d.text((x,y),t,(255,255,0));x+=max(w,90)+6;h=max(h,im.height+11)
W.crop((0,0,1900,min(1800,y+h+5))).save('out/a.png');print(len(I),y+h)
