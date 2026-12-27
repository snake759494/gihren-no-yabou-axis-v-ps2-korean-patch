"""nav.py [세력 오른쪽 횟수] [난이도 아래 횟수] : 타이틀부터 새 게임 -> 전략 화면(슬롯 3 저장)"""
import sys,time;sys.path.insert(0,'tools');import emu,pad,numpy as np
from PIL import Image
def grab():emu.pshot(('out/zw.png' if emu.W2 else 'out/z.png'));return np.asarray(Image.open(('out/zw.png' if emu.W2 else 'out/z.png')).convert('L').resize((640,480))).astype(int)
def rows():
    c=np.asarray(Image.open(('out/zw.png' if emu.W2 else 'out/z.png')).convert('RGB').resize((640,480))).astype(int);return [bool(np.abs(c[74+35*i:81+35*i,3:14].mean((0,1))-(48,56,87)).max()<7) for i in range(8)]
def ismap(a=None):
    r=rows();return sum(r[:6])>=5 and not r[6] and not r[7]
def cur():   # 고른 단추 번호
    for _ in range(12):
        r=rows()[:6]
        if sum(r)==5:return r.index(False)
        grab()
    return 0
def pick(n):
    for _ in range(8):
        grab();k=cur()
        if k==n:break
        pad.seq('down w.25' if (n-k)%6<=3 else 'up w.25')
    pad.seq('o w1.2')
def import_pine():
    import pine;pine.P().write(0x1404104,b'\xff\x3f')   # 숨은 세력 해금
def go(right=0,down=0,limit=200):
    t=time.time();pad.seq('start w1');k=0;st=0;n=0
    while time.time()-t<limit:
        a=grab()
        if ismap(a):pad.seq('S3');print('전략 화면 %.0f초'%(time.time()-t));return True
        f=np.load('ref/force.npy') if st==0 else None
        if st==0:
            a0=a[20:55,20:200]
            if np.abs(a[20:55,20:200]-f).mean()<12:import_pine();pad.seq('right w1 '*right+'o w1.5 '+'down '*down+'o w2');st=1
            else:n+=1;pad.seq('start w1.2' if n%2 else 'o w1.2')
        else:
            k+=1;pad.seq('start w1.5 o w1' if k<14 else ('o w1' if k%2 else 'x w1'))
    print('실패');return False
if __name__=='__main__':go(*map(int,sys.argv[1:3]))
