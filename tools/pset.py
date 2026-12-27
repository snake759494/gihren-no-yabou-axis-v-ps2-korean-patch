"""PSET/PTN 스프라이트 묶음"""
import struct,numpy as np,tx
def cdec(d,a):
    cs,ds=struct.unpack_from('<II',d,a+4);o=bytearray();p=a+12
    while len(o)<ds:
        z,n=d[p],d[p+1];o+=bytes(z)+d[p+2:p+2+n];p+=2+n
    return bytes(o[:ds])
def cenc(b):
    o=bytearray();p=0;n=len(b)
    while p<n:
        z=0
        while p<n and z<255 and b[p]==0:z+=1;p+=1
        q=p
        while p<n and p-q<255 and not(b[p]==0 and (p+1>=n or b[p+1]==0)):p+=1
        o+=bytes([z,p-q])+b[q:p]
    o+=bytes(4-len(o)%4)     # 원본처럼 끝에 0을 1~4개 붙여 길이를 4의 배수로
    return b'CMP0'+struct.pack('<II',len(o)+12,n)+bytes(o)
def parse(o,b):
    """-> dict(B 기준, spr=[[(w,h,u,v,dx,dy)]], tex=[[(절대위치, 종류, TX바이트)]], pal=[절대위치])"""
    m=bytes(o[b:b+4]);h=12;n1,n2=o[b+h],o[b+h+1];B=b+h;q=(2+n1+3)//4*4 if n2 else 4
    if not n2:n2=n1;ix=0
    else:ix=1
    small=m==b'PTN\0' or o[b+6]==0x31
    po,to=struct.unpack_from('<II',o,B+q);S=B+q+8
    spr=[]
    for x in struct.unpack_from('<%dH'%n1,o,S):
        n,=struct.unpack_from('<H',o,S+x);L=[]
        for k in range(n):
            if small:w,hh,u,v,dx,dy=struct.unpack_from('<BBBBhh',o,S+x+2+8*k)
            else:w,hh,u,v,dx,dy=struct.unpack_from('<HHHHhh',o,S+x+2+12*k)
            L.append((w,hh,u,v,dx,dy))
        spr.append(L)
    tex=[]
    for t in struct.unpack_from('<%dI'%n2,o,B+to):
        a=B+to+t;k,=struct.unpack_from('<I',o,a);L=[]
        for x in struct.unpack_from('<%dI'%(k//4),o,a):
            c=a+x;z=bytes(o[c:c+4])
            if z==b'CMP0':L.append((c,'C',cdec(o,c)))
            elif z==b'TX\0\0':L.append((c,'T',bytes(o[c:c+struct.unpack_from('<I',o,c+4)[0]])))
            else:L.append((c,z,b''))
        tex.append(L)
    P=B+po;k,=struct.unpack_from('<I',o,P)
    pal=[P+x for x in struct.unpack_from('<%dI'%(k//4),o,P)]
    return dict(idx=list(o[B+2:B+2+n1]) if ix else list(range(n1)),small=small,spr=spr,tex=tex,pal=pal,m=m,B=B,to=B+to,po=P,S=S)
def img(o,D,j,k=0,p=0):
    t=D['tex'][j][k][2];ti=tx.tinfo(t,0)
    return tx.rgb(t+bytes(64),0,ti,None) if p is None else tx.pal(o,D['pal'][p])[:,:3],tx.pix(t+bytes(64),0,ti),ti
def allp(o):
    if o[:4]==b'PSET':yield (),0
    elif o[:4]==b'MRG\0':
        for m,b,e,p in tx.walk(o):
            if m in(b'PTN\0',b'PSET'):yield p,b
def rebuild(o,b,new,neww={}):
    """new={텍스처번호: 새 TX 바이트}, neww={스프라이트번호:(폭)} -> 새 PSET 바이트"""
    D=parse(o,b);sz,=struct.unpack_from('<I',o,b+8);B,to,po=D['B']-b,D['to']-b,D['po']-b;old=bytes(o[b:b+sz])
    off=[t[0][0]-b-4 for t in D['tex']];ends=off[1:]+[po];h=bytearray(old[:to]);n=len(off);T=bytearray(4*n);body=bytearray()
    for j in range(n):
        struct.pack_into('<I',T,4*j,4*n+len(body))
        if j in new:
            assert len(D['tex'][j])==1;t=new[j];c=cenc(t);t+=bytes(-len(t)%4);c=c if len(c)<len(t) else t
            body+=struct.pack('<I',4)+c
        else:
            body+=old[off[j]:ends[j]]
    r=h+T+body;r+=bytes(-len(r)%4);q=B+((2+o[b+12]+3)//4*4 if o[b+13] else 4);struct.pack_into('<I',r,q,len(r)-B);r+=old[po:]
    for j,w in neww.items():
        x,=struct.unpack_from('<H',r,D['S']-b+2*j);assert not D['small'];struct.pack_into('<H',r,D['S']-b+x+2,w)
    struct.pack_into('<I',r,8,len(r));return bytes(r)
def mrgset(o,b,e,ch):
    """ch={경로:새 바이트} 로 MRG를 다시 짬"""
    if () in ch:return ch[()]
    K=tx.kids(o,b,e);out=bytearray(o[b:K[0][0]]);
    for k,(x,y) in enumerate(K):
        sub={p[1:]:v for p,v in ch.items() if p[0]==k};s=mrgset(o,x,y,sub) if sub else bytes(o[x:y]);s+=bytes(-len(s)%4)
        struct.pack_into('<I',out,12+4*k,len(out));out+=s
    struct.pack_into('<I',out,4,len(out));return bytes(out)
