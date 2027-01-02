from salle2 import *
import os
H=os.path.expanduser('~/mnt/'); G=H+"Alekhine's Gun/"; T=512
pos=np.array([-44.4,45.9,-506.6])
c=bloc(F,b'HSRB'); S=[]
for m in re.finditer(rb'models:([ -~]{3,100})\.smf\0',c,re.I):
    p=struct.unpack_from('<3f',c,m.end()+13)
    if abs(p[0]+44.4)<60 and abs(p[2]+506.6)<65 and 28<p[1]<66: S.append((m.group(1).decode(),p,struct.unpack_from('<3f',c,m.end()+25),struct.unpack_from('<4f',c,m.end()+37)))
piece=[s for s in S if 'laboratory_cab1' in s[0].lower()][0]
def charge(s):
    f=G+'Models/'+s[0].replace('\\','/')+'.smf'
    if not os.path.exists(f):
        import glob
        d,b=os.path.split(f); f=[x for x in glob.glob(d+'/*')+[] if os.path.basename(x).lower()==b.lower()][0]
    V,N,Tr,U,_=smf(f); A=rot(s[3]); return V*np.array(s[2])@A.T+np.array(s[1]),N@A.T,Tr,U
if __name__=='__main__':
    print(piece); w,N,Tr,U=charge(piece); print(w.min(0),w.max(0)); P,M,K=raster(w,N,Tr,U,T); L=lampes(P,M)
    t=open(H+'AG_Tools/Editor/Lightmaps/ProjectY/laboratory_cab1_n2Lightmap.tga','rb').read(); g=np.frombuffer(t,'u1',T*T*3,18).reshape(T,T,3)[...,0]/255.
    for r in LAMPES:
        if abs(r[1][0]+44)<60 and abs(r[1][2]+506)<65 and 28<r[1][1]<70: print('lampe',[round(v,1) for v in r[1]],r[2][:3],r[3],r[4])
    sel=K&(P[...,0]>-30)&(P[...,2]<-535)&(np.abs(M[...,1])<.3)
    for y in range(30,62,4):
        k=sel&(np.abs(P[...,1]-y)<1.5); print(y,k.sum(),'gris moy %.3f min %.3f ; lampes %.2f'%(g[k].mean(),g[k].min(),L[k].mean()) if k.any() else '')
    print('zone gris<0.05 : %.1f %% de la piece'%(100*(g[K]<.05).mean()),'gris moyen %.2f'%g[K].mean())
