import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import render as R
from vm import *
from righe import text,lines,pl
def load(name):
    v=VM(vm_path(name)); m=v.blk(v.map)
    arr=lambda o:ca((lambda K:K.chunk(K.off))(LM(v.blk(u16(m,o)))))
    K,x=R.art(v); T=text(v,u16(x,23)); LL=[pl(q) for q in lines(v,u16(x,31))]; CR=R.runs_of(v,u16(x,25)); CH=arr(16)
    st=[0]*len(T)
    for i,(p,t) in enumerate(CR):
        if t==0xffff: continue
        q=CR[i+1][0] if i+1<len(CR) else len(T)
        for j in range(p,min(q,len(T))): st[j]=t
    return v,m,T,LL,CH,st,K,x
def show(T,st,CH,a,b):
    out='';cur=0
    for j in range(a,b):
        c=T[j]; C=CH[st[j]]; s=C[10]; k=8 if s&8 else 4 if s&4 else 0
        if k!=cur:
            if cur: out+='}'
            if k: out+='^{' if k==8 else '_{'
            cur=k
        if c==0x1a: out+='<FIG>'
        elif c==9: out+='<TAB>'
        elif c>=32: out+=R.SYM.get(c,'?') if u16(C,5)==0x1800 else bytes([c]).decode('mac_roman')
    return out+('}' if cur else '')
