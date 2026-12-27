"""dis.py 시작 끝(16진) : out/ee.bin 역어셈블, 함수 검색 도우미"""
import sys,struct,re
from capstone import *
m=open('out/ee.bin','rb').read();md=Cs(CS_ARCH_MIPS,CS_MODE_MIPS64|CS_MODE_LITTLE_ENDIAN);md.skipdata=True
def dis(a,b):
    out=[];h=None
    for i in range(a,b,4):
        w=m[i:i+4];L=list(md.disasm(w,i));v=struct.unpack('<I',w)[0];t=L[0].mnemonic+' '+L[0].op_str if L and L[0].mnemonic!='.byte' else '.word %08x'%v
        out.append('%x: %s'%(i,t))
    return out
def callers(f):
    w=struct.pack('<I',(3<<26)|(f>>2));return [x.start() for x in re.finditer(re.escape(w),m[:0x24c000]) if x.start()%4==0]
if __name__=='__main__':print('\n'.join(dis(int(sys.argv[1],16),int(sys.argv[2],16))))
