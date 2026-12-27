import sys,pickle
from PIL import Image,ImageDraw
R=pickle.load(open('out/rest.pkl','rb'))
def sheet(fn,sel,tw,W=1600,H=1600,off=0,step=1):
    im=Image.new('RGB',(W,H),(60,0,60));d=ImageDraw.Draw(im);x=y=rh=0;L=sorted([r for r in R if sel(r)],key=lambda r:r[0])[off::step];n=0
    for r in L:
        g=Image.open('out/im/%s.png'%r[5]).convert('RGB');s=tw/g.width;g=g.resize((tw,max(1,int(g.height*s))));g=g.point(lambda v:min(255,v*2))
        if x+tw>W:x=0;y+=rh+2;rh=0
        if y+g.height>H:break
        im.paste(g,(x,y));d.text((x+2,y),str(r[0]),(255,255,0));x+=tw+3;rh=max(rh,g.height);n+=1
    im.crop((0,0,W,min(H,y+rh+2))).save(fn);print(fn,n,'/',len(L))
if __name__=='__main__':
    sheet('out/a.png',lambda r:r[0] in(130,131,1079,1080,1101,2538,2539,2541,2542,2543,2544,2545,2546,2824,9957,10241),390)
    sheet('out/b.png',lambda r:9958<=r[0]<=9973,310)
    sheet('out/c.png',lambda r:9466<=r[0]<=9776,130)
    sheet('out/d.png',lambda r:10502<=r[0]<10558,260)
