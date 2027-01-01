"""Lecture ET ecriture des .shadvs d'Alekhine (0x200).
bloc  = 0, [0,np,ns], pointeurs a zero (nom, titre, np, ns), nom, titre, parametres, sous-blocs
param = 0, [nv], pointeurs a zero (nom, nv), nom, puis nv x (type, valeur)
texte = u32 taille (multiple de 4, nul compris) + texte"""
import struct
U=lambda b,p:struct.unpack_from('<I',b,p)[0]
class Err(Exception): pass
def s(b,p): n=U(b,p); return b[p+4:p+4+n].rstrip(b'\0').decode('cp1251'),p+4+n
def es(t): t=t.encode('cp1251')+b'\0'; t+=b'\0'*(-len(t)%4); return struct.pack('<I',len(t))+t
def z(b,p,n):
    if any(b[p:p+4*n]): raise Err((hex(p),n,b[p:p+4*n].hex()))
    return p+4*n
def bloc(b,p,pre=1):
    p=z(b,p,1+pre); np,ns=U(b,p),U(b,p+4); p=z(b,p+8,2+np+ns); r={'p':[],'s':[]}; r['n'],p=s(b,p); r['t'],p=s(b,p)
    for _ in range(np):
        p=z(b,p,1); nv=U(b,p); p=z(b,p+4,1+nv); k,p=s(b,p); V=[]
        for _ in range(nv):
            ty=U(b,p); p+=4
            if ty==0: v,p=s(b,p)
            else: v=struct.unpack_from('<f' if ty==1 else '<i',b,p)[0]; p+=4
            V.append((ty,v))
        r['p'].append((k,V))
    for _ in range(ns): x,p=bloc(b,p); r['s'].append(x)
    return r,p
def eb(r):
    o=struct.pack('<4I',0,0,len(r['p']),len(r['s']))+bytes(4*(2+len(r['p'])+len(r['s'])))+es(r['n'])+es(r['t'])
    for k,V in r['p']:
        o+=struct.pack('<2I',0,len(V))+bytes(4*(1+len(V)))+es(k)
        for ty,v in V: o+=struct.pack('<I',ty)+(es(v) if ty==0 else struct.pack('<f' if ty==1 else '<i',v))
    return o+b''.join(eb(x) for x in r['s'])
def lire(f):
    b=open(f,'rb').read(); r,p=bloc(b,8); return r
def octets(r): return b'SDVS'+struct.pack('<I',512)+eb(r)
if __name__=='__main__':
    import glob,sys,os
    for f in sys.argv[1:]:
        b=open(f,'rb').read()
        try: r,p=bloc(b,8); o=octets(r); print(os.path.basename(f),p==len(b),o==b,len(o),len(b))
        except Exception as e: print(os.path.basename(f),repr(e)[:150])
