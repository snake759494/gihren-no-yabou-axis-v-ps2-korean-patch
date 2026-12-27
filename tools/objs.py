"""objs.py p2s : 화면 객체 목록(와이드 연구용). 종류 0 스프라이트, 8000/a000 타일 지도, 그 밖"""
import sys,struct;sys.path.insert(0,'tools');import emu
m=emu.member(sys.argv[1]);U=lambda f,a:struct.unpack_from('<'+f,m,a&0x1ffffff);u=lambda a:U('I',a)[0]
s=u(0xe47280);L=[]
while s:
    fl=u(s+0x14)
    if fl&1:L.append((m[s+0x18],fl>>28,s))
    s=u(s+4)
for p,t,s in sorted(L):
    fl=u(s+0x14);base=(p,hex(t),hex(u(s+8)),hex(fl),'clip',U('4h',s+0xc))
    if t in(8,10):
        d=u(s+0x28);print(*base,'타일',U('4H',d+8),'scr',U('2h',s+0x22),'z',U('h',s+0x26),'pos',U('2h',s+0x30))
    elif t==0:
        if m[s+0x1d]!=255:print(*base,'그림',m[s+0x1b],m[s+0x1d],'pos',U('2h',s+0x4a),U('2h',s+0x6c))
    else:print(*base,m[s+0x18:s+0x40].hex(' ',2))
c=0
for k in range(256):
    a=u(0x1090f20+4*k);n=0;T={}
    while a and n<3000:ty=u(a+4);T[ty]=T.get(ty,0)+1;a=u(a);n+=1
    if n:print('OT',k,T)
