import pickle,numpy as np
C=pickle.load(open('out/end.pkl','rb'));G={}
for i,p,c in C:G.setdefault((i,p[0]),[]).append((p[1],c.astype(int)))
def lines(t):
    r=t.max(1)>6;L=[];s=None
    for j,v in enumerate(list(r)+[False]):
        if v and s is None:s=j
        if not v and s is not None:L.append([s,j]);s=None
    # 가로획 분리 조각(ー 등) 합치기
    M=[]
    for a,b in L:
        if M and b-M[-1][0]<=24 and a-M[-1][1]<6:M[-1][1]=b
        else:M.append([a,b])
    return M
out={}
for k,L in G.items():
    n=0;seq=[];info=[]
    for j,(p,c) in enumerate(L):
        ln=lines(c);rep=0
        if j:
            a=L[j-1][1];best=(9,0)
            for v in range(3,min(len(a),len(c))*2//3):
                A=a[-v:];B=c[:v]
                t=(A+B).sum()
                if t<2000:continue
                s=np.abs(A-B).sum()/t
                if s<best[0]:best=(s,v)
            if best[0]<.45:
                v=best[1];rep=sum(1 for q in lines(a) if q[1]>len(a)-v+3)
            info.append((round(float(best[0]),2),best[1],rep))
        ix=list(range(n-rep,n-rep+len(ln)));n=ix[-1]+1 if ix else n
        seq.append((p,[(a,b,x) for (a,b),x in zip(ln,ix)]))
    out[k]=(n,seq);print(k,n,info,[len(s[1]) for s in seq])
pickle.dump(out,open('out/endmap.pkl','wb'))
