"""16:9 와이드 패치 코드.  python tools/wide.py on|off|gen|tab 층 값
렌더 본체(0x10a408)는 0~255층을 돌며 객체와 프림의 GS 패킷을 버퍼(0xe90a40, 쪽 0x100000)에 쌓는다.
객체/프림이 시작될 때마다 직전 것이 쌓은 패킷을 다시 훑어 가로 좌표만 고친다.
전술 맵(0층 타일이 5칸보다 넓음)에서는 10~19층도 0. 커서(6번 그림 묶음, 폭 64점 미만)는 2, 타일 객체는 0(좁은 0층 타일 위에 얹힌 타일은 엔딩 글이므로 1), 나머지는 층별 방식: 0 그대로(16:9로 늘어남: 배경·지도), 1 화면 가운데 기준 3/4(창·글자, 화면 끝에 닿은 점은 그대로), 2 제 중심 기준 3/4(지도 위 표식), 3 왼쪽 끝 기준 3/4(차림표)"""
import sys,os,struct;sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))]
from keystone import Ks,KS_ARCH_MIPS,KS_MODE_MIPS64,KS_MODE_LITTLE_ENDIAN
C=0xC0000;TAB=0xC0400;ST=0xC0500
SITES={0x10aa80:0x0c08568e,0x10ace4:0x00800008,0x10ace8:0,0x10ad74:0x3c0200e4,0x10ad78:0x8c507280}
SRC=f""".set noreorder
.set noat
c1: move $t9,$ra
 bal flush
 move $t8,$s3
 lw $t0,0x14($s0)
 lbu $t1,0x1b($s0)
 srl $t0,$t0,29
 srl $t2,$t0,1
 addiu $at,$zero,2
 bne $t2,$at,c1a
 nop
 bnez $s3,c1t
 sw $zero,4($t3)
 lw $t2,0x28($s0)
 lhu $t2,8($t2)
 sltiu $t2,$t2,6
 xori $t2,$t2,3
 b c1e
 sw $t2,8($t3)
c1t: lw $t2,8($t3)
 xori $t2,$t2,2
 sltiu $t2,$t2,1
 b c1e
 sw $t2,4($t3)
c1a:
 bnez $t0,c1e
 xori $t1,$t1,6
 bnez $t1,c1e
 addiu $t2,$zero,2
 sw $t2,4($t3)
c1e:
 move $ra,$t9
 ori $a0,$zero,0x9000
 j 0x215a38
 addiu $a1,$zero,1
 nop
c2: move $t9,$ra
 bal flush
 move $t8,$s3
 move $ra,$t9
 jr $a0
 nop
c3: move $t9,$ra
 bal flush
 addiu $t8,$zero,-1
 sw $zero,8($t3)
 move $ra,$t9
 lui $v0,0xe4
 jr $ra
 lw $s0,0x7280($v0)
 nop
flush: lui $a3,{TAB>>16}
 ori $a3,$a3,{TAB&0xffff}
 lui $t0,0x109
 lw $t0,0xa40($t0)
 sll $t0,$t0,20
 lui $t1,0xe9
 addiu $t1,$t1,0xa40
 addu $t0,$t0,$t1
 lui $t1,0x24
 lw $t1,0x5f00($t1)
 addu $t0,$t0,$t1
 lw $t1,{ST-TAB}($a3)
 lw $v1,{ST-TAB+4}($a3)
 bltz $t8,f0
 sw $zero,{ST-TAB}($a3)
 sw $t0,{ST-TAB}($a3)
 addu $t2,$a3,$t8
 lw $t3,{ST-TAB+8}($a3)
 lbu $t2,0($t2)
 addiu $at,$t8,-10
 sltiu $at,$at,10
 and $at,$at,$t3
 movn $t2,$zero,$at
 sw $t2,{ST-TAB+4}($a3)
f0: beqz $t1,ret
 sltu $at,$t1,$t0
 beqz $at,ret
 nop
 beqz $v1,ret
 move $t8,$t1
 addiu $v0,$v1,-1
 ori $a1,$zero,0xffff
 move $a2,$zero
 addiu $at,$zero,3
 bne $v1,$at,pass
 ori $a3,$zero,0x8000
 move $v0,$zero
 ori $a3,$zero,0x6c00
pass: move $t1,$t8
pk: sltu $at,$t1,$t0
 beqz $at,pe
 lhu $t2,0($t1)
 addiu $t1,$t1,16
 sll $t2,$t2,4
 addu $t2,$t2,$t1
tg: sltu $at,$t1,$t2
 beqz $at,pk
 lw $t3,0($t1)
 lw $t4,4($t1)
 andi $t3,$t3,0x7fff
 srl $t5,$t4,28
 srl $t4,$t4,26
 andi $t4,$t4,3
 lw $t6,8($t1)
 addiu $t1,$t1,16
 beqz $t4,pa
 addiu $at,$zero,1
 beq $t4,$at,rl
 nop
 b pk
 move $t1,$t2
pa: mult $t3,$t5
 mflo $t3
 sll $t3,$t3,4
 b tg
 addu $t1,$t1,$t3
rl: beqz $t3,al
 addiu $t3,$t3,-1
 move $t4,$t5
 move $t7,$t6
rr: andi $at,$t7,15
 xori $at,$at,5
 bnez $at,nx
 srl $t7,$t7,4
 lhu $v1,0($t1)
 beqz $v0,app
 slt $at,$v1,$a1
 beqz $at,m1
 slt $at,$a2,$v1
 move $a1,$v1
m1: beqz $at,nx
 nop
 b nx
 move $a2,$v1
app: bnez $a2,ap2
 ori $at,$zero,0x6c11
 slt $at,$v1,$at
 bnez $at,nx
 ori $at,$zero,0x93df
 slt $at,$at,$v1
 bnez $at,nx
ap2: sll $at,$v1,1
 addu $v1,$v1,$at
 addu $v1,$v1,$a3
 addiu $v1,$v1,2
 srl $v1,$v1,2
 sh $v1,0($t1)
nx: addiu $t4,$t4,-1
 bnez $t4,rr
 addiu $t1,$t1,8
 b rl
 nop
al: addiu $t1,$t1,15
 srl $t1,$t1,4
 b tg
 sll $t1,$t1,4
pe: beqz $v0,ret
 addu $a3,$a1,$a2
 srl $a3,$a3,1
 beqz $a2,ret
 subu $at,$a2,$a1
 sltiu $at,$at,1024
 bnez $at,pass
 move $v0,$zero
 ori $a3,$zero,0x8000
 b pass
 move $a2,$zero
ret: lui $t3,12
 jr $ra
 ori $t3,$t3,1280
"""
def code():
    if os.environ.get('DBG'):   # 프림이 쓰는 층을 0xC0600+층 에 남김
        global SRC;SRC=SRC.replace(' jr $a0\n nop\n',' lui $t0,0xc\n addu $t0,$t0,$s3\n jr $a0\n sb $a0,0x600($t0)\n') if '0x600(' not in SRC else SRC
    import re;S=re.sub(r'\$t([0-7])\b',lambda m:'$%d'%(8+int(m[1])),SRC)   # keystone은 t0을 12번으로 읽으므로 번호로
    b=bytes(Ks(KS_ARCH_MIPS,KS_MODE_MIPS64+KS_MODE_LITTLE_ENDIAN).asm(S,C)[0]);assert len(b)<=TAB-C,len(b)
    return struct.unpack('<%dI'%(len(b)//4),b)
def table():
    t=bytearray([1]*256)
    for k in range(10):t[k]=0
    return t
J=lambda a,l=1:(3 if l else 2)<<26|a>>2
def L(n):   # 라벨 위치: 앞부분만 조립한 길이(분기 목적지는 흉내)
    import re;h=SRC[:SRC.index('\n'+n+':')+1];h=re.sub(r'\$t([0-7])\b',lambda m:'$%d'%(8+int(m[1])),h)+'\n'+''.join(l+':\n' for l in ['c2','c3','flush'] if l+':' not in h)+' nop\n'
    return len(bytes(Ks(KS_ARCH_MIPS,KS_MODE_MIPS64+KS_MODE_LITTLE_ENDIAN).asm(h,C)[0]))-4
def words():
    o=[(C+4*i,w) for i,w in enumerate(code())]+[(TAB+4*i,w) for i,w in enumerate(struct.unpack('<64I',table()))]
    return o+[(0x10aa80,J(C)),(0x10ace4,J(C+L('c2'),0)),(0x10ace8,0),(0x10ad74,J(C+L('c3'))),(0x10ad78,0)]
if __name__=='__main__':
    import pine;p=pine.P();a=sys.argv
    W=lambda q:[p.cmd(struct.pack('<BII',6,x,w)) for x,w in q]
    if a[1]=='on':w=words();p.write(ST,bytes(8));W(w[:-5]);W(w[-5:])
    elif a[1]=='off':W([(TAB+4*i,0) for i in range(64)])
    elif a[1]=='tab':[p.write(TAB+k,bytes([int(a[3])])) for r in a[2].split(',') for k in range(int(r.split('-')[0]),int(r.split('-')[-1])+1)]
