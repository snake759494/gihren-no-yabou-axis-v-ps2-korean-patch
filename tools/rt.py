"""rt.py [id-id ...] : 완성 ISO를 다시 풀어 원본과 달라진 스프라이트만 out/r?.png 로 모음 (원본 옆에 한글)"""
import sys,os;sys.path.insert(0,'tools');import mkd,sd0,tx,pset,build,numpy as np
from PIL import Image,ImageDraw
def main(ids):
    N=build.loadN();I=[];bad=0
    for i in ids:
        if i not in N:continue
        a=sd0.dec(mkd.get(i));b=sd0.dec(N[i])
        if bytes(a)==bytes(b):continue
        try:A=dict(pset.allp(a));B=dict(pset.allp(b))
        except Exception as e:print(i,e);continue
        assert set(A)==set(B),i
        for p in A:
            D=pset.parse(a,A[p]);E=pset.parse(b,B[p]);assert len(D['tex'])==len(E['tex'])
            for j in range(len(D['tex'])):
                if D['tex'][j][0][2]==E['tex'][j][0][2]:continue
                f=[]
                for o,d in((a,D),(b,E)):
                    t=d['tex'][j][0][2];ti=tx.tinfo(t,0);x=tx.pix(t+bytes(64),0,ti);P=None
                    for q in d['pal']:
                        c=tx.pal(o,q)[:,:3].astype(np.uint8);c=np.vstack([c,np.zeros((256-len(c),3),np.uint8)]);v=c[x]
                        if P is None or v.astype(float).std()>P.astype(float).std():P=v
                    f.append(Image.fromarray(P))
                    if len(t)<12+(ti[1]*ti[3]*ti[2]+7)//8:print('짧음',i,p,j);bad+=1
                I.append((f'{i}{list(p)}{j}',*f))
    print(len(I),'개, 짧음',bad);n=0;x=y=h=0;W=Image.new('RGB',(1900,1900),(70,0,70));d=ImageDraw.Draw(W)
    for t,p,q in I:
        w=max(p.width,q.width,80);H=p.height+q.height+13
        if w>1890:continue
        if x+w>1900:x=0;y+=h+3;h=0
        if y+H>1900:W.save(f'out/r{n}.png');n+=1;W=Image.new('RGB',(1900,1900),(70,0,70));d=ImageDraw.Draw(W);x=y=h=0
        d.text((x,y),t,(255,255,0));W.paste(p,(x,y+11));W.paste(q,(x,y+12+p.height));x+=w+4;h=max(h,H)
    W.crop((0,0,1900,y+h)).save(f'out/r{n}.png');print('쪽',n+1)
L=[]
for a in sys.argv[1:]:
    u,_,v=a.partition('-');L+=range(int(u),int(v or u)+1)
main(L)
