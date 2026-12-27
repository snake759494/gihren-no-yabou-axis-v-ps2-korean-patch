"""pick.py 출력 폭 배율 id... : 해당 폭 TX만 세로로 늘어놓기"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import mkd,sd0,tx,numpy as np
from PIL import Image
out,w,z=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);R=[]
for i in map(int,sys.argv[4:]):
    o=sd0.dec(mkd.get(i))
    for p,t,ti,pl in tx.imgs(o):
        if ti[0]==w:r=Image.fromarray(np.minimum(tx.rgb(o,t,ti,pl).astype(int)*3//2+20,255).astype('uint8'));R.append(r.resize((r.width*z,r.height*z),0));break
c=2 if w<300 else 1;H=(len(R)+c-1)//c;im=Image.new('RGB',(c*(w*z+6),H*(R[0].height+4)),(90,0,0))
for j,r in enumerate(R):im.paste(r,(j%c*(w*z+6),j//c*(r.height+4)))
im.save(out)
