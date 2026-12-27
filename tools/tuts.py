import sys;sys.path.insert(0,'tools');import mkd,sd0,tx,numpy as np
from PIL import Image
L=[]
for i in range(9958,9974):
    o=sd0.dec(mkd.get(i))
    for z in tx.imgs(o):
        if z[2][0]==640:L.append((i,z,Image.fromarray(tx.rgb(o,*z[1:]))))
print(len(L),[(i,z[0]) for i,z,_ in L][:6])
for n in range(4):
    im=Image.new('RGB',(1320,1500))
    for k,(i,z,g) in enumerate(L[n*8:n*8+8]):
        g=g.point(lambda v:min(255,v*2));im.paste(g.crop((336,96,640,430)),(k%4*330,k//4*430+60));im.paste(g.crop((0,0,450,96)).resize((280,60)),(k%4*330,k//4*430))
    im.crop((0,0,1320,860)).save('out/t%d.png'%n)
g=L[0][2].point(lambda v:min(255,v*2));g.resize((1280,896)).save('out/t9.png')
