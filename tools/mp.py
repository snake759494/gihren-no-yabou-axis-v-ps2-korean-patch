"""MP20 타일 맵: 풀기/그리기"""
import struct,numpy as np,tx
def info(o,b):
    sz,mw,mh,tw,th,pw,ph=struct.unpack_from('<IHHHHHH',o,b+4)
    return mw,mh,tw,th,pw,ph,np.frombuffer(bytes(o[b+20:b+20+2*mw*mh]),'<u2').reshape(mh,mw)
def comp(o,bm,bt):
    mw,mh,tw,th,pw,ph,m=info(o,bm);t=tx.pix(o,bt,tx.tinfo(o,bt));c=np.zeros((mh*ph,mw*pw),t.dtype)
    for y in range(mh):
        for x in range(mw):
            k=m[y,x]&0x3fff;c[y*ph:y*ph+ph,x*pw:x*pw+pw]=t[k//tw*ph:k//tw*ph+ph,k%tw*pw:k%tw*pw+pw]
    return c
