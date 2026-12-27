"""smp.py 출력 폭 높이 개수 조건식(파이썬: b,w,h,i,k) — 고유 그림 표본"""
import sys,pickle
from PIL import Image,ImageDraw
R=pickle.load(open('out/dump.pkl','rb'));out,W,H,n,ex=sys.argv[1],*map(int,sys.argv[2:5]),sys.argv[5]
seen=set();L=[]
for i,k,w,h,b,key,g,p in R:
    if g or key in seen or not eval(ex):continue
    seen.add(key);L.append((i,k,w,h,key))
off=int(sys.argv[6]) if len(sys.argv)>6 else None
print(len(L));S=L[off:off+n] if off is not None else L[::max(1,len(L)//n)][:n]
im=Image.new('RGB',(W,H),(90,0,90));d=ImageDraw.Draw(im);x=y=mx=0
for i,k,w,h,key in S:
    if y+h+11>H:x+=mx+3;y=0;mx=0
    if x+w>W and x:print('넘침',i,k);break
    d.text((x,y),'%d_%d'%(i,k),(255,255,0));im.paste(Image.open('out/im/%s.png'%key),(x,y+11));y+=h+13;mx=max(mx,w)
im.save(out)
