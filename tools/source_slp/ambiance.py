"""choisit, par zone, de combien monter l'ambiance pour que le gris (<=1) puisse atteindre la lumiere de MoT -> ambiance.json. Maxi x1.6 (meubles et personnages la recoivent aussi)."""
import pickle,json,numpy as np
R=pickle.load(open('/tmp/R.pkl','rb')); D={}; MAXI=1.6
for n,z,a,G,B in R:
    e={}
    for s in np.round(np.arange(1,MAXI+.01,.1),1):
        b=np.minimum(a*s,1); g=np.clip(((G-B)*b).sum(-1)/(b*b).sum(),0,1); e[float(s)]=np.abs(np.minimum(g[:,None]*b+B,1)-np.minimum(G,1)).mean()
    m=min(e.values()); s=min(k for k,v in e.items() if v<=max(.03,m+.004)); D[z]=max(D.get(z,1),s)
for z in ('VisArea08','VisArea09'): D[z]=1.0            # couloir marron valide en jeu
for k in range(42,50): D['VisArea%d'%k]=min(D['VisArea%d'%k],1.3)   # grande salle : le cyclotron n'a pas de lightmap
json.dump(D,open('/tmp/slp/ambiance.json','w')); print(D)
