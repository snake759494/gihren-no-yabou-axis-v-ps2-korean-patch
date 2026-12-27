"""ZZZPS2.MIF/MKD 묶음 읽기: files[id]=(절대 섹터, 최대 크기, 끝값)"""
import struct,os,sys,mmap
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import iso
M=iso.get('ZZZPS2.MIF');L={n:(l,s) for n,l,s in iso.ls()}
_f=open(iso.SRC,'rb');mm=mmap.mmap(_f.fileno(),0,access=mmap.ACCESS_READ)
files={}
k=0;R=[]
while 1:
    a,b,sec,off=struct.unpack_from('<HHII',M,12*k)
    if a==0xffff:break
    R.append((a,b,sec,off));k+=1
for k,(a,b,sec,off) in enumerate(R):
    base=L['ZZZPS2%d.MKD'%k][0]
    for i in range(a,b+1):
        s,x=struct.unpack_from('<HH',M,off+4*(i-a));s2,_=struct.unpack_from('<HH',M,off+4*(i-a+1))
        files[i]=(base+s,(s2-s)*2048,x)
def get(i):
    s,n,x=files[i];return mm[s*2048:s*2048+n]
if __name__=='__main__':
    print(R)
