"""g.py "버튼들 / 버튼들 / ..." [열] : '/'마다 찍어 out/a.png 로 모음"""
import sys;sys.path.insert(0,'tools');import emu,pad
from PIL import Image
I=[]
for s in sys.argv[1].split('/'):
    if s.strip():pad.seq(s.strip())
    emu.pshot("out/z.png");I.append(Image.open('out/z.png').convert('RGB').resize((640,480)))
c=int(sys.argv[2]) if len(sys.argv)>2 else min(3,len(I));W=Image.new('RGB',(640*c,480*(-(-len(I)//c))))
for k,im in enumerate(I):W.paste(im,(k%c*640,k//c*480))
W.save('out/a.png')
