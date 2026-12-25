import sys,re,copy; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import render as R, edits
from vm import *
from model import load
from difflib import SequenceMatcher as SM
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
SYMU=set(R.SYM.values())
# stile: (fid,size,st,color,mask,kern)
def cstyle(C): return (u16(C,5),wbf(C,7),C[10],R.quad(C[11:15]),C[21],s16(C,15))
def fix(ch,s):
    """sceglie il font adatto a un carattere nuovo"""
    if ch in ' ': return s
    if s[0]==0x1800 and ch not in SYMU or (s[0]==0x1800 and ch.isascii() and (ch.isalpha() or ch.isdigit())): return (0x1001,)+s[1:]
    if s[0]!=0x1800:
        try: b=ch.encode('mac_roman'); ok=ord(ch) in pdfmetrics.getFont(R.fontfor(s[0],s[2])[0]).face.charToGlyph
        except UnicodeError: ok=False
        if not ok or ch in '√−∞∈≥≤≠': 
            assert ch in SYMU,ch
            return (0x1800,)+s[1:]
    return s
def parse(new):
    out=[];i=0;f=None
    while i<len(new):
        if new[i:i+2] in('^{','_{'): f=8 if new[i]=='^' else 4; i+=2; continue
        if new[i]=='}' and f is not None: f=None; i+=1; continue
        out.append((new[i],f)); i+=1
    return out
def rx(old): return re.compile(r' *'.join(re.escape(t) for t in list(re.sub(r'\s+','',old))) if 0 else r'\s*'.join(re.escape(t) for t in re.split(r'\s+',old.strip()) if t))
def loose(old): return re.compile(r'[ ]*'.join(re.escape(t) for t in re.sub(r'\s+','',old)))
def edit(chars,old,new,who):
    txt=''.join(c for c,_ in chars)
    m=list(rx(old).finditer(txt)) or list(loose(old).finditer(txt))
    if not m: raise SystemExit('NON TROVATO %s | %r | %r'%(who,old,txt[:200]))
    m=m[0]; a,b=m.span(); seg=chars[a:b]; P=parse(new); ot=''.join(c for c,_ in seg)
    ra=re.findall(r' +',ot); rb=re.findall(r' +',''.join(c for c,_ in P))
    if len(ra)==len(rb):
        Q=[];k=0;was=False
        for c_,f_ in P:
            if c_==' ':
                if not was: Q+=[(' ',f_)]*len(ra[k]); k+=1
                was=True
            else: Q.append((c_,f_)); was=False
        P=Q
    nt=''.join(c for c,_ in P); res=[]
    prev=(chars[a-1][1] if a else seg[0][1])
    base=lambda s:s[:2]+(s[2]&~12,)+s[3:]
    for tag,i1,i2,j1,j2 in SM(None,ot,nt,False).get_opcodes():
        if tag=='delete' and i2-i1>=2 and not ot[i1:i2].strip(): res+=seg[i1:i2]; continue
        for j in range(j1,j2):
            ch,f=P[j]
            if tag=='equal': st=seg[i1+j-j1][1]
            elif tag=='replace': st=seg[min(i1+j-j1,i2-1)][1]
            else: st=base(res[-1][1] if res else (seg[0][1] if seg else prev))
            if '{' in new and f is None and tag!='equal': st=base(st)
            if '{' in new and f is None and tag=='equal' and ch.strip() and re.search(r'[\^_]\{',new) and re.search('[0-9n]',ch) and st[2]&12: st=base(st)
            if f: st=base(st); st=st[:2]+(st[2]|f,)+st[3:]
            if st[0]==0x1800 and tag!='equal': st=(0x1001,)+st[1:]
            res.append((ch,fix(ch,st) if tag!='equal' or 1 else st))
    chars[a:b]=res
    return seg,res
WORD='A-Za-zàèéìòùÀÈÉÌÒÙ'
ACC={"PROPRIETA'":'PROPRIETÀ',"PERPENDICOLARITA'":'PERPENDICOLARITÀ',"PROBABILITA'":'PROBABILITÀ',"AFFINITA'":'AFFINITÀ',"DISCONTINUITA'":'DISCONTINUITÀ',"CONTINUITA'":'CONTINUITÀ',"DERIVABILITA'":'DERIVABILITÀ'}
def auto(chars,prose):
    def sub(pat,fn):
        txt=''.join(c for c,_ in chars)
        for m in reversed(list(re.finditer(pat,txt))): fn(m)
    def dele(a,b): del chars[a:b]
    def put(a,b,s): st=chars[a][1]; chars[a:b]=[(c,st) for c in s]
    for k,v in ACC.items(): sub(re.escape(k),lambda m:put(m.start(),m.end(),v))
    sub(r"\bE' +",lambda m:put(m.start(),m.end(),'È '))
    sub(r'[Mm]atiss',lambda m:put(m.start(),m.end(),('M' if m.group()[0]=='M' else 'm')+'antiss'))
    for w in('erch','oich','ffinch','finch','llorch'): sub(r'(?<=[pPaAf ])%sè\b'%w if 0 else w+'è',lambda m:put(m.end()-1,m.end(),'é'))
    sub(r'(?<=[ ;,])nè\b',lambda m:put(m.end()-1,m.end(),'é'))
    sub(r"(?<![%s])([Ll]|[Uu]n|[DdNnAaSs]?(?:ell|all|ull)|[Qq]uell)' (?=[aeiouàèéìòùhAEIOUÈ][%s])"%(WORD,WORD),lambda m:dele(m.end()-1,m.end()))
    if not prose: return
    sub(r'(?<=[ a-zàèéìòù\)]\.)(?=[A-ZÈ][a-zàèéìòù ])',lambda m:chars.insert(m.start(),(' ',chars[m.start()-1][1])))
    sub(r'(?<=[%s\)]:)(?=[%s]{2,})'%(WORD,WORD),lambda m:chars.insert(m.start(),(' ',chars[m.start()-1][1])))
    sub(r'(?<=[^ ]) {2,}(?=[^ ])',lambda m:None if re.fullmatch(r' *[>!]',''.join(c for c,_ in chars[:m.start()])) else dele(m.start()+1,m.end()))
    sub(r"(?i)(?<=\b)(l|un|dell|all|nell|dall|sull|quell|quest|d|c|tutt|anch|ce n|n)' (?=[aeiouàèéìòùh][%s])"%WORD,lambda m:dele(m.end()-1,m.end()))
    sub(r"(?i)(?<=\b)(l|dell|all|nell|dall|sull|c)' (?=(è|e|x|n|X|N|A|M|E|O)\b)(?=[eèEA])",lambda m:dele(m.end()-1,m.end()))
    sub(r'(?<=[^ ,;.:]) (?=[,;](?!\w)|[,;](?=[A-Za-z]))',lambda m:dele(m.start(),m.end()))
    sub(r'(?<=[^ ,;.:]) (?=\.( |$))(?! \. \.)',lambda m:dele(m.start(),m.end()))
    sub(r'(?<=[%s]{3}) (?=: *(?![A-Z] ?:)|\?|!)'%WORD,lambda m:dele(m.start(),m.end()))
    sub(r'(?<=[%s]{2}\)) (?=:)'%WORD,lambda m:dele(m.start(),m.end()))
    sub(r'\( (?=([%s]{2,}|o|e|è) )'%WORD,lambda m:dele(m.end()-1,m.end()))
    sub(r'(?<=[%s]{2}) \)'%WORD,lambda m:dele(m.start(),m.start()+1))
    sub(r'(?<=[^ ,;][,;])(?=[%s]{2,}|[ieoèa] )'%WORD,lambda m:chars.insert(m.start(),(' ',chars[m.start()-1][1])))
    sub(r'(?<=[a-zàèéìòù\)][\.:])(?=[A-ZÈ][a-zàèéìòù])',lambda m:chars.insert(m.start(),(' ',chars[m.start()-1][1])))
    sub(r' +$',lambda m:dele(m.start(),m.end()))
def isprose(t):
    if t.startswith('Il sistema proposto'): return True
    if len(t)>80 and '\t' not in t and '\x1a' not in t:
        gap=sum(len(m) for m in re.findall(r' {3,}',t.strip()))
        if gap/len(t)<.12 and not re.search(' {7,}',t.strip()) and len(re.findall(r'[%s]{4,}'%WORD,t))>=5 and not re.search('[⎧⎨⎩⎮]',t.strip()[:3]): return True
    return len(re.findall(r'[%s]{4,}'%WORD,t))>=3 and '   ' not in t.strip() and '\t' not in t and '\x1a' not in t
def runs(chars):
    out=[]
    for ch,s in chars:
        if out and out[-1][0]==s: out[-1][1].append(ch)
        else: out.append((s,[ch]))
    rr=[]
    for s,t in out:
        r=R.Run(s[0],s[1],s[2],s[3],b'',s[4],s[5]); r.txt=''.join(t); rr.append(r)
    return rr
def width(chars): return sum(r.width() for r in runs(chars))
def wrap(words,avail,sc=1.0):
    L=[];cur=[];w=0; af=avail
    for wd in words:
        ww=width(wd)*sc; sp=(width([(' ',wd[0][1])])*sc if cur else 0)
        avail=af(len(L))
        if cur and w+sp+ww>avail+.05: L.append(cur);cur=[wd];w=ww
        else: cur.append(wd);w+=sp+ww
    if cur: L.append(cur)
    return L
LOG=[]; DONE=set()
def build(c,name,label=None,marks=None):
    v,m,T,LL,CH,st,K,x=load(name); W,H=u16(m,40),u16(m,42)
    PA=ca((lambda k:k.chunk(k.off))(LM(v.blk(u16(m,18))))); GR=ca((lambda k:k.chunk(k.off))(LM(v.blk(u16(m,20)))))
    PR=R.runs_of(v,u16(x,27)); GI=dict(R.gruns(v,x,len(T),u16(m,20))); CS=[cstyle(C) if len(C)>21 else None for C in CH]
    regs=ca(K.chunk(0x20)); E={}
    for i,e in enumerate(edits.S):
        if e[0]==name: E.setdefault(e[1],[]).append((i,)+e[2:])
    def ch(j):
        b=T[j]; s=CS[st[j]]
        if b in(9,0x1a): return (chr(b),s)
        return (R.SYM.get(b,'') if s[0]==0x1800 else bytes([b]).decode('mac_roman'),s)
    # paragrafi -> righe
    P=[];q=0;cur=[]; pg=0; left=u32(regs[0],4); npar=0
    for k,l in enumerate(LL):
        while left==0 and pg+1<len(regs): pg+=1; left=u32(regs[pg],4)
        cur.append((k,q,pg)); q+=l[4]; left-=1
        if l[0]&0x4000 or k==len(LL)-1: P.append(cur);cur=[]
    out=[[] for _ in regs]  # per pagina: (riga, chars|None, avail info)
    pi=0
    for pn,ls in enumerate(P):
        p0=ls[0][1]; pi=R.at(PR,p0,pi); A=PA[PR[pi][1]]; ju=u16(A,11)>>14; lm,rm,pm=u16(A,13)/8,u16(A,15)/8,u16(A,17)/8
        groups=[];g=[]
        for k,q,pgn in ls:
            t=T[q:q+LL[k][4]]
            if b'\x1a' in t or len(LL[k][7])>1:
                if g: groups.append(('t',g));g=[]
                groups.append(('x',[(k,q,pgn)]))
            else: g.append((k,q,pgn))
        if g: groups.append(('t',g))
        ed=list(E.get(pn,[])); 
        for kind,g in groups:
            cs=[ch(j) for k,q,_ in g for j in range(q,q+LL[k][4]) if T[j] in(9,0x1a) or T[j]>=32]; cs=[z for z in cs if z[0]]
            ot=''.join(z for z,_ in cs); orig=list(cs)
            for e in list(ed):
                i,old,new,mt=e
                if rx(old).search(''.join(z for z,_ in cs)) or loose(old).search(''.join(z for z,_ in cs)):
                    a,b=edit(cs,old,new,(name,pn)); ed.remove(e); DONE.add(i)
                    if mt: LOG.append((name,g[0][2]+1,pn,a,b))
            prose=isprose(ot) and kind=='t'
            auto(cs,prose)
            if (name,pn)==('algebra',792):
                nx=P[794][0]; row=[ch(j) for j in range(nx[1],nx[1]+LL[nx[0]][4]) if T[j]>=32]; row=[z for z in row if z[0]]
                st_=cs[0][1]; hd=[(x_,[(z,st_) for z in h]) for (x_,_),h in zip(segs(row,LL[nx[0]][5],None,0,T,0),('Seno iperb.','Coseno iperb.','Tangente iperb.','Cotangente iperb.','Secante iperb.','Cosecante iperb.'))]
                out[g[0][2]].append((g[0][0],g[0][1],('heads',hd),A)); continue
            if [z for z in cs]==orig:
                for k,q,pgn in g: out[pgn].append((k,q,None,A))
                continue
            if len(g)==1 and (not prose):   # riga tecnica: conserva gli allineamenti
                k,q,pgn=g[0]; out[pgn].append((k,q,('cols',orig,cs,ju,lm,rm),A)); continue
            # testo corrente: ricompone
            words=[];w=[];lead=[]
            z=0
            mk_=re.match(r' *[>!] +| *',''.join(a_[0] for a_ in cs)); 
            while z<mk_.end(): lead.append(cs[z]);z+=1
            for c1 in cs[z:]:
                if c1[0]==' ':
                    if w: words.append(w);w=[]
                else: w.append(c1)
            if w: words.append(w)
            if words and lead: words[0]=lead+words[0]
            l0=LL[g[0][0]]; av=lambda idx:u16(regs[g[0][2]],18)-rm-(LL[g[min(idx,len(g)-1)][0]][3] if ju!=2 else lm)
            avail=av; sc=1.0
            while True:
                L=wrap(words,avail,sc)
                if len(L)<=len(g) or sc<.93: break
                sc-=.005
            if len(L)>len(g): print('NON ENTRA',name,pn,len(g),len(L),ot[:80]); 
            if sc<.975: print('stretto',name,pn,round(sc,3),ot[:70])
            for idx,wl in enumerate(L):
                k,q,pgn=g[min(idx,len(g)-1)]
                flat=[]
                for a_ in wl:
                    if flat: flat.append((' ',flat[-1][1] if not flat[-1][1][2]&12 else flat[-1][1][:2]+(flat[-1][1][2]&~12,)+flat[-1][1][3:]))
                    flat+=a_
                lastl=idx==len(L)-1 and LL[g[-1][0]][0]&0x4000
                out[pgn].append((k,q,('text',flat,av(idx),ju,bool(lastl),lm,sc),A))
        if ed: raise SystemExit('RESIDUI %s par %d: %r\n%r'%(name,pn,ed,T[ls[0][1]:ls[-1][1]+LL[ls[-1][0]][4]]))
    bk=lambda A:(u16(A,5),u16(A,13),u16(A,15))
    for pgn,r in enumerate(regs):
        c.setPageSize((W,H)); c.saveState(); c.transform(1,0,0,-1,0,H); rx_,y,rw=s32(r,10),s32(r,14)-pgn*H,u16(r,18); O=out[pgn]
        for idx,(k,q,job,A) in enumerate(O):
            fl,hg,bl,adj,cnt,sp,end,fs=LL[k]; bf=u16(A,5); lm,rm,pm=u16(A,13)/8,u16(A,15)/8,u16(A,17)/8
            c.setFillColorRGB(0,0,0); fr=lambda a,b,w,h:c.rect(a,b,w,h,stroke=0,fill=1)
            for j in range(A[31]):
                tb=A[72+8*j:80+8*j]; lw=(tb[4]+4)>>3; lsx=(tb[5]+4)>>3
                if lw: a=u16(tb,0)/8; fr(rx_+(a+lsx if tb[2]&3==2 else a-lw-lsx),y,lw,hg)
            if bf&0xf000:
                bw=(A[32]+4)>>3; x0=rx_+min(lm,pm); x1=rx_+rw-rm; inner=bf&0x400
                up=bk(O[idx-1][3]) if idx else None; dn=bk(O[idx+1][3]) if idx+1<len(O) else None
                if bf&0x8000: fr(x0,y,bw,hg)
                if bf&0x2000: fr(x1-bw,y,bw,hg)
                if bf&0x4000 and (up!=bk(A) or (inner and fl&0x8000)): fr(x0,y,x1-x0,bw)
                if bf&0x1000 and dn!=bk(A): fr(x0,y+hg-bw,x1-x0,bw)
            X=rx_+adj; base=y+bl
            if job is None:
                fp=q
                for fi,(n,fx,fw,_t) in enumerate(fs):
                    seg=[ch(j) for j in range(fp,fp+n) if T[j]==0x1a or T[j]>=32]; seg=[(z if z[0]!='\x1a' else z) for z in seg if z[0]]
                    last=fi==len(fs)-1; xx=X+fx
                    if any(z[0]=='\x1a' for z in seg):
                        buf=[]; gj=iter([j for j in range(fp,fp+n) if T[j]==0x1a])
                        for z in seg:
                            if z[0]=='\x1a':
                                if buf: xx=max(R.draw_runs(c,runs(buf),xx,base,0),xx+width(buf)); buf=[]
                                gi=GI[next(gj)]; G=GR[gi]; CURG[0]=(name,gi,pgn+1); R.draw_g(c,v,u16(G,5),xx,base-u16(G,9)); CURG[0]=None; xx+=u16(G,7)
                            else: buf.append(z)
                        if buf: R.draw_runs(c,runs(buf),xx,base,0)
                    elif seg: R.draw_runs(c,runs(seg),xx,base,sp if last else 0,(end-adj-fx) if last else None,bool(fl&0x4000))
                    fp+=n
            elif job[0]=='heads':
                for xo,h in job[1]: R.draw_runs(c,runs(h),X+xo,base,0)
            elif job[0]=='cols':
                _,o,n,ju,lm_,rm_=job; po=segs(o,sp,fs,adj,T,q); pn2=segs(n,sp,None,adj,T,q)
                if len(po)!=len(pn2) or len(po)<=1:
                    wd=width(n)+sp*sum(z[0]==' ' for z in n); xx=X
                    if ju==2 and '   ' not in ''.join(z[0] for z in n).strip(): xx=rx_+lm_+(rw-lm_-rm_-wd)/2
                    if len(po)!=len(pn2): print('colonne',name,k,''.join(z[0] for z in n)[:80])
                    over=xx+wd-(rx_+rw); 
                    if over>1: print('largo',name,k,over,''.join(z[0] for z in n)[:80])
                    R.draw_runs(c,runs([z for z in n if z[0]!='\t']),xx,base,sp)
                else:
                    pr=-99
                    for (xo,so),(xn,sn) in zip(po,pn2):
                        xs_=max(xo,pr+3); R.draw_runs(c,runs(sn),X+xs_,base,sp); pr=xs_+width(sn)
                    if X+pr>rx_+rw+2: print('largo',name,k,X+pr-rx_-rw)
            else:
                _,flat,avail,ju,last,lm_,sc=job; ns=sum(z[0]==' ' for z in flat); wd=width(flat); xx=X
                if ju==2: xx=rx_+lm_+(rw-lm_-rm-wd)/2 if wd<avail else rx_+lm_
                lead=len(flat)-len(''.join(z[0] for z in flat).lstrip(' '))
                if ju==3 and not last or wd>avail:
                    if wd>avail and (avail-wd)/max(ns-lead,1)<-.9:
                        R.draw_runs(c,runs(flat),xx,base,0,avail,True)
                    else:
                        ld=flat[:lead]; xx+=width(ld); R.draw_runs(c,runs(flat[lead:]),xx,base,(avail-wd)/max(ns-lead,1))
                else: R.draw_runs(c,runs(flat),xx,base,0)
            if marks is not None:
                s_=''.join(z[0] for z in (job[1] if job and job[0]=='text' else job[2] if job and job[0]=='cols' else [] if job else [ch(j) for j in range(q,q+cnt) if T[j]>=32])).strip()
                if re.match(r'\d\d\. *\S',s_) and CS[st[q]][2]&0x20: marks.append((re.sub(r'\s+',' ',s_),pgn,H-y))
            y+=hg
        if label:
            c.saveState(); c.transform(1,0,0,-1,W/2,H-24); c.setFillColorRGB(.35,.35,.35); c.setFont('c059re',8); c.drawCentredString(0,0,'%s  ·  %d'%(label,pgn+1)); c.restoreState()
        c.restoreState(); yield pgn; c.showPage()
def segs(cs,sp,fs,adj,T,q):
    """divide in colonne (>=3 spazi o tab) e restituisce (x relativo, caratteri)"""
    t=''.join(z[0] for z in cs); res=[]; pos=0
    parts=[(m.start(),m.end()) for m in re.finditer(r'(?:(?! {3,}|\t).)+',t) if t[m.start():m.end()].strip(' ')]
    for a,b in parts:
        while t[a]==' ': a+=1
        while t[b-1]==' ': b-=1
        xo=width([z for z in cs[:a] if z[0]!='\t'])+sp*sum(z[0]==' ' for z in cs[:a])
        if fs and '\t' in t:
            nt=t[:a].count('\t'); 
            if nt<len(fs):
                l=t[:a].rfind('\t')+1; xo=fs[nt][1]+width(cs[l:a])
        res.append((xo,cs[a:b]))
    return res
# ---- testi nelle figure
CURG=[None]; FE={}
for i,e in enumerate(edits.FG): FE.setdefault((e[0],e[1]),[]).append((i,)+e[2:])
FDONE=set(); _dr=R.draw_runs
def dr(c,rs,x,y,pad=0,target=None,full=False):
    if CURG[0]:
        cs=[(z,(r.fid,r.size,r.st,r.color,r.mask,r.kern)) for r in rs for z in r.txt]; o=list(cs); cr_=cs[:len(''.join(z[0] for z in cs).rstrip())]; w0=width(cr_)+pad*sum(z[0]==' ' for z in cr_)
        for i,old,new,mt in FE.get(CURG[0][:2],[]):
            t=''.join(z[0] for z in cs)
            if (rx(old).search(t) or loose(old).search(t)) and not (new and rx(new.replace('^{','').replace('_{','').replace('}','')).search(t) and len(new)>len(old) and '{' not in new):
                a,b=edit(cs,old,new,CURG[0]); FDONE.add(i)
                if mt: LOG.append((CURG[0][0],CURG[0][2],-1,a,b))
        t=''.join(z[0] for z in cs)
        if CURG[0][:2]==('algebra',40) and t.startswith('F2('):
            left=c.absolutePosition(0,0)[0]<410; old_=list(cs); seg,res=edit(cs,'F2(- c)','F_{1}(- c)' if left else 'F_{2}( c)','F')
            LOG.append(('algebra',CURG[0][2],-1,seg,res))
        auto(cs,isprose(t))
        if cs!=o:
            if pad:
                c2=cs[:len(''.join(z[0] for z in cs).rstrip())]; pad=(w0-width(c2))/max(1,sum(z[0]==' ' for z in c2))
            rs=runs(cs)
    return _dr(c,rs,x,y,pad,target,full)
R.draw_runs=dr
if __name__=='__main__':
    c=canvas.Canvas(os.path.join(QUI,'..','Algebra Geometria Analisi - edizione corretta.pdf'),pageCompression=1)
    c.setTitle('Algebra, Geometria, Analisi - edizione corretta'); c.setAuthor('Cristian Lorenzetto'); c.setSubject('Edizione corretta 2026 della prima stesura del 1998')
    n=0
    for nm,tit,lab in(('indice','Copertina e indici',None),('algebra','Algebra','Algebra'),('geometri','Geometria','Geometria'),('analisi','Analisi','Analisi'),('alfabeto','Alfabeto greco',None)):
        mk=[];seen=0
        for pg in (build(c,nm,lab,mk) if nm!='alfabeto' else R.render(c,nm)):
            if pg==0: c.bookmarkPage(nm); c.addOutlineEntry(tit,nm,0,closed=(nm=='indice'))
            if lab:
                for t,p,y in mk[seen:]: k='b%d'%n; n+=1; c.bookmarkPage(k,fit='FitH',top=y+8); c.addOutlineEntry(t,k,1)
            seen=len(mk)
    print('segnalibri',n,'edit non usati',[edits.S[i] for i in range(len(edits.S)) if i not in DONE],[edits.FG[i] for i in range(len(edits.FG)) if i not in FDONE],'matematiche',len(LOG))
    # appendice
    import appendix; appendix.make(c,LOG,runs,width,_dr)
    c.showOutline(); c.save()
