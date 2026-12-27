"""한글 글 배치·그리기 공용"""
import os,functools
from PIL import Image,ImageDraw,ImageFont
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')
@functools.lru_cache(None)
def font(n,s):return ImageFont.truetype(os.path.join(R,'work/fonts' if n in('Bd','Eb','Hv','Rg') else '',{'Bd':'NanumSquareNeo-cBd','Eb':'NanumSquareNeo-dEb','Hv':'NanumSquareNeo-eHv','Rg':'NanumSquareNeo-bRg','HB':'SeoulHangangB','HE':'SeoulHangangEB','HM':'SeoulHangangM'}[n]+'.ttf'),s)
@functools.lru_cache(None)
def adv(n,s,c):return font(n,s).getlength(c)
def tw(t,n='Bd',s=21):return sum(adv(n,s,c) for c in t)
NOB='、。,.!?…)]】」』>~·:;'
def wrap(t,W,n='Bd',s=21):
    out=[]
    for para in t.split('\n'):
        line='';
        for w in para.split(' '):
            q=w if not line else line+('' if w[0:1] in'【「' and w or line[-1] in'】」' else ' ')+w
            if tw(q,n,s)<=W:line=q;continue
            if line and tw(w,n,s)<=W:out.append(line);line=w;continue
            if line:out.append(line);line=''
            for c in w:   # 한 줄보다 긴 낱말
                if tw(line+c,n,s)>W and c not in NOB:out.append(line);line=''
                line+=c
        out.append(line)
    return out
CO=[1,.96,.92,.88,.84]
def fit(t,W,rows,n='Bd',s=21):
    """-> (줄목록, 가로배율) 또는 (줄목록,0)=넘침"""
    for c in CO:
        L=wrap(t,W/c,n,s)
        if len(L)<=rows:return L,c
    return L,0
