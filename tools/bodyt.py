import sys,os,json,random;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import mkd,sd0,tx,render,chk,numpy as np
from PIL import Image
T='trans/';S=json.load(open(T+'src.json',encoding='utf8'));IX=json.load(open(T+'idx.json'));K={}
for n in range(1,12):K.update(chk.rd(f'{T}k{n}.txt'))
M={}
for n,v in IX.items():M[tuple(v)]=K[int(n)][1]
BS={x['s']:M[x['i'],x['k']] for x in S if (x['i'],x['k']) in M};print(len(S),'원문종류',len(BS),'빠진 것',sum(x['s'] not in BS for x in S))
if __name__=='__main__':
    random.seed(int(sys.argv[1]));im=Image.new('RGB',(1560,1500),(90,0,0));y=0
    for x in random.sample(S,24):
        o=sd0.dec(mkd.get(x['i']));p,t,ti,pl=tx.imgs(o)[x['k']];a=tx.pix(o,t,ti);b=render.body(BS[x['s']],ti[0],ti[1]);P=tx.pal(o,pl)[:,:3]
        if y+ti[1]*1.5>1500:break
        for k,q in enumerate((a,b)):g=Image.fromarray(P[q]);im.paste(g.resize((int(g.width*1.5),int(g.height*1.5)),Image.BICUBIC),(k*780,y))
        y+=int(ti[1]*1.5)+5
    im.crop((0,0,1560,y)).save('out/a.png')
