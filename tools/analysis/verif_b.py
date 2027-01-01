import sys; sys.path.insert(0,'/tmp/ed')
from geo import *
f='/mnt/user-data/outputs/cyclotron2.SMF'; W=charge(f); W0=charge()
def D(x,z,W):
    best=99
    for t in W:
        n=np.cross(t[1]-t[0],t[2]-t[0]); n=n/(np.linalg.norm(n)+1e-9)
        if abs(n[1])>.5 or t[:,1].max()<11 or t[:,1].min()>28: continue
        for i,j in((0,1),(1,2),(2,0)):
            a,b=t[i][[0,2]],t[j][[0,2]]; ab=b-a; u=np.clip(((x,z)-a)@ab/(ab@ab+1e-9),0,1); best=min(best,np.linalg.norm(a+u*ab-(x,z)))
    return round(float(best),2)
print('avant',D(-217,133.72,W0),'apres',D(-217,135.22,W)); print('bords du renfoncement',[D(-217+k,135.22,W) for k in(-3,-2,2,3)]); print('marche vers la gauche/droite z137:',[D(x,137,W) for x in(-227,-222,-217,-212,-206)],'avant',[D(x,137,W0) for x in(-227,-222,-217,-212,-206)])
# arbre : chaque face presente une seule fois
d=open(f,'rb').read(); _,_,_,V,T,N,_,_=K.lire(d); c=[]
for ty,l,r in N:
    if ty&1:c.append(l)
    if ty&2:c.append(r)
print('arbre complet',sorted(c)==list(range(len(T))))
