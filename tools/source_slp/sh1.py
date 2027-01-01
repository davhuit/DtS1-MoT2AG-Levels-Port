"""Lecteur des .shadvs de MoT (0x100/0x101)"""
import struct
U=lambda b,p:struct.unpack_from('<I',b,p)[0]
def s(b,p): n=U(b,p); return b[p+4:p+4+n].decode('cp1251'),p+4+n
def bloc(b,p):
    n,p=s(b,p); t,p=s(b,p); ns,np=U(b,p),U(b,p+4); p+=8; r={'n':n,'t':t,'p':[],'s':[]}
    for _ in range(np):
        k,p=s(b,p); nv=U(b,p); p+=4; V=[]
        for _ in range(nv):
            ty=U(b,p); p+=4
            if ty==0: v,p=s(b,p)
            elif ty==1: v=round(struct.unpack_from('<f',b,p)[0],5); p+=4
            else: v=struct.unpack_from('<i',b,p)[0]; p+=4
            V.append((ty,v))
        r['p'].append((k,V))
    for _ in range(ns): x,p=bloc(b,p); r['s'].append(x)
    return r,p
def lire(f):
    b=open(f,'rb').read(); r,p=bloc(b,20 if U(b,4)>=0x101 else 8); return r,p==len(b)
def montre(r,i=0,m=99):
    print(' '*i+r['n'],repr(r['t']),{k:[v for _,v in V] for k,V in r['p']})
    if m: [montre(x,i+2,m-1) for x in r['s']]
