"""손대지 않은 그림 전수 목록 -> out/audit.pkl {(파일, 경로/조각)...}"""
import sys,os,pickle,hashlib,collections;sys.path.insert(0,'tools');import tx,mkd,sd0,pset
from concurrent.futures import ProcessPoolExecutor
def imgs(o):
    """모든 그림: (키, 크기, 화소해시)"""
    R=[]
    for z in tx.imgs(o):R.append((('T',)+z[0],z[2],hashlib.md5(tx.pix(o,z[1],z[2]).tobytes()).hexdigest()[:12]))
    try:
        for p,b in pset.allp(o):
            D=pset.parse(o,b)
            for j,t in enumerate(D['tex']):
                for n,q in enumerate(t):
                    if q[2][:2]==b'TX':ti=tx.tinfo(q[2],0);R.append((('P',)+p+(j,n),ti,hashlib.md5(q[2]).hexdigest()[:12]))
    except Exception as e:R.append((('ERR',str(e)[:40]),None,None))
    return R
N=None
def f(i):
    global N
    d=mkd.get(i)
    if d[:3]!=b'SD0':return i,None
    if N is None:N=pickle.load(open('out/new.pkl','rb'))
    a=imgs(sd0.dec(d))
    if i in N:
        b={(k):h for k,_,h in imgs(sd0.dec(N[i]))};return i,[(k,t,h,b.get(k)!=h) for k,t,h in a]
    return i,[(k,t,h,False) for k,t,h in a]
if __name__=='__main__':
    R={}
    with ProcessPoolExecutor(10) as ex:
        for i,r in ex.map(f,range(10803),chunksize=60):R[i]=r
    pickle.dump(R,open('out/audit.pkl','wb'));S=collections.Counter();u=set()
    for i,r in R.items():
        if r is None:S['SD0아님']+=1;continue
        if not r:S['그림없음']+=1
        for k,t,h,c in r:
            S['바뀜' if c else 'ERR' if t is None else '그대로']+=1
            if not c and t:u.add(h)
    print(S,'그대로인 고유 그림',len(u))
    g=[]
    for i in range(10803):
        if R[i] is None:continue
        s=tuple(sorted(collections.Counter((k[0],t and t[0],t and t[1]) for k,t,h,c in R[i] if not c).items(),key=str));s=s if len(s)<5 else (len(s),)
        s=str(s)[:110]
        if g and g[-1][2]==s:g[-1][1]=i
        else:g.append([i,i,s])
    print(len(g))
    open('out/audit.txt','w',encoding='utf8').write('\n'.join('%d-%d %s'%tuple(x) for x in g))
