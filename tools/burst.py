"""burst.py 개수 간격(초) [버튼] : 연속으로 찍어 다른 화면만 out/a.png 로"""
import sys,time;sys.path.insert(0,'tools');import emu,pad,pine,numpy as np
from PIL import Image
n=int(sys.argv[1]);g=float(sys.argv[2]);b=sys.argv[3] if len(sys.argv)>3 else '';I=[];last=None
for k in range(n):
    emu.pshot("out/z.png");im=Image.open('out/z.png').convert('RGB').resize((640,480));a=np.asarray(im).astype(int)
    if last is None or np.abs(a-last).mean()>1.0:I.append(im)
    last=a
    if b:pad.seq(b)
    pad.wait(g)
I=I[-12:];c=3;W=Image.new('RGB',(640*c,480*(-(-len(I)//c))))
for k,im in enumerate(I):W.paste(im,(k%c*640,k//c*480))
W.save('out/a.png');print(len(I))
