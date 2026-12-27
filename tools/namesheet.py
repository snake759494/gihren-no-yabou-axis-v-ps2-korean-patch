"""손대지 않은 이름 그림(폭 w)을 고유한 것만 격자로: namesheet.py 출력 w 시작 끝 칸폭 칸높이 열"""
import sys,pickle;sys.path.insert(0,'tools');import tx,mkd,sd0,sheet2,numpy as np
from PIL import Image,ImageDraw
out,w,a,b,cw,ch,nc=sys.argv[1],*map(int,sys.argv[2:8]);sc=float(sys.argv[8]) if len(sys.argv)>8 else 1;R=pickle.load(open('out/audit.pkl','rb'));u={};L=[]
for i in range(a,b+1):
    ks={k for k,t,h,c in R[i] or [] if not c and t and t[0]==w and t[1]>=8}
    if not ks:continue
    for k,t,h,c in R[i]:
        if k in ks and h in u:u[h].append(i);ks.discard(k)
        elif k in ks:u[h]=[i]
    if ks:
        for k,c in sheet2.pics(i,ks):L.append((i,c))
nr=1880//ch;P=[]
for s in range(0,len(L),nr*nc):
    im=Image.new('RGB',(cw*nc,ch*min(nr,-(-len(L[s:s+nr*nc])//nc))),(60,0,60));d=ImageDraw.Draw(im)
    for j,(i,c) in enumerate(L[s:s+nr*nc]):
        g=Image.fromarray(np.minimum(c.astype(int)*2,255).astype('uint8'));g=g.crop((0,0,min(g.width,int((cw-40)/sc)),g.height)).resize((min(cw-40,int(g.width*sc)),int(g.height*sc)),Image.LANCZOS);x,y=j%nc*cw,j//nc*ch;im.paste(g,(x+36,y));d.text((x+2,y+2),str(i),(255,255,0))
    im.save('out/%s_%d.png'%(out,s//(nr*nc)));P.append(im.size)
pickle.dump(u,open('out/%s.pkl'%out,'wb'));print(out,len(L),P)
