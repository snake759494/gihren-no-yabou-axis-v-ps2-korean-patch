import numpy as np,pickle
from PIL import Image,ImageDraw,ImageFont
G=np.load('out/gly.npy');A,C=pickle.load(open('out/cells.pkl','rb'));R=pickle.load(open('out/gocr.pkl','rb'))
f=ImageFont.truetype('C:/Windows/Fonts/YuGothB.ttc',22);s=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',9)
od=sorted(range(len(G)),key=lambda i:R[i][1][0]) # 신뢰 낮은 순
pickle.dump(od,open('out/od.pkl','wb'))
W=26;H=14
for pg in range(0,(len(od)+363)//364):
    im=Image.new('L',(W*60,H*62),0);d=ImageDraw.Draw(im)
    for n,i in enumerate(od[pg*364:pg*364+364]):
        x=n%W*60;y=n//W*62
        im.paste(Image.fromarray((G[i].reshape(22,22)*17).astype(np.uint8)),(x+2,y+12));d.text((x+28,y+10),R[i][0][0],255,font=f);d.text((x,y),'%d'%i,180,font=s)
        d.text((x+4,y+38),R[i][0][1:4],150,font=ImageFont.truetype('C:/Windows/Fonts/YuGothB.ttc',14))
    im.save('out/g%d.png'%pg)
print(pg+1,[R[od[k]][1][0] for k in (100,200,364,728,1000,1500)])
