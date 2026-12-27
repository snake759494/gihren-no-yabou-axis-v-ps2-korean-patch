"""xdelta 생성(압축 없음)과 해시·CRC 기록 -> hash.json, <게임>_KO_v1.0.xdelta"""
import os,sys,json,hashlib,subprocess,datetime,struct;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import iso,build
from concurrent.futures import ThreadPoolExecutor
R=os.path.dirname(os.path.abspath(iso.SRC));X=R+'/Gihren_no_Yabou_Axis_no_Kyoui_V_PS2_KO_v1.0.xdelta'
subprocess.run([R+'/xdelta.exe','-e','-0','-S','none','-f','-s',iso.SRC,build.OUT,X],check=True)
def h(p):
    a,b,n=hashlib.md5(),hashlib.sha256(),0
    with open(p,'rb') as f:
        while d:=f.read(1<<24):a.update(d);b.update(d);n+=len(d)
    return dict(name=os.path.basename(p),size=n,md5=a.hexdigest(),sha256=b.hexdigest())
s,o,p=map(h,(iso.SRC,build.OUT,X))
def crc(path):
    l,n=next((l,n) for m,l,n in iso.ls() if 'SLPS' in m);f=open(path,'rb');f.seek(l*2048);d=f.read(n);c=0
    for v in struct.unpack('<%dI'%(n//4),d[:n//4*4]):c^=v
    return '%08X'%c
r=dict(date=str(datetime.date.today()),crc=crc(build.OUT),src_crc=crc(iso.SRC),src=s,out=o,patch=p)
json.dump(r,open(os.path.dirname(os.path.abspath(__file__))+'/../hash.json','w',encoding='utf8'),ensure_ascii=False,indent=1);print(r)
