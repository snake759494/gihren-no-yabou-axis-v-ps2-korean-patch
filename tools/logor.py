import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import tx,mkd,sd0,mp,struct,numpy as np
from PIL import Image
def comp(o):
    """-> (합친 그림, 맵 위치, 타일크기, 맵w, 맵h, TX위치)"""
    W=list(tx.walk(o));b=W[2][1];t=W[1][1]
    if W[2][0]==b'MP16':
        mw,mh=struct.unpack_from('<HH',o,b+8);q=b+12;s=16
    else:mw,mh=struct.unpack_from('<HH',o,b+8);q=b+20;s=struct.unpack_from('<H',o,b+16)[0]
    ti=tx.tinfo(o,t);x=tx.pix(o,t,ti);n=ti[0]//s;m=np.frombuffer(bytes(o[q:q+2*mw*mh]),'<u2').reshape(mh,mw)&0x3ff
    c=np.zeros((mh*s,mw*s),np.uint8)
    for y in range(mh):
        for z in range(mw):
            k=m[y,z];a=x[k//n*s:k//n*s+s,k%n*s:k%n*s+s];c[y*s:y*s+a.shape[0],z*s:z*s+a.shape[1]]=a
    return c,q,s,mw,mh,t
