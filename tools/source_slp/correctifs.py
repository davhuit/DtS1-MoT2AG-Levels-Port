"""Correctifs decor (01/01) : zone du couloir marron relevee (camera au plafond = ecran blanc), couleur de fond noire, mur invisible derriere la rambarde de l'echelle interieure.
python3 correctifs.py entree.slp sortie.slp cyclotron2_entree.SMF cyclotron2_sortie.SMF"""
import sys,re,struct
from visa import *
from mkzones import wzone
from y2 import blocs
import numpy as np
P=struct.pack
def couloir(vz,dy=1.9):
    a=[m.start() for m in re.finditer(re.escape(P('<IBH',0x804,0,10)+b'VisArea08\0'),vz)]; assert len(a)==1; a=a[0]-4
    r,p=zone(vz,a); t,e=tail(vz,p,r['fl']); assert wzone(r,t)==vz[a:e]
    H=r['max'][1]; mv=lambda y:y+dy if abs(y-H)<.02 else y; f3=lambda v:(v[0],mv(v[1]),v[2]); b=t['bsp']
    n0=sum(abs(v[1]-H)<.02 for v in b['V']); r['V']=[f3(v) for v in r['V']]; b['V']=[f3(v) for v in b['V']]; r['max']=f3(r['max']); bb=list(r['bb']); bb[4]+=dy; r['bb']=tuple(bb)
    np_=0; PL=[]
    for q in b['PL']:
        if q[1]>.999 and abs(q[3]+H)<.02: q=(*q[:3],q[3]-dy); np_+=1
        PL.append(q)
    b['PL']=PL; g=lambda k,x:(*x[:k],x[k],mv(x[k+1]),x[k+2],x[k+3],mv(x[k+4]),x[k+5]); b['N']=[g(4,x) for x in b['N']]; b['L']=[g(2,x) for x in b['L']]
    print('couloir : sommets releves',n0,'plans',np_,'haut',H,'->',H+dy); assert n0 and np_
    w=wzone(r,t); assert len(w)==e-a; return vz[:a]+w+vz[e:]
def main(e,s):
    d=open(e,'rb').read(); res=d[:8]
    for t,p,n in blocs(d):
        x=d[p+8:p+8+n]
        if t==b'ASIV': x=couloir(x)
        if t==b'MRPS': i=x.index(b'FogColor\0'); j=x.index(bytes.fromhex('f0f0f0ff'),i); assert j-i<24; x=x[:j]+bytes.fromhex('000000ff')+x[j+4:]
        res+=t+P('<I',len(x))+x
    res+=d[p+8+n:]; assert len(res)==len(d); open(s,'wb').write(res); print(s,sum(a!=b for a,b in zip(d,res)),'octets changes')
def mur(e,s):
    sys.path.insert(0,'/mnt/user-data/uploads/AG_Tools/MoT_vers_AG/source_slp'); import passerelle as K
    d=open(e,'rb').read(); _,_,_,V,T,_,_,_=K.lire(d); K.HAUT=.12; o=np.array((-159.72,10.08,163.28))
    x0,x1,zv,zr,b,h,hh=-226.,-203.5,127.,132.5,9.6,25.,34.   # cote vide, cote rambarde, bas, haut cote passerelle, haut cote vide (pente : on glisse vers la passerelle)
    C=[(x0,b,zv),(x1,b,zv),(x1,b,zr),(x0,b,zr),(x0,hh,zv),(x1,hh,zv),(x1,h,zr),(x0,h,zr)]; k=len(V); V+=[list(np.array(c)-o) for c in C]; m=np.mean(C,0)-o; A=[]
    for q in ((0,1,2,3),(4,5,6,7),(0,1,5,4),(3,2,6,7),(0,3,7,4),(1,2,6,5)):
        t=[[k+q[0],k+q[1],k+q[2]],[k+q[0],k+q[2],k+q[3]]]; a,b_,c=[np.array(V[i]) for i in t[0]]
        if np.cross(b_-a,c-a)@((a+c)/2-m)<0: t=[u_[::-1] for u_ in t]
        A.append(t)
    x=K.ecrire(d,V,T,A); K.lire(x); open(s,'wb').write(x); print('mur invisible',len(d),'->',len(x))
if __name__=='__main__': main(*sys.argv[1:3]); mur(*sys.argv[3:5])
