import sys;sys.path.insert(0,'tools');import mkd,sd0,pset,tx,collections
for f in map(int,sys.argv[1:]):
    o=sd0.dec(mkd.get(f))
    for p,b in pset.allp(o):
        try:D=pset.parse(o,b)
        except Exception as e:print(f,p,'오류',e);continue
        T=[[(k,tx.tinfo(t,0)) for c,k,t in q] for q in D['tex']]
        print(f,p,D['m'],'spr',len(D['spr']),'조각수',sorted({len(s) for s in D['spr']}),'tex',len(T),str(T[:3])[:200],'pal',len(D['pal']),'대응',D['idx'][:5],'크기',len(o),flush=True)
