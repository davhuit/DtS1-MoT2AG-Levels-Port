"""Portes BRUYANTES de MoT -> .slp (nom du fichier garde : on croyait que c'etaient des serrures).  python3 serrures.py <ProjectY.SWD de MoT> entree.slp sortie.slp
Dernier flottant du module ROOD de MoT = bruit a l'ouverture, rayon = valeur x 50. Alekhine : drapeau 0x20000000, bit 4 du 1er octet, flottant apres les deux sons.
La vraie serrure est l'entier qui suit le portail (0 = ouverte) ; portes.py la recopie deja."""
import sys,struct
from br import objs
from portes_mot import portes_mot
from y2 import blocs
f,e,s=sys.argv[1:4]; d=open(e,'rb').read(); res=d[:8]; U=lambda b,p:struct.unpack_from('<I',b,p)[0]
L=[]
for o in portes_mot(open(f,'rb').read()):
    if b'ROOD' not in o['x'] or b'seif' in o['nom'].lower(): continue
    x=o['x']; k=x.index(b'ROOD'); v=struct.unpack_from('<f',x,k+8+U(x,k+4)-4)[0]; assert 0<=v<=1,v
    if v>.01: L.append((o['i'],o['pos'],round(v,3),o['nom']))
print('bruyantes dans MoT :',[(i,[round(a) for a in p],v) for i,p,v,_ in L])
for t,p,m in blocs(d):
    c=bytearray(d[p+8:p+8+m])
    if t==b'HSRB':
        R=objs(bytes(c))
        for i,pos,v,nom in sorted(L,reverse=True):
            a,n=R[i]; fin=R[i+1][0]; assert n.lower().endswith(nom.lower()),(n,nom); q=a+len(n)+1
            assert all(abs(x-y)<.01 for x,y in zip(struct.unpack_from('<3f',c,q),pos)),(i,struct.unpack_from('<3f',c,q),pos)
            j=c.index(b'Door\0TSUC',q,fin)+5; taille=U(c,j+4); z=j+8; assert c[z] in(0x12,0x13); fl=U(c,z+1); assert not fl&0x20000000
            k=z+13; k+=8 if U(c,k) else 4; k+=4
            if c[z]&1: k+=8 if U(c,k) else 4
            for _ in range(2): k+=2+struct.unpack_from('<H',c,k)[0]
            assert z+taille-k==8 and c[k:k+8]==struct.pack('<If',0,1.),c[k:k+8].hex()
            c[k:k]=struct.pack('<f',v); c[z]|=4; struct.pack_into('<I',c,z+1,fl|0x20000000); struct.pack_into('<I',c,j+4,taille+4); print('  bruit',i,nom.decode()[-14:],v)
    res+=t+struct.pack('<I',len(c))+bytes(c)
res+=d[p+8+m:]; open(s,'wb').write(res); print(len(d),'->',len(res))
