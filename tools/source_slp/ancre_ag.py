"""Blocs PGAT (points reperes, dont les ancres de l'IA) et RAIA (dont les chemins) des .slp d'Alekhine : lecture controlee octet par octet."""
import struct,sys,collections
from pnj_lire import st,u,props
from h import h
def tete(b,p):
    d=p; r={'typ':u(b,p),'v':u(b,p+4),'b0':b[p+8]}; p+=9
    r['nom'],p=st(b,p); r['ptr']=u(b,p); p+=4; r['calque']=''
    if r['v']&0x4000: r['calque'],p=st(b,p)
    r['uid']=u(b,p); p+=4
    r['pos']=struct.unpack_from('<3f',b,p); r['scl']=struct.unpack_from('<3f',b,p+12); r['q']=struct.unpack_from('<4f',b,p+24); r['m']=struct.unpack_from('<16f',b,p+40); r['min']=struct.unpack_from('<3f',b,p+104); r['max']=struct.unpack_from('<3f',b,p+116); p+=128
    return r,p
if __name__=='__main__':
    for n in('02','11'):
        b=open('bloc%s_PGAT.bin'%n,'rb').read(); k=u(b,0); p=4; C=collections.Counter(); print(n,k)
        ex={}
        import re
        # bornes : chaque tete est reperee par son motif v|b0|nom
        for i in range(k):
            r,q=tete(b,p)
            # cherche la tete suivante
            m=None
            for s in range(q,q+3000):
                if s+11<len(b) and b[s+5] in(8,0x48,0) and b[s+4]==4 and b[s+6:s+9]==b'\0\0\0' and u(b,s)<12:
                    try: t,z=tete(b,s)
                    except Exception: continue
                    if t['nom'] and all(31<ord(c)<127 for c in t['nom']) and all(abs(x-1)<.01 or .01<x<100 for x in t['scl']) and abs(sum(x*x for x in t['q'])-1)<.01: m=s; break
            if m is None: m=len(b) if i==k-1 else None
            if m is None: print('perdu',i,r['nom'],hex(p)); h(b[p:p+500]); break
            r['reste']=b[q:m]; C[(r['typ'],hex(r['v']),len(r['reste']) if r['typ']!=1 else '-')]+=1; ex.setdefault(r['typ'],[]).append(r); p=m
        print(C)
        for t,L in ex.items():
            print('type',t,len(L),L[0]['nom'],[round(x,2) for x in L[0]['pos']],[round(x,2) for x in L[0]['m']]); 
            for r in L[:2 if t!=1 else 3]: h(r['reste'])
