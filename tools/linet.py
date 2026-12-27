"""대사 줄 표 찾기: find(o, k) -> (줄표 경로, 시작, 끝, [칸 수]) 또는 None"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import tx
def find(o,k,W=None,Z=None):
    W=W or list(tx.walk(o));Z=Z or tx.imgs(o);t=Z[k][1];j=[a for a,w in enumerate(W) if w[1]==t][0];p=W[j][3][:-1]
    S=[w for w in W if w[3][:-1]==p]
    a=S.index(W[j])
    if a+2>=len(S) or S[a+1][0]!=b'PL\0\0' or not p:return None
    m,b,e,q=S[a+2];n=o[b]
    if not 1<=n<=30 or b+1+n>e or e-b>40:return None
    return q,b,e,list(o[b+1:b+1+n])
