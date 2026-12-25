import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import render as R
from vm import *
from reportlab.pdfgen import canvas
c=canvas.Canvas(os.path.join(QUI,'..','Algebra Geometria Analisi - 1998.pdf'),pageCompression=1)
c.setTitle('Algebra, Geometria, Analisi'); c.setAuthor('Cristian Lorenzetto'); c.setSubject('Prima stesura, 1998 - conversione dagli originali GeoWrite')
n=0
for nm,tit,lab in(('indice','Copertina e indici',None),('algebra','Algebra','Algebra'),('geometri','Geometria','Geometria'),('analisi','Analisi','Analisi'),('alfabeto','Alfabeto greco',None)):
    mk=[]; seen=0
    for pg in R.render(c,nm,lab,mk):
        if pg==0: c.bookmarkPage(nm); c.addOutlineEntry(tit,nm,0,closed=(nm=='indice'))
        if lab:
            for t,p,y in mk[seen:]:
                k='b%d'%n; n+=1; c.bookmarkHorizontal(k,0,0) if 0 else c.bookmarkPage(k,fit='FitH',top=y+8); c.addOutlineEntry(t,k,1)
        seen=len(mk)
c.showOutline(); c.save(); print('segnalibri',n)
