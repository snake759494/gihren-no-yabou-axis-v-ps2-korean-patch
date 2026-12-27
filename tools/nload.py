import re,os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','trans')
def load(n,end=None):
    o={};i=None
    for l in open(os.path.join(R,n+'.txt'),encoding='utf8'):
        l=l.rstrip('\n')
        if not l:continue
        m=re.match(r'(\d{4,5}) (.+)$',l)
        if m:
            j=int(m[1])
            if n in('mech','area') and i is not None and j!=i+1:print('어긋남',n,j,'기대',i+1,l)
            i,l=j,m[2]
        else:i+=1
        if i in o:print('중복',n,i)
        o[i]=l
    return o
if __name__=='__main__':
    for n in('char','area','mech','plan'):
        try:o=load(n);print(n,len(o),min(o),max(o))
        except FileNotFoundError:pass
