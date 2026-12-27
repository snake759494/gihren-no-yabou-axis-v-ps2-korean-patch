"""auto.py 초 [최대 장수] [다른 화면에서 누를 버튼] : 전략 화면이면 턴 종료, 아니면 ○를 누르며 달라진 화면만 모음"""
import sys,time;sys.path.insert(0,'tools');import emu,pad,nav,numpy as np
from PIL import Image
L=float(sys.argv[1]);N=int(sys.argv[2]) if len(sys.argv)>2 else 12;B=(sys.argv[3] if len(sys.argv)>3 else 'o w1').split('|')
FD=np.load('ref/fund.npy');TC=np.load('ref/tac.npy');I=[];S=[];t=time.time();k=0
while time.time()-t<L and len(I)<N:
    a=nav.grab()
    if a[330:348].mean()>25 and a[370:460,40:600].mean()<25:time.sleep(.7);a=nav.grab()   # 대사 창은 글이 다 나온 뒤
    im=Image.open(('out/zw.png' if emu.W2 else 'out/z.png')).convert('RGB').resize((640,480));s=np.asarray(im.resize((80,60)).convert('L')).astype(int)
    if a.max()>60 and all(np.abs(s-q).mean()>5 for q in S[-14:]):I.append(im);S.append(s)
    if nav.ismap():nav.pick(5);pad.seq('o w2')
    elif np.abs(a[435:460,140:185]-FD).mean()<12:pad.seq('x w1')
    elif np.abs(a[210:340,40:182]-TC).mean()<8:pad.seq('up w.5 o w1 o w1')
    else:pad.seq(B[k%len(B)]);k+=1
c=4;W=Image.new('RGB',(480*c,360*max(1,-(-len(I)//c))))
for k,im in enumerate(I):W.paste(im.resize((480,360),1),(k%c*480,k//c*360))
W.save(sys.argv[4] if len(sys.argv)>4 else 'out/a.png');print(len(I),'장 %.0f초'%(time.time()-t))
