"""inmem.py [p2s] : EE 메모리에 올라와 있는 원본 파일 번호(C 압축 상태, D 푼 상태). 색인 out/smp.pkl 은 'inmem.py idx' 로 한 번만 만듦"""
import sys,os,glob,pickle;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from multiprocessing import Pool
def one(i):
    import mkd,sd0
    if i not in mkd.files:return
    d=bytes(mkd.get(i))
    if len(d)<64:return
    c=[d[16:32],d[64:80]]
    try:o=bytes(sd0.dec(d))
    except Exception:return i,c,[]
    s=[]
    for q in range(1,24):
        p=len(o)*q//24&~15;x=o[p:p+16]
        if len(set(x))>7:s.append(x)
    return i,c,s
if __name__=='__main__':
    if sys.argv[1:]==['idx2']:
        with Pool(6) as p:R=[x for x in p.imap_unordered(one,list(range(11,188))+list(range(259,1080)),16) if x]
        R=sorted(R+[x for x in pickle.load(open('out/smp.pkl','rb')) if x[0]>1079]);pickle.dump(R,open('out/smp.pkl','wb'));print(len(R));sys.exit()
    if sys.argv[1:]==['idx']:
        with Pool(6) as p:R=[x for x in p.imap_unordered(one,list(range(11,188))+list(range(259,10803)),32) if x]
        pickle.dump(sorted(R),open('out/smp.pkl','wb'));print(len(R));sys.exit()
    import emu
    f=sys.argv[1] if len(sys.argv)>1 else max(glob.glob('emu/sstates/*.p2s'),key=os.path.getmtime)
    E=bytes(emu.member(f,'eeMemory.bin'));S={E[k:k+16] for k in range(0,len(E),16)}
    for i,c,s in pickle.load(open('out/smp.pkl','rb')):
        n=sum(x in S for x in s);r=('C' if all(x in S for x in c) else '')+(f'D{n}/{len(s)}' if n>=max(1,len(s)*.6) else '')
        if r:print(i,r,end='; ')
