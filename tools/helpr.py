"""도움말 창(폭 469) 다시 그리기"""
import sys,os,re,functools;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import numpy as np,kr,render
from PIL import Image,ImageDraw
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','trans')
JOSA=lambda w:'을' if (ord(w[-1])-0xac00)%28 and '가'<=w[-1]<='힣' else ('을' if w[-1] in '013678' else '를')
def macro(l):
    if l[0]=='%':
        m=re.match(r'%(.+?】.?)\|([^|]*)(?:\|(.*))?$',l);a,b,c=m.groups();a=re.sub(r'】.?$','',a).lstrip('【')
        s=f'본 작전을 실시하면 지금까지 공략이 어려웠던 【{a}】{JOSA(a)} 공략할 수 있게 된다.'
        if c:s+=f' 이 지역을 제압하면 {c} 격파할 수 있다.'
    elif l[0]=='#':b=l[1:];s=f'본 작전을 실시하면 【{b}】의 반란 분자를 진압할 수 있게 된다.'
    else:b=l[1:];s=f'본 작전을 실시하면 【{b}】에 주둔한 티탄즈를 배제할 수 있게 된다.'
    return s+f'\n\n<효과>\n·【{b}】 진입 경로 확보'
def load():
    o={}
    for f in('help1','help2'):
        i=None
        for l in open(f'{T}/{f}.txt',encoding='utf8'):
            l=l.rstrip('\n')
            if re.match(r'@\d+$',l):i=int(l[1:]);o[i]=[None,[]]
            elif i and l[:1]=='=' and not o[i][1]:o[i][0]=l[1:]
            elif i:o[i][1].append(macro(l) if l[:1] in('%','#','$') else l)
    return {k:(t,'\n'.join(b).strip('\n')) for k,(t,b) in o.items()}
def ramp(P,bg,fg):
    P=P[:16,:3].astype(float);b,f=P[bg],P[fg]
    return [bg]+[min(range(1,len(P)),key=lambda k:((P[k]-(b+(f-b)*v/32))**2).sum()) for v in range(1,33)]
def line(A,t,x,yc,W,f,s,c=1,center=False):
    F=kr.font(f,s);a,b=render._iy(f,s);w=F.getlength(t);im=Image.new('L',(int(w)+4,40));ImageDraw.Draw(im).text((1,20-(a+b)/2),t,255,font=F)
    q=min(c,W/max(w,1)) if W else c
    if q<1:im=im.resize((max(1,round(im.width*q)),40),Image.LANCZOS)
    if center:x=round(x-im.width/2)
    render.put(A,np.asarray(im)/255.,x,round(yc)-20)
def draw(a,P,title,text):
    a=a.copy();h,w=a.shape;L=P[:16,:3].astype(int).sum(1);old=w==286
    if old:yt,yb,xl,xr,p0,y1=31,h-9,11,w-12,16,39
    else:yt,yb,xl,xr,p0,y1=46,h-14,15,w-15,25,63
    n=round((h-73)/25) if not old else 3
    I=a[yt:yb,xl:xr];bg=np.bincount(I.ravel(),minlength=16).argmax();fg=max(range(1,min(16,len(P))),key=lambda k:L[k])
    xs=np.where((L[I]>L[bg]+60).any(0))[0];x0=(31 if w==469 else 12 if old else 23)
    I[:]=bg;r=ramp(P,bg,fg);A=np.zeros((h,w));over=0;W=w-2*x0+(4 if w!=469 else 3)
    for s,pitch in(((14,16),(13,16)) if old else ((20,25),(20,23.5),(19,22))):
        R=int((h-14-50)//pitch) if pitch<25 and not old else n
        ln,c=kr.fit(text.replace('{gap}',''),W,R,'Bd',s)
        if c:break
    else:over=1;c=.84
    if '{gap}' in text:  # 게임이 숫자를 겹쳐 쓰는 빈칸: 원본과 같은 줄·위치
        k=[j for j,l in enumerate(ln) if l.endswith('(+)')][0]
        while k<6:ln.insert(k-1 if k else 0,'') if ln[k-2]=='' else ln.insert(k-1,'');k+=1
        ln[6]=ln[6][:-2];line(A,'+',168,63+6*25,0,'Bd',s);line(A,')',281,63+6*25,0,'Bd',s);assert k==6
        q=ln[6];ln[6]='';line(A,q,31,63+6*25,0,'Bd',s)
    for k,l in enumerate(ln):
        if l:line(A,l,x0,y1+k*pitch,0,'Bd',s,c)
    m=A>1/64;a[m]=np.array(r)[np.rint(A[m]*32).astype(int)]
    if title:
        B=a[9:38,24:w-23]
        for y in range(B.shape[0]):
            q=B[y];lo=q[L[q]<L[fg]*.72];B[y]=np.bincount(lo if len(lo) else q).argmax()
        A=np.zeros((h,w));line(A,title,w/2,23.5,w-69,'Rg',22,1,True);tb=np.bincount(B.ravel()).argmax();r=ramp(P,tb,fg);m=A>1/64;a[m]=np.array(r)[np.rint(A[m]*32).astype(int)]
    return a,over,(pitch,c)
if __name__=='__main__':
    import mkd,sd0,tx,collections
    H=load();C=collections.Counter();R=[];pk={9975,9981,10017,10031,10059,10101,10115,10129,10157,10199,10208,10209,10215,10219,10222,10229,10230,10233}
    for i in H:
        o=sd0.dec(mkd.get(i));p,t,ti,pl=tx.imgs(o)[0];P=tx.pal(o,pl);a=tx.pix(o,t,ti);b,ov,k=draw(a,P,*H[i]);C[k]+=1
        if ov:print('넘침',i,H[i])
        if i in pk:
            f=lambda a:Image.fromarray(np.minimum(P[:,:3][a].astype(int)*2,255).astype('uint8'));R.append((f(a),f(b)))
    print(len(H),C)
    im=Image.new('RGB',(1900,1400),(90,0,0));y=[0,0]
    for g,k in R:c=y.index(min(y));im.paste(g,(c*950,y[c]));im.paste(k,(c*950+472,y[c]));y[c]+=g.height+4
    im.crop((0,0,1900,max(y))).save('out/b.png')
