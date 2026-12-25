import sys,math; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from vm import *
from righe import text,lines,pl
from mkfonts import enc as SYM
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont as RF
F=os.path.join(QUI,'fonts','')
FAM={0x1001:'c059',0x1000:'nrom',0x1200:'nsans',0x1a00:'nmono'}
for f in ['c059','nrom','nsans','nmono']:
    for s in('re','bo','ri','bi'): pdfmetrics.registerFont(RF(f+s,F+f+s+'.ttf'))
for a,b in(('sym','geossym'),('cooper','cooper'),('franklin','franklin'),('z003','z003')): pdfmetrics.registerFont(RF(a,F+b+'.ttf'))
DBG=[]
def fontfor(fid,st):
    """-> (nome, obliquo_sintetico, grassetto_sintetico)"""
    b,i=bool(st&0x20),bool(st&0x10)
    if fid in FAM: return FAM[fid]+{(0,0):'re',(1,0):'bo',(0,1):'ri',(1,1):'bi'}[(b,i)],0,0
    if fid==0x1800: return 'sym',i,b
    if fid==0x1604: return 'cooper',i,0
    if fid==0x1204: return 'franklin',i,b
    if fid==0x1403: return 'z003',0,b
    raise Exception(hex(fid))
def uni(bs,fid):
    if fid==0x1800: return ''.join(SYM.get(c,'') for c in bs if c>=32)
    return bytes(c for c in bs if c>=32).decode('mac_roman')
class Run:
    __slots__='fid size st color txt mask kern'.split()
    def __init__(s,fid,size,st,color,bs,mask=0x19,kern=0): s.fid,s.size,s.st,s.color,s.mask,s.kern=fid,size,st,color,mask,kern; s.txt=uni(bs,fid)
    def width(s): 
        n=fontfor(s.fid,s.st)[0]; k=.5 if s.st&12 else 1
        return pdfmetrics.stringWidth(s.txt,n,s.size*k)
def draw_runs(c,runs,x,y,pad=0,target=None,full=False):
    """disegna in coordinate y verso il basso; y=linea di base; target=larghezza originale fino all'ultimo carattere visibile"""
    alltxt=''.join(r.txt for r in runs); vis=len(alltxt) if full else len(alltxt.rstrip(' '))
    if not alltxt.strip(): return x+sum(r.width() for r in runs)+pad*alltxt.count(' ')
    w=0;n=0
    for r in runs:
        t=r.txt[:max(0,vis-n)]; n+=len(r.txt)
        q=Run.__new__(Run); q.fid,q.size,q.st,q.txt,q.kern=r.fid,r.size,r.st,t,r.kern
        w+=q.width()+pad*t.count(' ')
    cs=0
    if target and target>0 and vis>1:
        d=target-w; cs=d/vis; DBG.append((d/max(w,1),d,vis,alltxt[:60]))
        if abs(d)>max(6,.15*w) and not any(r.kern for r in runs): cs=0
    for r in runs:
        name,ob,bo=fontfor(r.fid,r.st); k=.5 if r.st&12 else 1; sz=r.size*k
        yy=y-(.375*r.size if r.st&8 else 0)+(.16*r.size if r.st&4 else 0)
        x0=x
        for j,word in enumerate(split(r.txt)):
            ww=pdfmetrics.stringWidth(word,name,sz)
            if r.mask!=89 and word.strip():
                t=c.beginText(); t.setTextTransform(1,0,math.tan(math.radians(12)) if ob else 0,-1,x,yy)
                t.setFont(name,sz); t.setCharSpace(cs); 
                t.setTextRenderMode(2 if bo else 0)
                if bo: c.setLineWidth(sz*.03); c.setStrokeColorRGB(*r.color)
                c.setFillColorRGB(*r.color); t.textOut(word); t.setTextRenderMode(0); c.drawText(t)
            x+=ww+cs*len(word)+pad*word.count(' ')
        if r.st&1 and x>x0 and r.mask!=89: c.setFillColorRGB(*r.color); c.rect(x0,y+1,x-x0,.6,stroke=0,fill=1)
        if r.st&2 and x>x0: c.setFillColorRGB(*r.color); c.rect(x0,y-.3*r.size,x-x0,.6,stroke=0,fill=1)
    return x
def split(t):
    out=[];cur=''
    for ch in t:
        cur+=ch
        if ch==' ': out.append(cur);cur=''
    if cur: out.append(cur)
    return out
PAL=[(0,0,0),(0,0,.67),(0,.67,0),(0,.67,.67),(.67,0,0),(.67,0,.67),(.67,.33,0),(.67,.67,.67),(.33,.33,.33),(.33,.33,1),(.33,1,.33),(.33,1,1),(1,.33,.33),(1,.33,1),(1,1,.33),(1,1,1)]
def quad(b): return PAL[b[0]&15] if b[1]==0 else (b[0]/255,b[2]/255,b[3]/255)
def attr(b): return PAL[b[1]&15] if b[0]==0 else (b[1]/255,b[2]/255,b[3]/255)
UNK={}
def mul(a,b): # a applicata prima
    return (a[0]*b[0]+a[1]*b[2],a[0]*b[1]+a[1]*b[3],a[2]*b[0]+a[3]*b[2],a[2]*b[1]+a[3]*b[3],a[4]*b[0]+a[5]*b[2]+b[4],a[4]*b[1]+a[5]*b[3]+b[5])
def ap(m,x,y): return (x*m[0]+y*m[2]+m[4],x*m[1]+y*m[3]+m[5])
def gray(mask,col):
    f={89:0,81:.125,73:.25,65:.375,57:.5,49:.625,41:.75,33:.875}.get(mask,1)
    return tuple(1-(1-v)*f for v in col)
def gstring(v,h):
    L,es,d,o=huge(v,h)
    for r in o:
        B=LM(r)
        for x in ca(B.chunk(B.off)): yield x
def draw_g(c,v,h,x0,y0):
    I=(1,0,0,1,x0,y0); S=dict(m=I,d=I,lc=(0,0,0),lm=25,lw=1,ls=0,ac=(0,0,0),am=25,mix=1,pad=0,tmode=0); stack=[]; tstack=[]
    def path(pts,close):
        p=c.beginPath(); p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:]]
        if close: p.close()
        return p
    def stroke(p):
        if S['lm']==89 or S['mix']!=1: return
        c.setStrokeColorRGB(*gray(S['lm'],S['lc'])); c.setLineWidth(max(S['lw'],.4)); c.setLineCap(0); c.setLineJoin(0)
        c.setDash(*{0:([],0),1:([4,4],0),2:([1,2],0),3:([4,2,1,2],0),4:([4,2,1,2,1,2],0)}.get(S['ls'],([],0)))
        c.drawPath(p,stroke=1,fill=0); c.setDash([],0)
    def fill(p,ref):
        if S['am']==89 or S['mix']!=1: return
        c.setFillColorRGB(*gray(S['am'],S['ac'])); c.drawPath(p,stroke=0,fill=1)
    def pts(e,o,n): return [ap(S['m'],s16(e,o+4*i),s16(e,o+4*i+2)) for i in range(n)]
    def ell(e):
        a,b,x,y=[s16(e,1+2*i) for i in range(4)]; cx,cy,rx,ry=(a+x)/2,(b+y)/2,(x-a)/2,(y-b)/2
        return path([ap(S['m'],cx+rx*math.cos(t*math.pi/60),cy+ry*math.sin(t*math.pi/60)) for t in range(120)],1)
    def rc(e):
        a,b,x,y=[s16(e,1+2*i) for i in range(4)]
        return path([ap(S['m'],*q) for q in((a,b),(x,b),(x,y),(a,y))],1)
    for e in gstring(v,h):
        if not e: continue
        o=e[0]
        if o in(0,): break
        elif o in(1,2,0x0e,0x81,0x6c,0x70,0x7e,0x6d): pass
        elif o==0x60: stack.append(dict(S))
        elif o==0x61: S.clear(); S.update(stack.pop())
        elif o==0x17: S['m']=S['d']
        elif o==0x18: S['d']=S['m']
        elif o==0x19: tstack.append(S['m'])
        elif o==0x1a: S['m']=tstack.pop()
        elif o==0x10: a=math.radians(wwf(e,1)); S['m']=mul((math.cos(a),-math.sin(a),math.sin(a),math.cos(a),0,0),S['m'])
        elif o==0x11: S['m']=mul((wwf(e,1),0,0,wwf(e,5),0,0),S['m'])
        elif o==0x12: S['m']=mul((1,0,0,1,wwf(e,1),wwf(e,5)),S['m'])
        elif o==0x62: S['mix']=e[1]
        elif o==0x6f: S['lc']=attr(e[1:]); S['lm']=e[5]; S['lw']=wwf(e,10); S['ls']=e[9]
        elif o==0x71: S['ls']=e[1]
        elif o==0x76: S['am']=e[1]
        elif o==0x78: S['ac']=attr(e[1:]); S['am']=e[5]
        elif o==0x82: S['pad']=wbf(e,1)
        elif o==0x20: stroke(path(pts(e,1,2),0))
        elif o==0x27: stroke(path(pts(e,3,u16(e,1)),0))
        elif o==0x36: stroke(path(pts(e,3,u16(e,1)),1))
        elif o==0x2c: stroke(rc(e))
        elif o==0x35: stroke(ell(e))
        elif o==0x42: fill(rc(e),e)
        elif o==0x48: fill(ell(e),e)
        elif o==0x47: n=u16(e,1); fill(path(pts(e,len(e)-4*n,n),1),e)
        elif o==0x3e:
            n=u16(e,1); x,y=wbf(e,3),wbf(e,6); p=16-1; runs=[]; left=n
            while left>0:
                k=u16(e,p); a=e[p+2:p+26]; p+=26
                bs=e[p:p+k]; p+=k; left-=k
                r=Run(u16(a,14),wbf(a,16),a[7],quad(a),bs,a[4]); pad=wbf(a,11); runs.append(r)
            m=S['m']; X,Y=ap(m,x,y)
            c.saveState(); c.transform(m[0],m[1],m[2],m[3],X,Y)
            TX.append(''.join(r.txt for r in runs))
            draw_runs(c,runs,0,0,pad); c.restoreState()
        else: UNK[o]=UNK.get(o,0)+1
TX=[]
def runs_of(v,h):
    L,es,d,o=huge(v,h); R=[]
    for r in o:
        B=LM(r); R+=[(e[0]|e[1]<<8|e[2]<<16,u16(e,3)) for e in ca(B.chunk(B.off))]
    return R
def art(v):
    for h,b in v.b.items():
        if b['fl']&1:
            K=LM(v.blk(h))
            if K.type==2:
                for ch in K.handles():
                    x=K.chunk(ch)
                    if x[:4]==b'\0\x60\1\0': return K,x
def at(R,p,i):
    while i+1<len(R) and R[i+1][0]<=p: i+=1
    return i
def render(c,name,label=None,marks=None):
    v=VM(vm_path(name)); m=v.blk(v.map); W,H=u16(m,40),u16(m,42)
    arr=lambda o:ca((lambda K:K.chunk(K.off))(LM(v.blk(u16(m,o)))))
    CH,PA,GR=arr(16),arr(18),arr(20)
    K,x=art(v); th,cr,pr,_,ln=[u16(x,23+2*i) for i in range(5)]
    T=text(v,th); LL=[pl(q) for q in lines(v,ln)]
    CR=runs_of(v,cr); PR=runs_of(v,pr); GRR=[]
    # catena grafici: vardata dell'articolo (tipo 0x480c.. cerca blocco)
    gh=gruns(v,x,len(T),u16(m,20)); GRR=dict(gh)
    regs=ca(K.chunk(0x20)); pos=0; li=0; ci=pi=0; ng=0
    PL=[]
    q=0
    for l in LL:
        PL.append(q); q+=l[4]
    pidx=[]; i=0
    for q in PL: i=at(PR,q,i); pidx.append(PR[i][1])
    BK=lambda k:None if k<0 or k>=len(LL) else (u16(PA[pidx[k]],5),u16(PA[pidx[k]],13),u16(PA[pidx[k]],15))
    for pg,r in enumerate(regs):
        c.setPageSize((W,H)); c.saveState(); c.transform(1,0,0,-1,0,H)
        nl=u32(r,4); rx,ry,rw=s32(r,10),s32(r,14)-pg*H,u16(r,18); y=ry; first=li
        if s32(r,14)>=pg*H+H: print('regione?',pg,s32(r,14))
        for k in range(li,li+nl):
            fl,hg,bl,adj,cnt,sp,end,fs=LL[k]; p=PL[k]
            P=PA[pidx[k]]; bf,lm,rm,pm=u16(P,5),u16(P,13)/8,u16(P,15)/8,u16(P,17)/8
            c.setFillColorRGB(0,0,0)
            for j in range(P[31]):
                tb=P[72+8*j:80+8*j]; lw=(tb[4]+4)>>3; ls=(tb[5]+4)>>3
                if lw:
                    a=u16(tb,0)/8; a=a+ls if tb[2]&3==2 else a-lw-ls
                    c.rect(rx+a,y,lw,hg,stroke=0,fill=1)
            if bf&0xf000:
                bw=(P[32]+4)>>3; L=rx+min(lm,pm); Rr=rx+rw-rm; inner=bf&0x400
                f=lambda a,b,w,h:c.rect(a,b,w,h,stroke=0,fill=1)
                newp=fl&0x8000
                up=BK(k-1) if k>first else None; dn=BK(k+1) if k<li+nl-1 else None; me=(bf,u16(P,13),u16(P,15))
                if bf&0x8000: f(L,y,bw,hg)
                if bf&0x2000: f(Rr-bw,y,bw,hg)
                if bf&0x4000 and (up!=me or (inner and newp)): f(L,y,Rr-L,bw)
                if bf&0x1000 and dn!=me: f(L,y+hg-bw,Rr-L,bw)
            X=rx+adj; base=y+bl; fp=p
            for fi,(n,fx,fw,_t) in enumerate(fs):
                seg_end=fp+n; runs=[]; parts=[]; q=fp
                while q<seg_end:
                    ci=at(CR,q,ci if CR[ci][0]<=q else 0); nx=CR[ci+1][0] if ci+1<len(CR) else len(T)
                    e=min(seg_end,nx); g=T.find(b'\x1a',q,e)
                    C=CH[CR[ci][1]]
                    mk=lambda bs:Run(u16(C,5),wbf(C,7),C[10],quad(C[11:15]),bs,C[21],s16(C,15))
                    if g>=0:
                        if g>q: runs.append(mk(T[q:g]))
                        parts.append((runs,g)); runs=[]; q=g+1
                    else: runs.append(mk(T[q:e])); q=e
                parts.append((runs,None))
                xx=X+fx
                last=fi==len(fs)-1
                for runs,g in parts:
                    tgt=None
                    if last and len(parts)==1: tgt=end-adj-fx
                    if runs:
                        ex=draw_runs(c,runs,xx,base,sp if last else 0,tgt,bool(fl&0x4000))
                        w=sum(r.width()+(sp if last else 0)*r.txt.count(' ') for r in runs); xx=max(ex,xx+w)
                    if g is not None:
                        G=GR[GRR[g]]; vh,gw,ghh=u16(G,5),u16(G,7),u16(G,9)
                        ng+=1; draw_g(c,v,vh,xx,base-ghh); xx+=gw
                fp=seg_end
            if marks is not None:
                import re
                s=T[p:p+cnt].decode('mac_roman').strip()
                if re.match(r'\d\d\. *\S',s) and CH[CR[at(CR,p,0)][1]][10]&0x20:
                    marks.append((re.sub(r'\s+',' ',s),pg,H-y))
            y+=hg
        li+=nl
        if label:
            c.saveState(); c.transform(1,0,0,-1,W/2,H-24); c.setFillColorRGB(.35,.35,.35); c.setFont('c059re',8); c.drawCentredString(0,0,'%s  ·  %d'%(label,pg+1)); c.restoreState()
        c.restoreState()
        yield pg
        c.showPage()
    print(name,'righe',li,'/',len(LL),'grafici',ng,'/',T.count(b'\x1a'),'comandi ignoti',UNK)
def gruns(v,x,n,elblk):
    # vardata: coppie (tipo,dimensione|..,dati); cerca handle HugeArray con blocco elementi = grafici
    out=[]
    for o in range(0,len(x)-1):
        h=u16(x,o)
        if h in v.b and v.b[h]['uid']==0xff03:
            r=v.blk(h)
            if len(r)>=28 and u16(r,24)==5 and u16(r,26)==elblk:
                for p,t in runs_of(v,h):
                    if t!=0xffff and p<n: out.append((p,t))
    if not out and elblk:
        for h,b in v.b.items():
            if b['uid']==0xff03:
                r=v.blk(h)
                if u16(r,24)==5 and u16(r,26)==elblk: out+= [(p,t) for p,t in runs_of(v,h) if t!=0xffff and p<n]
    T=text(v,u16(x,23)); return [(p,t) for p,t in out if T[p]==0x1a]
