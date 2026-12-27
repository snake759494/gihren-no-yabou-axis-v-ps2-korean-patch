"""PINE 기반 백그라운드 패드 입력: scePadRead(0x2109a8) 끝에 훅을 걸어 0xF0100 의 마스크(active-high)를 버튼에 합성."""
import struct,time,sys,os
sys.path.insert(0,os.path.dirname(__file__));import pine
CAVE=0xF0000;INJ=0xF0100
BTN=dict(select=0,sel=0,l3=1,r3=2,start=3,up=4,right=5,down=6,left=7,l2=8,r2=9,l1=10,r1=11,tri=12,o=13,x=14,sq=15)
def J(a): return (2<<26)|((a>>2)&0x3ffffff)
def install(p=None):
    p=p or pine.P()
    # 0xF0100 마스크(반), 0xF0104 != 0 이면 자동 연타
    asm=".set noreorder\n"+"""lui $t0,0xf
 lhu $t2,0x100($t0)
 lw $t1,0x108($t0)
 addiu $t1,$t1,1
 sw $t1,0x108($t0)
 nor $t2,$t2,$zero
 lhu $t1,2($s0)
 and $t1,$t1,$t2
 sh $t1,2($s0)
 lw $v0,0x60($sp)
 j 0x210a10
 nop"""
    from keystone import Ks,KS_ARCH_MIPS,KS_MODE_MIPS64,KS_MODE_LITTLE_ENDIAN
    p.write(CAVE,bytes(Ks(KS_ARCH_MIPS,KS_MODE_MIPS64|KS_MODE_LITTLE_ENDIAN).asm(asm,CAVE)[0]))
    p.write(INJ+4,b'\0'*8)
    p.write(INJ,b'\0\0\0\0')
    p.write(0x210a08,struct.pack('<I',J(CAVE)))
def set_mask(m,p=None):
    (p or pine.P()).write(INJ,struct.pack('<HBB',m,255 if m>>15&1 else 0,0))
def ticks(p):return struct.unpack('<I',p.read(INJ+8,4)[:4])[0]
def wait(sec,p=None,least=0):
    """게임 프레임(1/60초) 기준으로 기다림. 느릴 때만 길어지고 최대 6배"""
    p=p or pine.P();a=ticks(p);t=time.time();n=max(least,int(sec*50))
    while (ticks(p)-a)&0xffffffff<n and time.time()-t<sec*6+1.5:time.sleep(0.02)
def press(names,hold=0.12,gap=0.2,p=None):
    p=p or pine.P();m=0
    for n in names.split('+'): m|=1<<BTN[n]
    set_mask(m,p);wait(hold,p,5);set_mask(0,p);wait(gap,p,5)
def seq(s,p=None):
    """버튼 순서. w1.5=1.5초(게임 시간) 기다림, o*5=5번, S1/L1=저장/불러오기"""
    p=p or pine.P()
    for k in s.split():
        if k[0] in 'SL' and k[1:].isdigit():p.cmd(bytes([9 if k[0]=='S' else 10,int(k[1:])]));time.sleep(2.0);install(p);continue
        if k[0]=='w' and k[1:2] in tuple('.0123456789'):wait(float(k[1:]),p);continue
        if k[0]=='@':   # 전략 맵 커서를 화면(640x480) 좌표로
            X,Y=map(int,k[1:].split(','));X-=5;Y=round(Y/1.0714)-6
            for _ in range(60):
                x,y=struct.unpack('<hh',p.read(0x13f7fea,4)[:4]);dx,dy=X-x,Y-y
                if abs(dx)<4 and abs(dy)<4:break
                d=('right' if dx>0 else 'left') if abs(dx)>=abs(dy) else ('down' if dy>0 else 'up');n=max(abs(dx),abs(dy))
                press(d,.02 if n<14 else min(.5,n/300),.2,p)
            wait(.3,p);continue
        k,_,n=k.partition('*')
        for _ in range(int(n or 1)):press(k,.1,.16,p)
if __name__=='__main__':
    if sys.argv[1]=='install':install()
    else:seq(' '.join(sys.argv[1:]))
