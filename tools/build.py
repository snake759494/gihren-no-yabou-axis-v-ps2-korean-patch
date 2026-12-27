"""한글 패치 빌드. build.py [make|iso|all|check]
make: 바뀐 파일 전부 그려 압축 -> out/new.pkl   iso: 묶음 재배치 후 ISO"""
import sys,os,struct,pickle,time,shutil;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import numpy as np,mkd,sd0,tx,iso
OUT=os.path.join(iso.H,'..','..','기렌의 야망 액시즈의 위협 V (한글).iso')
KD={'plan':(426,0,'plan'),'area':(380,0,'area'),'char':(224,0,'char'),'list':(214,0,'mech'),'dic':(511,865,'mech')}
def setpix(o,t,ti,a):
    w,h,bpp,st=ti;assert a.shape==(h,w),(a.shape,ti);s=np.zeros((h,st),np.uint8);s[:]=tx.pix(o,t,(st,h,bpp,st));s[:,:w]=a;v=s.reshape(-1)
    if bpp==4:assert v.max()<16;v=v[0::2]|v[1::2]<<4
    o[t+12:t+12+len(v)]=v.tobytes()
DM=None
def work(job):
    """job=(id, [(종류,...)])"""
    import render,helpr,flow,linet,devr
    global DM
    i,A=job;o=bytearray(sd0.dec(mkd.get(i)));Z=tx.imgs(o);W=list(tx.walk(o))
    for a in A:
        if a[0]=='body':
            p,t,ti,pl=Z[a[1]];f=linet.find(o,a[1],W,Z) if i>=3483 and ti[0]==330 else None
            if f:
                L,c,sx=flow.flow(a[2],flow.MX[o[W[0][1]]],len(f[3]),ti[1]//22*15);q=flow.draw(L,c,sx,ti[0],ti[1]);o[f[1]:f[2]]=(bytes([len(c)]+c)+bytes(40))[:f[2]-f[1]]
            else:q=render.body(a[2],ti[0],ti[1])
        elif a[0]=='name':
            w=KD[a[1]][0];p,t,ti,pl=[z for z in Z if z[2][0]==w][0];q=render.name(a[1],a[2],w,ti[1],tx.pal(o,pl),a[3])[0]
        elif a[0]=='desc':
            if DM is None:DM=devr.descmap()
            continue
        elif a[0]=='help':
            p,t,ti,pl=Z[0];q=helpr.draw(tx.pix(o,t,ti),tx.pal(o,pl),*a[1])[0]
        elif a[0]=='tri':
            p,t,ti,pl=[z for z in Z if z[2][0]==173][0];q=tri(tx.pix(o,t,ti))
        setpix(o,t,ti,np.asarray(q).astype(np.uint8))
    if ('desc',) in A:o=devr.desc(i,bytes(o),DM)
    return i,sd0.enc(bytes(o))
def tri(a):
    import render
    c,iy=render.cov('△: 표시/숨김','Bd',18,170);A=np.zeros(a.shape);x=np.where((a!=np.bincount(a.ravel()).argmax()).any(0))[0]
    render.put(A,c,int((x[0]+x[-1]+1-c.shape[1])/2),int(round(3-iy)));bg=np.bincount(a.ravel()).argmax();q=np.rint(A.clip(0,1)*13).astype(np.uint8);assert bg==0,bg;return q
def comp(x):return x[0],sd0.enc(x[1])
def full(n,w,a,b):
    """번역표에 없는 번호는 원본 그림이 같은 번호의 이름으로 채움"""
    import nload
    p=nload.load(n);h={}
    for i in range(a,b+1):
        o=sd0.dec(mkd.get(i));z=[z for z in tx.imgs(o) if z[2][0]==w]
        if z:h[i]=tx.pix(o,z[0][1],z[0][2]).tobytes()
    G={h[i]:t for i,t in p.items() if i in h};return {i:p.get(i) or G.get(x) for i,x in h.items() if i in p or x in G}
def jobs():
    import nload,bodyt,helpr,collections
    J=collections.defaultdict(list);F={'plan':full('plan',426,1103,1681),'char':full('char',224,1683,1958)}
    for k,(w,ad,src) in KD.items():
        for i,t in (F.get(src) or nload.load(src)).items():J[i+ad].append(('name',k,t,i))
    for i,t in F['char'].items():J[i+865].append(('name','dic',t,i))
    for i in range(1103,1682):J[i].append(('desc',))
    for x in bodyt.S:J[x['i']].append(('body',x['k'],bodyt.BS[x['s']]))
    for i,v in helpr.load().items():J[i].append(('help',v))
    for i in range(2824,3403):J[i].append(('tri',))
    return dict(J)
def uibuild():
    import uir,devr
    d=uir.build();d[130]=devr.slots(d[130]);return d
def make():
    from concurrent.futures import ProcessPoolExecutor
    import endr,staffr,tutr,uir,devr,facr,titr,kfont;t=time.time();J=jobs();B={}
    for d in(uibuild(),endr.build(),staffr.build(),tutr.tut(),tutr.logos(),devr.cards(),facr.build(),titr.build(),kfont.build()):
        assert not set(d)&(set(J)|set(B)),set(d)&(set(J)|set(B));B.update(d)
    print('그림 묶음',len(J),len(B),round(time.time()-t));N={}
    with ProcessPoolExecutor(8) as ex:
        for i,c in ex.map(work,J.items(),chunksize=40):N[i]=c
        for i,c in ex.map(comp,B.items(),chunksize=4):N[i]=c
    f=open('out/new.tmp','wb');pickle.dump(N,f);f.close();os.replace('out/new.tmp','out/new.pkl');shutil.rmtree('out/ov',ignore_errors=True);print('완료',len(N),round(time.time()-t))
def loadN():
    N=pickle.load(open('out/new.pkl','rb'))
    if os.path.isdir('out/ov'):
        for f in os.listdir('out/ov'):N[int(f)]=open('out/ov/'+f,'rb').read()
    return N
def layout(N):
    """-> (새 MIF, {묶음 번호: [(섹터, id)]}, 데이터)"""
    M=bytearray(mkd.M);P=[]
    for k,(a,b,sec,off) in enumerate(mkd.R):
        cap=mkd.L['ZZZPS2%d.MKD'%k][1]//2048;s0=struct.unpack_from('<H',M,off)[0];s=s0;L=[];old=struct.unpack_from('<H',M,off+4*(b-a+1))[0]
        for i in range(a,b+1):
            if i in N:d=N[i];d=d[:4]+struct.pack('<I',len(d))+d[8:];n=-(-len(d)//2048);x=len(d)%2048 or 2048
            else:n=mkd.files[i][1]//2048;x=mkd.files[i][2];d=None
            struct.pack_into('<HH',M,off+4*(i-a),s,x);L.append((s,i,d));s+=n
        if s>cap or s>65535:raise SystemExit('묶음 넘침 %d %d/%d'%(k,s,cap))
        x=struct.unpack_from('<H',M,off+4*(b-a+1)+2)[0];struct.pack_into('<HH',M,off+4*(b-a+1),s,x);P.append((k,L,s,old,cap))
    return bytes(M),P
def part(ids):
    """일부 id만(또는 ui/end/tut/logo) 다시 그려 new.pkl 갱신 후 바뀐 묶음만 ISO에 다시 씀"""
    import endr,staffr,tutr,uir,devr,facr,titr,kfont
    N=loadN();B={};J=jobs() if any(x.isdigit() for x in ids) else {};old=dict(N)
    for x in ids:
        if x.isdigit():N[int(x)]=work((int(x),J[int(x)]))[1]
        else:B.update({'ui':uibuild,'card':devr.cards,'fac':facr.build,'title':titr.build,'kana':kfont.build,'end':endr.build,'staff':staffr.build,'tut':tutr.tut,'logo':tutr.logos}[x]())
    for i,v in B.items():N[i]=sd0.enc(v)
    ch={i for i in N if N[i] is not old.get(i) and N[i]!=old.get(i)};os.makedirs('out/ov',exist_ok=True);[open('out/ov/%d'%i,'wb').write(N[i]) for i in ch];print('바뀐 파일',len(ch));mkiso(N,{k for k,(a,b,_,_) in enumerate(mkd.R) if any(a<=i<=b for i in ch)})
def elf(f):
    """실행 파일: 계급 글자 조합표(〈원문〉 -> 중사). (파일 위치, 원래, 새)"""
    import kfont,phaser,iso;b=mkd.L['SLPS_259.14'][0]*2048;ph=(phaser.A,bytes(iso.get('SLPS_259.14')[phaser.A:phaser.A+phaser.N]),phaser.blob()[0])
    for p,a,n in ((0x1c9a08,struct.pack('<2I',87,86),struct.pack('<2I',89,85)),ph,*kfont.patches()):
        f.seek(b+p);c=f.read(len(a));assert c in(a,n) or a!=n and p>0x1ae80-1 and p!=0x1c9a08,(hex(p),c);f.seek(b+p);f.write(n)
def mkiso(N=None,only=None):
    N=N or loadN();M,P=layout(N);print([(k,s,old,cap) for k,L,s,old,cap in P])
    for k,L,s,old,cap in P:assert s<=cap,(k,s,cap)
    t=time.time()
    if not os.path.exists(OUT):shutil.copyfile(iso.SRC,OUT)
    assert os.path.getsize(OUT)==os.path.getsize(iso.SRC)
    with open(OUT,'r+b') as f:
        f.seek(mkd.L['ZZZPS2.MIF'][0]*2048);f.write(M)
        for k,L,s,old,cap in P:
            if only is not None and k not in only:continue
            f.seek(mkd.L['ZZZPS2%d.MKD'%k][0]*2048);b=bytearray()
            for q,i,d in L:
                if d is None:d=mkd.get(i)
                assert len(b)<=q*2048;b+=bytes(q*2048-len(b));b+=d
            b+=bytes(max(s,old)*2048-len(b));f.write(b)
        elf(f)
    print('ISO',round(time.time()-t))
if __name__=='__main__':
    a=sys.argv[1]
    if a=='part':part(sys.argv[2:])
    if a in('make','all'):make()
    if a in('iso','all'):mkiso()
    if a=='elf':
        with open(OUT,'r+b') as f:elf(f)
