"""psh.py 출력 폭 높이 파일[:sub] … 스프라이트 시트 (라벨 sub.tex.page). off=N"""
import sys,pickle
from PIL import Image,ImageDraw
R=[r for r in pickle.load(open('out/ps.pkl','rb')) if len(r)==9]
out,W,H=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);off=0;L=[]
for a in sys.argv[4:]:
    if a.startswith('off='):off=int(a[4:]);continue
    f,s=(a.split(':')+[None])[:2]
    L+=[r for r in R if r[0]==int(f) and (s is None or '.'.join(map(str,r[1]))==s)]
im=Image.new('RGB',(W,H),(90,0,90));d=ImageDraw.Draw(im);x=y=rh=0;n=0;pv=None
for r in L[off:]:
    g=Image.open('out/ps/%s.png'%r[5]);w=max(g.width,26);h=g.height+11
    if x+w>W or r[:2]!=pv and pv is not None and 0:x=0;y+=rh+2;rh=0
    if y+h>H:break
    d.text((x,y),'%s%d%s'%('.'.join(map(str,r[1]))+'_' if r[1] else '',r[2],'' if r[3]==0 else '/%d'%r[3]),(255,255,0));im.paste(g,(x,y+11));x+=w+4;rh=max(rh,h);n+=1;pv=r[:2]
im.save(out);print('표시',n,'/',len(L)-off)
