import struct,os
QUI=os.path.dirname(os.path.abspath(__file__))
vm_path=lambda nome:os.path.join(QUI,'..','originale','geowrite',nome+'.000')
u16=lambda b,o:struct.unpack_from('<H',b,o)[0]
s16=lambda b,o:struct.unpack_from('<h',b,o)[0]
u32=lambda b,o:struct.unpack_from('<I',b,o)[0]
s32=lambda b,o:struct.unpack_from('<i',b,o)[0]
wwf=lambda b,o:s32(b,o)/65536          # frac word, int word
wbf=lambda b,o:s16(b,o+1)+b[o]/256     # frac byte, int word
class VM:
    def __init__(s,path):
        s.d=open(path,'rb').read()[0x100:]
        hs,hp=u16(s.d,2),u32(s.d,4)
        h=s.h=s.d[hp:hp+hs]; s.map=u16(h,20); s.dbmap=u16(h,30)
        s.b={}
        for o in range(32,hs-11,12):
            sig,fl=h[o+2],h[o+3]
            if sig&1:
                s.b[o]=dict(sig=sig,fl=fl,uid=u16(h,o+4),size=u16(h,o+6),pos=u32(h,o+8))
    def blk(s,h):
        b=s.b[h]; return s.d[b['pos']:b['pos']+b['size']]
class LM:
    def __init__(s,raw):
        s.r=raw; s.off=u16(raw,2); s.fl=u16(raw,4); s.type=u16(raw,6); s.n=u16(raw,10)
    def chunk(s,c):
        p=u16(s.r,c)
        if p in(0,0xffff): return b''
        return s.r[p:p+u16(s.r,p-2)-2]
    def handles(s): return [s.off+2*i for i in range(s.n)]
def ca(c):
    n,sz,_,o=struct.unpack_from('<4H',c,0)
    if n==0: return []
    if sz: return [c[o+i*sz:o+(i+1)*sz] for i in range(n)]
    os=[u16(c,o+2*i) for i in range(n)]+[len(c)]
    return [c[os[i]:os[i+1]] for i in range(n)]
def huge(vm,h):
    L=LM(vm.blk(h)); d=L.chunk(u16(L.r,18)); esz=u16(L.r,24); out=[]
    for e in ca(d)[1:] :
        bh=u16(e,6)
        r=vm.blk(bh); out.append(r)
    return L,esz,ca(d),out
