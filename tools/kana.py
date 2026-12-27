"""반각 이름 번역: 사전(trans/kana.txt)+인물표(trans/char.txt)"""
import sys,os,re;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import iso,mkd,sd0,names
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));BASE=names.BASE
def load(e):
    D={}
    for l in open(W+'/trans/kana.txt',encoding='utf8'):
        if l[0]=='#':continue
        for p in l.split():
            k,v=p.split('=');assert k not in D or D[k]==v,(k,v,D[k]);D[k]=v
    m=e[0x2d9f00-BASE:0x2dce64-BASE];L=[x.group().decode('cp932') for x in re.finditer(rb'[^\0]+',m)]
    C=[c for c in L[:L.index('*〈원문〉[〈원문〉]')][::-1] if not re.search(r'\[(〈원문〉|〈원문〉|〈원문〉|Z|ZZ|〈원문〉|〈원문〉)',c) and c!='----']
    K=[]
    for l in open(W+'/trans/char.txt',encoding='utf8'):
        k=re.sub(r'^\d+ ','',l.rstrip('\n'))
        if k not in K:K.append(k)
    assert len(C)==len(K),(len(C),len(K))
    F={}
    for c,k in zip(C,K):
        a=c.split('･');b=k.split(' ')
        if len(a)==len(b):
            for x,y in zip(a,b):
                if re.fullmatch('[ｦ-ﾟ]+',x) and x not in D:
                    if F.setdefault(x,y)!=y:print('다름',x,F[x],y)
    F.update(D);return F
