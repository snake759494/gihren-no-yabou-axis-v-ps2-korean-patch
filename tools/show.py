"""show.py 출력.png 폭 id[:k] … : 여러 그림을 위에서 아래로 쌓아 저장"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import mkd,sd0,tx,numpy as np
from PIL import Image,ImageDraw
def load(i,k=None):
    o=sd0.dec(mkd.get(i))
    for j,(p,a,t,pl) in enumerate(tx.imgs(o)):
        if k is None or j==k:yield j,tx.rgb(o,a,t,pl)
def sheet(items,W,H=1400,label=True):
    im=Image.new('RGB',(W,H),(90,0,90));d=ImageDraw.Draw(im);x=y=0;row=0;mx=0
    for n,a in items:
        h,w=a.shape[:2];lab=12 if label else 0
        if y+h+lab>H:x+=mx+4;y=0;mx=0
        if x+w>W and x:break
        if label:d.text((x,y),n,(255,255,0))
        im.paste(Image.fromarray(a),(x,y+lab));y+=h+lab+2;mx=max(mx,w)
    return im
if __name__=='__main__':
    it=[]
    for s in sys.argv[3:]:
        i,k=(s.split(':')+[None])[:2]
        r=[int(i)] if '-' not in i else range(int(i.split('-')[0]),int(i.split('-')[1])+1)
        for q in r:it+=[('%d:%d'%(q,j),a) for j,a in load(q,None if k is None else int(k))]
    sheet(it,int(sys.argv[2])).save(sys.argv[1])
