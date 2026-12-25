import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from vm import *
def lines(v,h):
    L,es,d,o=huge(v,h); out=[]
    for r in o:
        B=LM(r); out+=ca(B.chunk(B.off))
    return out
def text(v,h):
    L,es,d,o=huge(v,h); t=b''
    for r in o:
        B=LM(r); c=B.chunk(B.off); n,sz,_,off=struct.unpack_from('<4H',c,0); t+=c[off:off+n]
    return t
def pl(x):
    fl=u16(x,0); hg=wbf(x,2); bl=wbf(x,5); adj=u16(x,8); cnt=u16(x,10)|x[12]<<16; sp=wbf(x,13); end=u16(x,16)
    f=[(u16(x,o),u16(x,o+2),u16(x,o+4),x[o+6]) for o in range(18,len(x)-6,7)]
    return fl,hg,bl,adj,cnt,sp,end,f
