"""나눔스퀘어네오에 없는 글자(ν Ξ ○류)를 서울한강체에서 가져와 work/fonts 에 합친 글꼴 만들기"""
import os,glob,sys
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.cu2quPen import Cu2QuPen
os.makedirs('fonts',exist_ok=True);used=set()
for f in glob.glob('trans/*.txt'):
    if os.path.basename(f)[0]!='b' :used|=set(open(f,encoding='utf8').read())
S={k:TTFont(f'../SeoulHangang{k}.ttf') for k in('M','B','EB')}
for n,k in(('bRg','M'),('cBd','B'),('dEb','EB'),('eHv','EB')):
    t=TTFont(f'../NanumSquareNeo-{n}.ttf');s=S[k];c=t.getBestCmap();sc=s.getBestCmap();r=t['head'].unitsPerEm/s['head'].unitsPerEm
    miss=[x for x in used|set('νΞ◯') if ord(x) not in c and x not in '\n\r\t'];got=[];gs=s.getGlyphSet()
    for x in miss:
        if ord(x) not in sc:continue
        g=sc[ord(x)];p=TTGlyphPen(None);gs[g].draw(TransformPen(Cu2QuPen(p,1.0,reverse_direction='CFF ' in s),(r,0,0,r,0,0)));nm='krx%04X'%ord(x)
        t.setGlyphOrder(t.getGlyphOrder()+[nm]);t['glyf'][nm]=p.glyph();t['hmtx'][nm]=(round(s['hmtx'][g][0]*r),0)
        G=t['glyf'][nm];G.recalcBounds(t['glyf']);t['hmtx'][nm]=(t['hmtx'][nm][0],getattr(G,'xMin',0))
        for q in t['cmap'].tables:
            if q.isUnicode():q.cmap[ord(x)]=nm
        got.append(x)
    t.save(f'fonts/NanumSquareNeo-{n}.ttf');print(n,'없던 글자',''.join(miss),'가져옴',''.join(got))
