"""반각 이름 체계 한글화: 글자판 1101(2비트 두 겹, 512칸) + 출력 함수 + ELF·시나리오 문자열
부호: 0x21~0x7f 원래 표 / 0xa0 반 칸 / 0x88~0xff 자주 쓰는 음절(칸 256+c-0x88) / 0x80~0x87 xx 나머지"""
import sys,os,re,struct,collections,functools;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,iso,mkd,sd0,names,kana,kr
from PIL import Image,ImageDraw
B=names.BASE;SC=list(range(24,37))+list(range(132,188));TAB=0x24c5e8-B;KJ=re.compile('[ｦ-ﾟ]+')
RE=re.compile(rb'[A-Z0-9*\xa6-\xdf][\x20-\x7e\xa1-\xdf]*(?=\0)')
def items(e):
    R=[(k,a,{'U':13,'W':14}.get(k,n),s) for k,a,n,s in names.elf_items(e) if k!='D']
    for x in re.finditer(rb'[A-Z0-9*\xa6-\xdf][\x20-\x7e\xa1-\xdf]*/[\x20-\x7e\xa1-\xdf]+(?=\0)',e[0x2bf000-B:0x2c3b00-B]):R.append(('D',0x2bf000-B+x.start(),22,x.group()))
    return R
def scen(o):
    """인물(간격 54/64, 12글자)·에리어(간격 114, 11글자)"""
    a=o.find('〈원문〉'.encode('cp932'));g=o.find('〈원문〉'.encode('cp932'));st=o.find('〈원문〉'.encode('cp932'))-a;assert st in(54,64),st;R=[]
    for q,s,n,e in((a,st,12,g-6),(g,114,11,len(o))):
        while q+n<e:
            t=bytes(o[q:q+n+1]).split(b'\0')[0]
            if len(t)>1 and re.search(rb'[\xa6-\xdf]',t):R.append(('P' if n==12 else 'Z',q,n,t))
            q+=s
    return R
def ko(s,D):
    t=s.decode('cp932');t=KJ.sub(lambda m:D[m[0]],t)
    t=re.sub(' +(?=\\])| +$','',t)
    t=re.sub('#(?=[가-힣])','#_',t);t=re.sub('TIN(?=[가-힣])','TIN_',t)
    return t.replace('･','_').replace(' ','_').replace('__','_')
@functools.lru_cache(None)
def plan():
    e=iso.get('SLPS_259.14');D=kana.load(e);E=items(e);S={i:scen(sd0.dec(mkd.get(i))) for i in SC};A=[(n,ko(s,D),k,s) for k,a,n,s in E]+[x for x in {(n,ko(s,D),k,s) for L in S.values() for k,a,n,s in L}]
    C=collections.Counter(c for n,t,k,s in A for c in t if '가'<=c<='힣');one=set()
    need=lambda t:len(t)+sum('가'<=c<='힣' and c not in one for c in t)
    while len(one)<119:
        W=collections.Counter()
        for n,t,k,s in A:
            if need(t)>n:W.update({c:1. for c in t if '가'<=c<='힣' and c not in one})
        c=max(W,key=lambda c:(W[c],C[c])) if W else max((c for c in C if c not in one),key=lambda c:C[c]);one.add(c)
    bad=[(k,n,need(t),t,s.decode('cp932')) for n,t,k,s in A if need(t)>n]
    # 칸 배정: 원래 칸 유지(가나 0x32~0x6b, 쓰지 않는 소문자 제외)
    T=e[TAB:TAB+0xb5];keep=set(range(0x32))|set(range(0x86,0x92));lo={c:T[ord(c)-0x21] for c in 'ksxz'};keep|=set(lo.values())
    free=[i for i in range(256) if i not in keep]+[256+24]+list(range(256+120,512));o1=[256+i for i in range(120) if i!=24];I=dict(zip(sorted(one),o1));I.update(zip(sorted(set(C)-one),free))
    assert len(set(C)-one)<=len(free),(len(C),len(free));print('음절',len(C),'남는 칸',len(free)-len(set(C)-one),'넘침',len(bad))
    return e,D,E,S,I,bad
def enc(t,I):
    b=bytearray()
    for c in t:
        if c=='_':b.append(0xa0)
        elif c in I:
            i=I[c];b+=bytes([i-256+0x88]) if 256<=i<376 and i!=280 else bytes([0x80|i>>6,0x80|i&63])
        else:assert c.isascii(),(c,t);b+=c.encode()
    return bytes(b)
def glyph(c,f='Bd',s=15,dy=0):
    S=8;im=Image.new('L',(16*S,16*S));d=ImageDraw.Draw(im);F=kr.font(f,s*S);x=(15*S-F.getlength(c))/2;b=F.getbbox('한',anchor='ls');y=(16*S-(b[3]-b[1]))/2-b[1]
    d.text((x,y+dy*S),c,255,font=F,anchor='ls');return np.asarray(im.resize((16,16),Image.BOX))/255.
def sheet(dbg=False):
    e,D,E,S,I,bad=plan();o=bytearray(sd0.dec(mkd.get(1101)));P=0x18;w,h=struct.unpack_from('<2H',o,P+8);assert (w,h)==(512,80)
    d=np.frombuffer(bytes(o[P+12:P+12+w*h//2]),np.uint8).reshape(h,w//2);g=np.stack([d&15,d>>4],-1).reshape(h,w)
    L=np.zeros((2,128,512),np.uint8);q=lambda a:np.clip(np.rint(a*3),0,3).astype(np.uint8)
    L[0,:80]=q(g/15.);T=e[TAB:TAB+0xb5]
    def put(i,a):
        y=(i>>5&7)*16;x=(i&31)*16;L[i>>8,y:y+16,x:x+16]=q(np.clip(a*1.12,0,1))
    for i in set(I.values()):put(i,np.zeros((16,16)))
    for i in list(range(0x32,0x6c)):
        if i not in I.values():put(i,np.zeros((16,16)))
    for c,i in I.items():put(i,glyph(c))
    for c,k in(('"','개'),('#','형'),(':','개'),('=','발')):put(T[ord(c)-0x21],glyph(k))
    v=L[0]|L[1]<<2;t=(v[:,::2]|v[:,1::2]<<4).astype(np.uint8).tobytes()
    p=o.find(b'PL\0\0',P);pal=struct.unpack_from('<16H',o,p+12);lv=[0,pal[6],pal[11],pal[15]];assert len(o)==p+44
    X=12+len(t);n=bytearray(o[:P+12])+t+o[p-4:p];q=len(n)
    for z in(lambda i:lv[i&3],lambda i:lv[i>>2]):n+=o[p:p+12]+struct.pack('<16H',*[z(i) for i in range(16)])
    struct.pack_into('<2H',n,P+8,512,128);struct.pack_into('<I',n,P+4,X);struct.pack_into('<2I',n,16,q,X);struct.pack_into('<I',n,4,len(n));assert q==P+X+4
    return n,q-p,L
CX,CY=0xf0,0;CID=CY<<6|CX>>4
def code(e):
    """[(파일 위치, 새 바이트)]"""
    from keystone import Ks,KS_ARCH_MIPS,KS_MODE_MIPS64,KS_MODE_LITTLE_ENDIAN as LE
    K=Ks(KS_ARCH_MIPS,KS_MODE_MIPS64|LE);w=lambda a:struct.unpack_from('<I',e,a-B)[0];A=lambda t,a:bytes(K.asm('.set noreorder\n.set noat\n'+t,a)[0]);R=[]
    def put(a,t,end):
        b=A(t,a);assert len(b)<=end-a,(hex(a),len(b),end-a);R.append((a-B,b+bytes(end-a-len(b))))
    put(0x11af80,f"""addiu $sp,$sp,-0x20
 .word {w(0x11af88)}
 sd $ra,0($sp)
 move $s0,$a0
 addiu $a0,$zero,0x20
 move $a1,$zero
 move $a2,$zero
 lw $8,0xc($s0)
 move $a3,$zero
 jal 0x10bfd8
 addu $8,$s0,$8
 lw $a2,0x10($s0)
 move $a0,$zero
 move $a1,$zero
 addiu $a3,$zero,16
 jal 0x10bab8
 addu $a2,$s0,$a2
 lw $a2,0x10($s0)
 addiu $a0,$zero,{CX}
 addiu $a1,$zero,{CY}
 addu $a2,$s0,$a2
 addiu $a3,$zero,16
 jal 0x10bab8
 addiu $a2,$a2,44
 .word {w(0x11afc4)}
 ld $ra,0($sp)
 jr $ra
 addiu $sp,$sp,0x20""",0x11b018)
    put(0x11b018,"""addiu $8,$zero,0x80
 addiu $9,$zero,0x80
 j 0x11b198
 addiu $10,$zero,0x80
 nop
 nop
 sltiu $v0,$a0,0x80
 beqz $v0,L1
 addiu $v1,$zero,0x20
 beq $a0,$v1,L9
 addiu $v0,$zero,-2
 lui $v1,0x25
 addiu $v1,$v1,-0x3a18
 addu $v1,$v1,$a0
 lbu $v0,-0x21($v1)
 addiu $v1,$zero,0xff
 bne $v0,$v1,L9
 nop
 addiu $v0,$zero,-3
L9:
 jr $ra
 nop
L1:
 addiu $v1,$zero,0xa0
 beq $a0,$v1,L9
 addiu $v0,$zero,-1
 sltiu $v1,$a0,0x88
 bnez $v1,L2
 nop
 jr $ra
 addiu $v0,$a0,0x78
L2:
 andi $v0,$a0,7
 sll $v0,$v0,6
 lbu $v1,1($s2)
 andi $v1,$v1,0x3f
 or $v0,$v0,$v1
 jr $ra
 addiu $s2,$s2,1""",0x11b148)
    DEC=0x11b030
    put(0x11b1e8,f"""L3:
 jal {DEC}
 nop
 bltz $v0,L5
 move $s0,$v0
 jal 0x10c248
 addiu $a0,$zero,0x18
 beqz $v0,L5
 move $a2,$v0
 andi $v0,$s0,0x1f
 sll $v0,$v0,4
 sh $v0,0x14($a2)
 srl $v1,$s0,1
 andi $v1,$v1,0x70
 sh $v1,0x16($a2)
 srl $v0,$s0,8
 subu $v0,$zero,$v0
 andi $v0,$v0,{CID}
 sh $v0,0xa($a2)
 addiu $v0,$zero,2
 sw $v0,4($a2)
 sb $s6,0xc($a2)
 sb $s5,0xd($a2)
 sb $s4,0xe($a2)
 sh $s1,0x10($a2)
 sh $fp,0x12($a2)
 move $a0,$a2
 jal 0x10c2c0
 move $a1,$s7
L5:
 addiu $v0,$zero,-3
 beq $s0,$v0,L6
 addiu $s2,$s2,1
 addiu $v0,$zero,-1
 beq $s0,$v0,L7
 addiu $v1,$zero,8
 addiu $v1,$zero,16
L7:
 addu $s1,$s1,$v1
L6:
 lbu $a0,0($s2)
 bnez $a0,L3
 nop""",0x11b2a0)
    return R
def patches():
    """ELF 바꿀 곳 [(위치, 원래, 새)]"""
    e,D,E,S,I,bad=plan();assert not bad;R=[]
    for k,a,n,s in E:
        t=enc(ko(s,D),I);assert len(t)<=n;m=max(len(t),len(s));R.append((a,s.ljust(m,b'\0'),t.ljust(m,b'\0')));assert e[a:a+m]==R[-1][1],(hex(a),s)
    T=e[TAB:TAB+0xb5];n=bytearray(T)
    for c in range(97,123):
        if chr(c) not in 'ksxz':n[c-0x21]=T[c-32-0x21]
    R.append((TAB,bytes(T),bytes(n)))
    for a,b in code(e):R.append((a,bytes(e[a:a+len(b)]),b))
    return R
def build(dbg=None):
    e,D,E,S,I,bad=plan();N={1101:bytes(sheet()[0])}
    for i in SC:
        o=bytearray(sd0.dec(mkd.get(i)))
        for k,a,n,s in S[i]:t=enc(ko(s,D),I);o[a:a+n+1]=t.ljust(n+1,b'\0')
        N[i]=bytes(o)
    return N
if __name__=='__main__':
    n,d,L=sheet();print(len(n),n[:0x24].hex(' ',4),d);Image.fromarray(np.vstack([L[0],L[1]])*85).resize((1024,512),0).save('out/b.png')
    P=patches();print(len(P));e,D,E,S,I,bad=plan()
    print([ko(s,D) for k,a,n,s in E][::23])
