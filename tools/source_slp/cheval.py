"""Objets a cheval sur deux zones : drapeau 0x400000 (IntersectPortal, meme bit dans MoT et Alekhine) recopie de MoT. python3 cheval.py entree.slp sortie.slp"""
import sys
from salle import *
from y2 import blocs
c=bloc(F,b'HSRB'); M=[]
for m in re.finditer(rb'models:([ -~]{3,100})\.smf\0',c,re.I):
    e=m.end()
    if u(c,e+8)&0x400000: M.append((m.group(1).split(b'\\')[-1].lower(),np.array(struct.unpack_from('<3f',c,e+13))))
d=bytearray(open(sys.argv[1],'rb').read()); p,n=[(p,n) for t,p,n in blocs(bytes(d)) if t==b'HSRB'][0]; b=bytes(d[p+8:p+8+n]); vus=0; mis=[]
for m in re.finditer(rb'[ -~]{3,100}\.smf\0',b,re.I):
    e=m.end()
    if e+44>len(b) or abs(sum(x*x for x in struct.unpack_from('<4f',b,e+24))-1)>.01: continue
    nom=m.group()[:-5].split(b'\\')[-1].lower(); pos=np.array(struct.unpack_from('<3f',b,e))
    if any(k==nom and np.abs(q-pos).max()<.6 for k,q in M):
        vus+=1; f=u(b,e+40)
        if not f&0x400000: struct.pack_into('<I',d,p+8+e+40,f|0x400000); mis.append(nom.decode())
print(len(M),'dans MoT,',vus,'retrouves,',len(mis),'ajoutes :',mis); open(sys.argv[2],'wb').write(d)
