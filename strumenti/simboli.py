from fontTools.ttLib import TTFont,newTable
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable
from fontTools import agl
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from mkfonts import enc
f=TTFont('/usr/share/fonts/opentype/urw-base35/StandardSymbolsPS.otf'); gs=f.getGlyphSet(); order=f.getGlyphOrder(); g={}
for n in order:
    p=TTGlyphPen(gs); gs[n].draw(Cu2QuPen(p,0.6,reverse_direction=True)); g[n]=p.glyph()
bc=f.getBestCmap()
alias={'∗':'asteriskmath','−':'minus','ϒ':'Upsilon1','⋅':'dotmath','⎮':'integralex','⎯':'arrowhorizex','⏐':'arrowvertex','〈':'angleleft','〉':'angleright','ϕ':'phi1','φ':'phi','ϑ':'theta1','ϖ':'omega1','ς':'sigma1','∼':'similar','∋':'suchthat','∅':'emptyset','⇒':'arrowdblright','⇓':'arrowdbldown','Ω':'Omega','μ':'mu','Δ':'Delta','⎧':'bracelefttp','⎨':'braceleftmid','⎩':'braceleftbt','⎪':'braceex','⎛':'parenlefttp','⎜':'parenleftex','⎝':'parenleftbt','⎞':'parenrighttp','⎟':'parenrightex','⎠':'parenrightbt','⎡':'bracketlefttp','⎢':'bracketleftex','⎣':'bracketleftbt','⎤':'bracketrighttp','⎥':'bracketrightex','⎦':'bracketrightbt','⎫':'bracerighttp','⎬':'bracerightmid','⎭':'bracerightbt','⌠':'integraltp','⌡':'integralbt'}
m={}; bad=[]
for c,u in enc.items():
    n=alias.get(u); n=n if n in g else (agl.UV2AGL.get(ord(u)) if agl.UV2AGL.get(ord(u)) in g else bc.get(ord(u)))
    if n: m[ord(u)]=n
    else: bad.append((hex(c),u))
print('mancanti',bad); print([n for n in order if n not in m.values()])
for t in('CFF ','VORG','GPOS','GSUB','GDEF','FFTM','DSIG'):
    if t in f: del f[t]
f['loca']=newTable('loca'); f['glyf']=gl=newTable('glyf'); gl.glyphOrder=order; gl.glyphs=g
hm=f['hmtx']
for n in order:
    gl[n].recalcBounds(gl); hm[n]=(hm[n][0],getattr(gl[n],'xMin',0))
mx=f['maxp']; mx.tableVersion=0x10000
for k,vv in dict(maxZones=1,maxTwilightPoints=0,maxStorage=0,maxFunctionDefs=0,maxInstructionDefs=0,maxStackElements=0,maxSizeOfInstructions=0,maxComponentElements=0,maxPoints=0,maxContours=0,maxCompositePoints=0,maxCompositeContours=0,maxComponentDepth=0).items(): setattr(mx,k,vv)
f['post'].formatType=2.0; f['post'].extraNames=[]; f['post'].mapping={}; f['post'].glyphOrder=order
T=[]
for a,b in((0,3),(3,1)):
    s=CmapSubtable.newSubtable(4); s.platformID=a; s.platEncID=b; s.language=0; s.cmap=dict(m); T.append(s)
f['cmap'].tables=T; f.sfntVersion='\0\1\0\0'; f.save(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'fonts','geossym.ttf'))
