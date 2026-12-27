"""PCSX2용 16:9 와이드 패치(pnach) 생성: python tools/widescreen.py  → ../PCSX2_16-9
게임이 전부 2D 라서 그리기 목록을 후처리한다(원리는 tools/wide.py). 한글판·일본어 원본 모두 같은 내용."""
import struct,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import wide
JI='../Kidou Senshi Gundam - Gihren no Yabou - Axis no Kyoui V (Japan).iso';KI='../기렌의 야망 액시즈의 위협 V (한글).iso'
def crc(d):
    r=0
    for (x,) in struct.iter_unpack('<I',d[:len(d)//4*4]):r^=x
    return r
def elf_of(path):
    f=open(path,'rb')
    def sec(l,n):f.seek(l*2048);return f.read(n*2048)
    p=sec(16,1);d=sec(struct.unpack_from('<I',p,158)[0],(struct.unpack_from('<I',p,166)[0]+2047)//2048)
    i=d.find(b'SLPS_259.14')-33;l,=struct.unpack_from('<I',d,i+2);n,=struct.unpack_from('<I',d,i+10)
    return sec(l,(n+2047)//2048)[:n]
def make(iso,out,title):
    d=elf_of(iso)
    for a,o in wide.SITES.items():assert struct.unpack_from('<I',d,a-0xff000)[0]==o,hex(a)
    t='gametitle=%s (SLPS-25914)\n\n[Widescreen 16:9]\ngsaspectratio=16:9\ndescription=Windows, text and portraits keep their proportions in 16:9\n'%title
    t+=''.join('patch=1,EE,%08X,word,%08X\n'%w for w in wide.words())
    p='%s/SLPS-25914_%08X.pnach'%(out,crc(d));open(p,'w',newline='\n').write(t);print(p,len(wide.words()));return p
if __name__=='__main__':
    o='../PCSX2_16-9';os.makedirs(o,exist_ok=True)
    for f in os.listdir(o):
        if f.endswith('.pnach'):os.remove(o+'/'+f)
    make(KI,o,'Gihren no Yabou - Axis no Kyoui V (Korean)');make(JI,o,'Gihren no Yabou - Axis no Kyoui V (Japan)')
