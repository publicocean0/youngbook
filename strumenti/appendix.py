import re
def make(c,LOG,runs,width,draw):
    W,H=595,842; NM={'algebra':'Alg.','geometri':'Geom.','analisi':'Anal.'}; O={'algebra':0,'geometri':1,'analisi':2}
    base=(0x1001,8.5,0,(0,0,0),0x19,0)
    def norm(cs):
        out=[]
        for ch,s in cs:
            if ch in'\t\x1a': ch=' '
            if ch==' ' and (not out or out[-1][0]==' '): continue
            out.append((ch,(s[0] if s[0] in(0x1800,0x1403) else 0x1001,8.5,s[2]&0x1c,(0,0,0),0x19,0)))
        while out and out[-1][0]==' ': out.pop()
        return out
    def wrap(cs,w):
        L=[];cur=[];word=[]
        def flush():
            nonlocal cur,word
            if word:
                if cur and width(cur+[(' ',base)]+word)>w: L.append(cur);cur=word
                else: cur=cur+([(' ',base)] if cur else [])+word
                word=[]
        for z in cs:
            if z[0]==' ': flush()
            else: word.append(z)
        flush()
        if cur: L.append(cur)
        return L or [[]]
    y=None; first=True
    def head():
        nonlocal y,first
        c.setPageSize((W,H)); c.saveState(); c.transform(1,0,0,-1,0,H); y=60; c.setFillColorRGB(0,0,0)
        def t(s,x,sz,f='c059re'):
            o=c.beginText(); o.setTextTransform(1,0,0,-1,x,y); o.setFont(f,sz); o.textOut(s); c.drawText(o)
        if first:
            c.bookmarkPage('note'); c.addOutlineEntry("Note all'edizione corretta",'note',0)
            t("NOTE ALL'EDIZIONE CORRETTA",43,14,'c059bo'); y+=20
            for s in("Correzioni di contenuto rispetto alla prima stesura del 1998. I refusi, gli accenti e la spaziatura della punteggiatura",
                     "sono stati corretti senza elencarli. Le pagine sono quelle interne a ciascuna parte."): t(s,43,9); y+=12
            y+=8; first=False
        t('Pag.',43,9,'c059bo'); t('1998',95,9,'c059bo'); t('Edizione corretta',330,9,'c059bo'); y+=5; c.rect(43,y,509,.6,stroke=0,fill=1); y+=12
    head()
    for nm,pg,pn,a,b in sorted(LOG,key=lambda e:(O[e[0]],e[1],e[2] if e[2]>=0 else 9999)):
        tb=''.join(z for z,_ in b)
        if nm=='algebra' and re.search(r'^c?sec',tb):
            import crea_corretta as corr
            k='csec' if tb[0]=='c' else 'sec'; pre='' if k=='csec' else 'π/2 − '
            a=[(z,corr.fix(z,base if not f else base[:2]+(f,)+base[3:])) for z,f in corr.parse('%s^{-1} x = %stan^{-1} ( x √(1 - x^{2}) )'%(k,pre))]
            b=[(z,corr.fix(z,base if not f else base[:2]+(f,)+base[3:])) for z,f in corr.parse('%s^{-1} x = %stan^{-1} ( 1 / √(x^{2} - 1) )'%(k,pre))]
        A,B=wrap(norm(a),222),wrap(norm(b),222); h=max(len(A),len(B))*11
        if y+h>795: c.restoreState(); c.showPage(); head()
        draw(c,runs([(ch,base) for ch in '%s %d'%(NM[nm],pg)]),43,y)
        for i,l in enumerate(A): draw(c,runs(l),95,y+11*i)
        for i,l in enumerate(B): draw(c,runs(l),330,y+11*i)
        y+=h+3
    c.restoreState(); c.showPage()
