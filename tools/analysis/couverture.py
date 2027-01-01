from visa import *
from mkzones import motportals
import numpy as np, glob, os, json
import salle
from salle import smf,rot
Z=[z for z,_ in motzones(open('visa.bin','rb').read())]; PR=motportals(open('prtl.bin','rb').read())
def faces(b): # triangles + normales
    V=np.array(b['V']); T=[]
    for s,n,*N in b['P']:
        ix=b['I'][s:s+n]
        for k in range(1,n-1): T.append((ix[0],ix[k],ix[k+1]))
    return V[np.array(T)]
def dedans(tri,Pt):
    """parite de rayons (direction oblique)"""
    d=np.array([.3713,.7419,.5583]); d/=np.linalg.norm(d); a,b,c=tri[:,0],tri[:,1],tri[:,2]; e1,e2=b-a,c-a; h=np.cross(d,e2); det=(e1*h).sum(1); ok=abs(det)>1e-9; a,e1,e2,h,det=a[ok],e1[ok],e2[ok],h[ok],det[ok]; f=1/det
    n=np.zeros(len(Pt),int)
    for i in range(0,len(Pt),4000):
        P=Pt[i:i+4000,None]; s=P-a; u_=f*(s*h).sum(-1); q=np.cross(s,e1); v=f*(q@d); t=f*(q*e2).sum(-1); n[i:i+4000]=((u_>=0)&(v>=0)&(u_+v<=1)&(t>0)).sum(1)
    return n%2==1
TR=[faces(z['bsp']) for z in Z]
def zones(Pt):
    r=np.full(len(Pt),-1)
    for i,t in enumerate(TR):
        lo,hi=t.reshape(-1,3).min(0),t.reshape(-1,3).max(0); k=np.where((r<0)&(Pt>=lo).all(1)&(Pt<=hi).all(1))[0]
        if len(k): r[k[dedans(t,Pt[k])]]=i
    return r
if __name__=='__main__':
    c=bloc(salle.F,b'HSRB') if 'bloc' in globals() else salle.bloc(salle.F,b'HSRB'); fs={os.path.basename(f)[:-4].lower():f for f in glob.glob('/tmp/smf/ProjectY/*')+glob.glob('/tmp/hall/l*')}
    for m in re.finditer(rb'models:([ -~]*laboratory_[ -~]{2,60})\.smf\0',c,re.I):
        nom=m.group(1).split(b'\\')[-1].decode().lower()
        if nom not in fs: continue
        pos=np.array(struct.unpack_from('<3f',c,m.end()+13)); q=struct.unpack_from('<4f',c,m.end()+37); V,N,T=smf(fs[nom])[:3]; A=rot(q); w=V@A.T+pos; t=w[T]; n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); ar=np.linalg.norm(n,axis=1); g=ar>1e-3; t=t[g]; ar=ar[g]; n=(N@A.T)[T[g]].mean(1); n/=np.linalg.norm(n,axis=1)[:,None]+1e-9
        rs=np.random.RandomState(1); k=rs.choice(len(t),6000,p=ar/ar.sum()); u1,u2=rs.rand(2,6000); s=u1+u2>1; u1[s],u2[s]=1-u1[s],1-u2[s]; P=t[k,0]+u1[:,None]*(t[k,1]-t[k,0])+u2[:,None]*(t[k,2]-t[k,0]); out=[]
        for e in (.5,1.5,3): out.append((zones(P+n[k]*e)<0))
        print('%-26s hors zone a 0.5 : %4.1f%%  1.5 : %4.1f%%  3 : %4.1f%%'%(nom,*[100*o.mean() for o in out]),end='')
        o=out[1]
        if o.mean()>.002: Q=(P+n[k]*1.5)[o]; NN=n[k][o]; print('  y',Q[:,1].min().round(1),Q[:,1].max().round(1),'plafond %.0f%%'%(100*(NN[:,1]<-.7).mean()),'sol %.0f%%'%(100*(NN[:,1]>.7).mean()),end='')
        print()
