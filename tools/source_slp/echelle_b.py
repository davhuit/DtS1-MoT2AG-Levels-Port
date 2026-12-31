"""Echelle interieure du cyclotron (B). Le jeu recule le perso de 7 u quand il lache : il finissait DANS la rambarde (z 132.5).
1) boite de l'echelle avancee de 1.5 u vers les barreaux ; 2) collision de la rambarde refaite avec un renfoncement en face de l'echelle (l'image ne change pas).
python3 echelle_b.py entree.slp sortie.slp cyclotron2_original.SMF cyclotron2_sortie.SMF"""
import sys,struct
import numpy as np
from y2 import blocs
import passerelle as K, decor as D
P=struct.pack; DZ=1.5
def slp(e,s):
    d=open(e,'rb').read(); c,h,l=D.ECH[1]; a=D.echelle(1,c,h,l); b=D.echelle(1,(c[0],c[1],c[2]+DZ),h,l); assert len(a)==len(b) and d.count(a)==1,(d.count(a))
    r=d.replace(a,b); assert len(r)==len(d); open(s,'wb').write(r); print(s,'boite z',c[2],'->',c[2]+DZ)
def smf(e,s):
    o=np.array((-159.72,10.08,163.28)); d=open(e,'rb').read(); _,_,_,V,T,_,_,_=K.lire(d); K.HAUT=.12; W=(np.array(V)+o)[np.array(T)]
    lo,hi=W.min(1),W.max(1); m=(lo[:,2]>132.3)&(hi[:,2]<132.7)&(abs(lo[:,0]+229.5)<.3)&(abs(hi[:,0]+203.2)<.3); oter=set(np.nonzero(m)[0].tolist()); print('faces de rambarde retirees',len(oter))
    A=[]
    def boite(p,q,y0,y1,ep=.3):   # paroi verticale de p a q (x,z), epaisse de ep vers le vide
        p,q=np.array(p,float),np.array(q,float); n=np.array([(q-p)[1],-(q-p)[0]]); n/=np.linalg.norm(n); n*=1 if n[1]<0 else -1; n*=ep
        C=[(p[0],y0,p[1]),(q[0],y0,q[1]),(q+n)[[0]].tolist()+[y0]+(q+n)[[1]].tolist(),(p+n)[[0]].tolist()+[y0]+(p+n)[[1]].tolist()]; C=[tuple(c) for c in C]; C+=[(x,y1,z) for x,_,z in C]
        k=len(V); V.extend([list(np.array(c)-o) for c in C]); mid=np.mean(C,0)-o
        for f in ((0,1,2,3),(4,5,6,7),(0,1,5,4),(3,2,6,7),(0,3,7,4),(1,2,6,5)):
            t=[[k+f[0],k+f[1],k+f[2]],[k+f[0],k+f[2],k+f[3]]]; a,b,c=[np.array(V[i]) for i in t[0]]
            if np.cross(b-a,c-a)@((a+c)/2-mid)<0: t=[u[::-1] for u in t]
            A.append(t)
    zr,zb=132.6,129.3
    boite((-229.5,zr),(-223.6,zr),9.6,21.2); boite((-223.6,zr),(-222.4,zb),9.6,30.); boite((-222.4,zb),(-211.4,zb),9.6,30.); boite((-211.4,zb),(-210.2,zr),9.6,30.); boite((-210.2,zr),(-203.2,zr),9.6,21.2)
    A.append(K.dalle(V,-224.-o[0],-210.-o[0],128.9-o[2],134.5-o[2],10.06-o[1]))
    plat=[t for q in A for t in q]; oter=sorted(oter); assert len(oter)==6
    for i,t in zip(oter,plat): T[i]=list(t)   # les 6 anciennes faces deviennent les 6 premieres nouvelles
    A=[plat[i:i+2] for i in range(6,len(plat),2)]; x=K.ecrire(d,V,T,A); K.lire(x); open(s,'wb').write(x); print('cyclotron2',len(d),'->',len(x))
if __name__=='__main__': slp(*sys.argv[1:3]); smf(*sys.argv[3:5])
