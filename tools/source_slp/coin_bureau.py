"""Coin tout noir du bureau du colonel (a droite du coffre). La lightmap retire la lumiere calculee du lustre ; la ou un meuble fait de l'ombre, il ne restait rien.
On garde donc un fond de lumiere dans les ombres de MoT : gris >= 1,2 x min(2 x lightmap MoT, 0,35) / ambiance, seulement dans les zones sombres de la lightmap.   python3 coin_bureau.py  (relit l'original dans _vieux\\avant_coin)"""
from coin2 import *
import shutil
from scipy.ndimage import distance_transform_edt
NOM='laboratory_cab1_n2Lightmap.tga'; E=H+'AG_Tools/Editor/Lightmaps/ProjectY/'+NOM; V=H+'AG_Tools/MoT_vers_AG/_vieux/avant_coin/'; os.makedirs(V,exist_ok=True)
if not os.path.exists(V+NOM): shutil.copy(E,V+NOM)
w,N,Tr,U=charge(piece); P,M,K=raster(w,N,Tr,U,T); L=lampes(P,M).mean(-1); J=2*np.asarray(lms()['laboratory_cab04Lightmap'].resize((T,T),Image.BOX)).astype(float).mean(-1)/255
t=bytearray(open(V+NOM,'rb').read()); g=np.frombuffer(bytes(t),'u1',T*T*3,18).reshape(T,T,3)[...,0]/255.
k=K&(g>.15)&(g<.85); a=np.median((J-L)[k]/g[k]); s=np.clip(1.2*np.minimum(J,.35)/a,0,1)*np.clip((.95-J)/.35,0,1); ok=K&(J>.06); i=distance_transform_edt(~ok,return_indices=True)[1]; s=s[i[0],i[1]]
n=np.maximum(g,s); print('ambiance %.2f ; change %.1f %% des points de la piece, hausse moyenne la %.2f'%(a,100*((n>g+.01)&K).sum()/K.sum(),(n-g)[(n>g+.01)&K].mean())); z=K&(g<.05); print('anciens points noirs : %.2f -> %.2f (x ambiance = %.2f)'%(g[z].mean(),n[z].mean(),n[z].mean()*a))
t[18:18+T*T*3]=np.repeat((n*255+.5).astype('u1')[...,None],3,2).tobytes(); open(E,'wb').write(t); Image.fromarray(np.hstack([(g*255).astype('u1'),(n*255).astype('u1')])).save(H+'AG_Tools/MoT_vers_AG/_vieux/envoi_git/v0102/coin.png')
