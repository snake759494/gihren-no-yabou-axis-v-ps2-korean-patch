"""SD0 압축: dec(bytes)->bytes, enc(bytes)->bytes"""
import numpy as np,struct
from numba import njit
@njit(cache=True)
def _dec(s,p,o):
    n=len(o);q=0;S=len(s)
    while q<n:
        if p>=S:return -1
        f=s[p];p+=1
        for b in range(8):
            if q>=n:break
            if f>>b&1:
                if p+2>=S+1:return -1
                a=int(s[p]);v=int(s[p+1]);p+=2;k=a&15
                if k==2:
                    l=(v<<4|a>>4)+18
                    if p+l>S:return -1
                    for i in range(l):
                        if q>=n:break
                        o[q]=s[p];q+=1;p+=1
                elif k==1:
                    for i in range((a>>4)+3):
                        if q>=n:break
                        o[q]=v;q+=1
                else:
                    d=v<<4|a>>4
                    if k==0:l=int(s[p])+16;p+=1
                    else:l=k
                    if d==0 or d>q:return -1
                    for i in range(l):
                        if q>=n:break
                        o[q]=o[q-d];q+=1
            else:
                if p>=S:return -1
                o[q]=s[p];q+=1;p+=1
    return p
def dec(d):
    if d[:4]!=b'SD0\0':raise ValueError('SD0 아님')
    cs,ds=struct.unpack_from('<II',d,4);o=np.zeros(ds,np.uint8)
    p=_dec(np.frombuffer(d,np.uint8),12,o)
    if p<0:raise ValueError('해제 오류')
    return o.tobytes()
@njit(cache=True)
def _enc(s,out,depth):
    # 최적 분할(비용 1/8바이트): 글자 9, 일치 17(3~15)/25(16~271), 반복 17(3~18), 날것 구간 17+8n(18~4113)
    n=len(s);HS=1<<16;head=np.full(HS,-1,np.int64);prev=np.full(n+1,-1,np.int64);INF=1<<60
    C=np.full(n+1,INF,np.int64);T=np.zeros(n+1,np.int8);LN=np.zeros(n+1,np.int32);DD=np.zeros(n+1,np.int32);C[0]=0
    dq=np.zeros(n+1,np.int64);qa=0;qb=0;r=0
    for p in range(n+1):
        if p>=18:
            i=p-18;v=C[i]-8*i
            while qb>qa and C[dq[qb-1]]-8*dq[qb-1]>=v:qb-=1
            dq[qb]=i;qb+=1
            while p-dq[qa]>4113:qa+=1
            j=dq[qa];c=C[j]+17+8*(p-j)
            if c<C[p]:C[p]=c;T[p]=3;LN[p]=p-j
        if p==n:break
        b=C[p]
        if b+9<C[p+1]:C[p+1]=b+9;T[p+1]=0;LN[p+1]=1
        if r>1:r-=1
        else:
            r=1
            while p+r<n and r<4096 and s[p+r]==s[p]:r+=1
        for l in range(3,min(r,18)+1):
            if b+17<C[p+l]:C[p+l]=b+17;T[p+l]=1;LN[p+l]=l
        if p+2<n:
            h=(int(s[p])<<8^int(s[p+1])<<4^int(s[p+2])*31)&0xffff;c=head[h];k=0;bl=2
            while c>=0 and p-c<=4095 and k<depth:
                if p+bl<n and s[c+bl]==s[p+bl]:
                    l=0
                    while p+l<n and l<271 and s[c+l]==s[p+l]:l+=1
                    if l>bl:
                        for m in range(bl+1,l+1):
                            w=b+(17 if m<16 else 25)
                            if w<C[p+m]:C[p+m]=w;T[p+m]=2;LN[p+m]=m;DD[p+m]=p-c
                        bl=l
                    if bl>=271:break
                c=prev[c];k+=1
            prev[p]=head[h];head[h]=p
    k=0;p=n
    while p>0:dq[k]=p;k+=1;p-=LN[p]
    w=0;fb=8;fp=0;p=0
    for z in range(k-1,-1,-1):
        e=dq[z];t=T[e];l=LN[e]
        if fb==8:fp=w;out[w]=0;w+=1;fb=0
        if t==0:out[w]=s[p];w+=1
        else:
            out[fp]|=1<<fb
            if t==1:out[w]=(l-3)<<4|1;out[w+1]=s[p];w+=2
            elif t==3:
                q=l-18;out[w]=(q&15)<<4|2;out[w+1]=q>>4;w+=2
                for i in range(l):out[w]=s[p+i];w+=1
            else:
                bd=DD[e]
                if l>=16:out[w]=(bd&15)<<4;out[w+1]=bd>>4;out[w+2]=l-16;w+=3
                else:out[w]=(bd&15)<<4|l;out[w+1]=bd>>4;w+=2
        p=e;fb+=1
    return w
def enc(d,depth=192):
    s=np.frombuffer(d,np.uint8);out=np.zeros(len(s)*9//8+64,np.uint8);w=_enc(s,out,depth);w+=-w%4
    r=b'SD0\0'+struct.pack('<II',w+12,len(d))+out[:w].tobytes()
    return r
