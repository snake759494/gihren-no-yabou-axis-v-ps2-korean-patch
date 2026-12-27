import sys,os,re,pickle;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import mkd,sd0
from multiprocessing import Pool
J=re.compile(rb'(?:[\x81-\x84\x88-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]){3,}')
def one(i):
    d=mkd.get(i)
    if d[:4]!=b'SD0\0':return i,len(d),d[:16],-1,0,b'',''
    try:o=sd0.dec(d)
    except Exception as e:return i,0,b'',-2,0,b'',str(e)
    n=0;s=b''
    kana=0
    for m in J.finditer(o):
        t=m[0]
        k=sum(1 for q in range(0,len(t)-1,2) if t[q] in(0x82,0x83))
        if k*2>=len(t)//2*0.6:
            n+=len(t)
            if len(s)<60:s+=t[:40]+b'|'
    return i,len(o),o[:16],len(d),n,s,''
if __name__=='__main__':
    with Pool(8) as p:R=p.map(one,sorted(mkd.files),chunksize=40)
    pickle.dump(R,open('out/scan.pkl','wb'))
