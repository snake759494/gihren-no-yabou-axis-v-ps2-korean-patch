"""TX/PL 그림 찾기·풀기·만들기. imgs(o) -> [(경로, tx위치, w, h, bpp, pl위치)]"""
import struct,numpy as np
def kids(o,b,e):
    n,=struct.unpack_from('<I',o,b+8)
    if n>4000:return []
    of=[b+x for x in struct.unpack_from('<%dI'%n,o,b+12)]
    return list(zip(of,of[1:]+[e]))
def tinfo(o,a):
    sz,w,h=struct.unpack_from('<IHH',o,a+4);d=sz-12
    if not w or not h:return None
    for bpp in(4,8,16):
        for al in(1,2,4,8,16,32):
            st=-(-w//al)*al
            if st*h*bpp//8==d:return w,h,bpp,st
    return None
def walk(o,b=0,e=None,path=()):
    """잎(종류, 시작, 끝, 경로)"""
    if e is None:e=len(o)
    if o[b:b+4]==b'MRG\0':
        for k,(x,y) in enumerate(kids(o,b,e)):yield from walk(o,x,y,path+(k,))
    else:yield bytes(o[b:b+4]),b,e,path
def imgs(o):
    L=list(walk(o));R=[]
    for j,(m,b,e,p) in enumerate(L):
        if m!=b'TX\0\0':continue
        t=tinfo(o,b)
        same=[k for k in range(len(L)) if L[k][3][:-1]==p[:-1] and L[k][0]==b'PL\0\0']
        pl=None
        if same:
            before=[k for k in same if k<j];after=[k for k in same if k>j]
            first=min(k for k in range(len(L)) if L[k][3][:-1]==p[:-1] and L[k][0] in(b'PL\0\0',b'TX\0\0'))
            pl=(max(before) if before else min(after)) if L[first][0]==b'PL\0\0' else (min(after) if after else max(before))
        R.append((p,b,t,L[pl][1] if pl is not None else None))
    return R
def pal(o,a):
    n,=struct.unpack_from('<I',o,a+8);n=min(n,256)
    c=np.frombuffer(o,'<u2',n,a+12).astype(int);r=np.stack([(c&31)*255//31,(c>>5&31)*255//31,(c>>10&31)*255//31,(c>>15)*255],1).astype(np.uint8)
    return r
def pix(o,a,t):
    w,h,bpp,st=t;o=o if a+12+st*h*bpp//8<=len(o) else o+bytes(4096);d=np.frombuffer(o,np.uint8,st*h*bpp//8,a+12)
    if bpp==4:d=np.stack([d&15,d>>4],1).reshape(-1)
    if bpp==16:d=np.frombuffer(o,'<u2',st*h,a+12)
    return d.reshape(h,st)[:,:w]
def rgb(o,a,t,p):
    x=pix(o,a,t)
    if t[2]==16:
        c=x.astype(int);return np.stack([(c&31)*8,(c>>5&31)*8,(c>>10&31)*8],2).astype(np.uint8)
    if p is None:c=np.repeat(np.linspace(0,255,16 if t[2]==4 else 256).astype(np.uint8)[:,None],3,1)
    else:c=pal(o,p)[:,:3]
    if len(c)<256:c=np.vstack([c,np.zeros((256-len(c),3),np.uint8)])
    return c[x]
