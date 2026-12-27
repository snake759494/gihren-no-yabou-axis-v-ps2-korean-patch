"""clutmap.py p2s... : 저장 상태별 색표 영역(256x64) 쓰임새 (.=모두 0, #=씀, B=한글 둘째 색표)"""
import sys,os,glob,struct;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import emu,kfont
BT=[[0,2,8,10],[1,3,9,11],[4,6,12,14],[5,7,13,15],[16,18,24,26],[17,19,25,27],[20,22,28,30],[21,23,29,31]]
C0=[0,2,8,10,16,18,24,26,1,3,9,11,17,19,25,27,4,6,12,14,20,22,28,30,5,7,13,15,21,23,29,31]
n=bytes(kfont.sheet()[0]);q=struct.unpack_from('<I',n,16)[0];B2=struct.unpack_from('<16H',n,q+56)
R=[]
for f in sys.argv[1:]:
    V=emu.member(f,'GS.bin')[425:];b=0x8c000*4;r=[]
    for y in range(64):
        s=''
        for k in range(16):
            v=tuple(struct.unpack_from('<H',V,b+(x//64)*8192+BT[y//8][(x%64)//16]*256+((y%8//2)*32+C0[(y%8&1)*16+x%16])*2)[0] for x in range(k*16,k*16+16))
            s+='B' if v==B2 else '#' if any(v) else '.'
        r.append(s)
    R.append(r);print(os.path.basename(f))
for y in range(64):print('%2d'%y,*[r[y] for r in R])
