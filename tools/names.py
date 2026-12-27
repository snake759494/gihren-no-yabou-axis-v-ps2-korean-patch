"""ELF·시나리오 안의 반각 가나 이름(글자판 1101로 찍는 문자열) 찾기"""
import sys,os,re,struct;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import iso,mkd,sd0
BASE=0xff000
P=re.compile(rb'[\x21-\x7e\xa1-\xdf][\x20-\x7e\xa1-\xdf]*')
def z(e,a,n=None):
    q=a
    while e[q]:q+=1
    return bytes(e[a:q])
def elf_items(e):
    """(종류, 파일 위치, 들어갈 최대 바이트(끝 0 제외), 원문)"""
    R=[]
    for a in range(0x24cfa4,0x24cfa4+0x50*567,0x50):R.append(('U',a-BASE,None,z(e,a-BASE)))
    for k in range(1331):R.append(('W',0x2b7569+24*k-BASE,None,z(e,0x2b7569+24*k-BASE)))
    for k,a,b in(('F',0x2b4a00,0x2b4a80),('S',0x2b4cf0,0x2b5458),('D',0x2bf3e0,0x2c3a40),('R',0x2c5a50,0x2c5b20),('T',0x2c5ba0,0x2c5be0),('M',0x2c7790,0x2c77a0),('E',0x2cb6d0,0x2cb850),('E',0x2cb850,0x2cb980),('A',0x2d3180,0x2d3318),('N',0x2d9f00,0x2dce68)):
        for x in re.finditer(rb'[^\0]+',e[a-BASE:b-BASE]):
            s=x.group();q=a-BASE+x.start()
            if len(re.findall(rb'[\xa6-\xdf]',s))<1 or not P.fullmatch(s):continue
            if q%4:continue
            n=len(s)
            while e[q+n]==0 and (q+n+1)%4:n+=1
            R.append((k,q,n,s))
    a=e.find('〈원문〉'.encode('cp932')+b'\0',0x2c5ba0-BASE);R.append(('T',a,7,z(e,a)))
    return [x for x in R if x[3]]
def words(s):return re.findall('[ｦ-ﾟ]+',s.decode('cp932'))
if __name__=='__main__':
    e=iso.get('SLPS_259.14');R=elf_items(e);D={}
    for k,a,n,s in R:
        for w in words(s):D.setdefault(w,set()).add(k)
    for i in(24,132):
        o=sd0.dec(mkd.get(i))
        for x in re.finditer(rb'[\x21-\x7e\xa1-\xdf][\x20-\x7e\xa1-\xdf]*[\xa6-\xdf][\x20-\x7e\xa1-\xdf]*(?=\0)',o[11000:]):
            if len(x.group())>2:
                for w in words(x.group()):D.setdefault(w,set()).add('Z')
    print(len(R),len(D));G={}
    for w,k in D.items():G.setdefault(''.join(sorted(k)),[]).append(w)
    for k in sorted(G):print(k,len(G[k]),' '.join(G[k]))
