"""chk.py 배치번호 — 번역 파일의 빠짐·넘침·일본어 잔존을 검사"""
import sys,re,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import kr
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','trans')
def rd(p):
    o={};k=None
    for l in open(p,encoding='utf-8-sig'):
        l=l.rstrip('\r\n');m=re.match(r'@(\d+)(?:\|(.*))?$',l)
        if m:k=int(m[1]);o[k]=[m[2] or '',[]]
        elif k is not None:o[k][1].append(l)
    return {k:(h,'\n'.join(v).strip('\n')) for k,(h,v) in o.items()}
if __name__=='__main__':
    n=sys.argv[1];a=rd(f'{T}/b{n}.txt');b=rd(f'{T}/k{n}.txt') if os.path.exists(f'{T}/k{n}.txt') else {};bad=0
    miss=[k for k in a if k not in b or not b[k][1]];print('전체',len(a),'번역',len(b),'빠짐',len(miss),miss[:20])
    ex=[k for k in b if k not in a]
    if ex:print('없는 번호',ex[:20])
    for k,(h,s) in b.items():
        if k not in a:continue
        W,r=map(int,re.search(r'(\d+)x(\d+)$',a[k][0]).groups())
        if re.search('[\u3040-\u30fa\u30fc-\u30ff\u4e00-\u9fff]',s):print(f'@{k} 일본어·한자 남음: {s[:60]}');bad+=1
        L,c=kr.fit(s,W*22,r)
        if not c:print(f'@{k} 넘침: {r}줄 자리에 {len(L)}줄 → 약 {sum(map(len,L[r:]))+1}자 줄일 것: {s}'.replace('\n','/'));bad+=1
    print('문제',bad)
