import sys,struct,wave;sys.path.insert(0,'tools');import pss,numpy as np
from numba import njit
d=open('mov/MOVIE00.PSS','rb').read();a=b''.join(d[x[7]+4:x[7]+x[8]] for x in pss.parse(d) if x[0]=='pes' and x[2]==0xbd)
fmt,rate,ch,il=struct.unpack_from('<IIII',a,8);b=a[40:];n=len(b)//(il*ch);A=np.frombuffer(b,np.uint8,n*il*ch).astype(np.int64).reshape(n,ch,il)
F=np.array([[0,0],[60,0],[115,-52],[98,-55],[122,-60]],np.int64)
@njit
def vag(x,F):
    o=np.zeros(len(x)//16*28,np.float64);p=0.;q=0.;w=0
    for k in range(len(x)//16):
        i=k*16;sh=int(x[i])&15;f=int(x[i])>>4
        if f>4:f=4
        for j in range(28):
            v=int(x[i+2+j//2])
            v=v>>4 if j&1 else v&15
            if v>7:v-=16
            t=v*4096.0/(1<<sh)+(p*F[f,0]+q*F[f,1])/64;q=p;p=t;o[w]=t;w+=1
    return o
s=[vag(A[:,c].reshape(-1),F).clip(-32768,32767).astype(np.int16) for c in range(ch)]
m=(s[0].astype(float)+s[1])/65536;m=m[:len(m)//3*3].reshape(-1,3).mean(1).astype(np.float32);np.save('mov/m16.npy',m);print(len(m)/16000,np.abs(m).mean())
