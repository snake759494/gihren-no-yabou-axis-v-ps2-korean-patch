"""빌드된 ISO를 차례로 되읽어 검사: 색인, 바뀐 파일은 만든 자료와 같고 풀리며, 나머지 파일은 원본과 같은지"""
import sys,os,struct,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import mkd,sd0,build,iso
from concurrent.futures import ThreadPoolExecutor
A=open(iso.SRC,'rb');B=open(build.OUT,'rb');t=time.time();CH=1<<24
def rd(f,l,n):f.seek(l*2048);return f.read(n)
b0,n=mkd.L['ZZZPS2.MIF'];M=rd(B,b0,n);N=build.loadN();bad=[];big=[];cnt=0
def chk(a):
    i,d,o=a;z=sd0.dec(d);y=sd0.dec(o);return i,len(z)-len(y),z==y
with ThreadPoolExecutor(4) as ex:
    for k,(a,b,sec,off) in enumerate(mkd.R):
        l,n=mkd.L['ZZZPS2%d.MKD'%k];X=ex.submit(rd,A,l,n);Y=ex.submit(rd,B,l,n);X=memoryview(X.result());Y=memoryview(Y.result());J=[]
        for i in range(a,b+1):
            s,x=struct.unpack_from('<HH',M,off+4*(i-a));s2,_=struct.unpack_from('<HH',M,off+4*(i-a+1));p,p_=struct.unpack_from('<HH',mkd.M,off+4*(i-a));p2,_=struct.unpack_from('<HH',mkd.M,off+4*(i-a+1))
            d=Y[s*2048:s2*2048];o=X[p*2048:p2*2048];cnt+=1
            if i in N:
                c=len(N[i])
                if bytes(d[:c])!=N[i][:4]+struct.pack('<I',c)+N[i][8:] or (c%2048 or 2048)!=x or -(-c//2048)!=s2-s:bad.append(('자료',i))
                J.append((i,bytes(d),bytes(o)))
            elif d!=o or x!=p_:bad.append(('원본과 다름',i))
        for i,w,same in ex.map(chk,J):
            if w:big.append((i,w))
            if same:bad.append(('안 바뀜',i))
        print(k,round(time.time()-t),end=' ',flush=True)
print('\n파일',cnt,'바뀐',len(N),'문제',bad,'\n크기 다름',len(big),big[-6:])
for n,l,s in iso.ls():
    if 'ZZZPS2' in n:continue
    q=0;A.seek(l*2048);B.seek(l*2048);same=True
    while q<s:
        m=min(CH,s-q);same&=A.read(m)==B.read(m);q+=m
    print(n,same,end='; ')
print(round(time.time()-t))
