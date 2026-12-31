# Lightmaps MoT -> Alekhine : pour chaque salle, position/normale de chaque point de la lightmap (UV2), lumiere des lampes, cible MoT (2 x lightmap)
import sys; sys.path.insert(0,'/tmp/slp')
from construire_projecty import *
import numpy as np, glob, os
from PIL import Image
MOT="/mnt/user-data/uploads/Death to Spies Moment of Truth/Levels/ProjectY/ProjectY.SWD"
F=open(MOT,'rb').read(); LAMPES=lampes_mot(bloc(F,b'STIL'))
def smf(p):
    d=open(p,'rb').read(); a=d.find(b'VRTS'); n=u(d,a+4); pad=u(d,a+8); V=np.frombuffer(d,'<f4',(n-4-pad)//4,a+12+pad).reshape(-1,3)
    a=d.find(b'NRML'); N=np.frombuffer(d,'<f4',u(d,a+4)//4,a+8)
    N=N.reshape(-1,3) if N.size==V.size else np.frombuffer(d,'<f4',V.size,a+8+u(d,a+4)-V.size*4).reshape(-1,3)
    a=d.find(b'FACE'); T=np.frombuffer(d,'<u2',u(d,a+4)//2,a+8).reshape(-1,3).astype(int).copy(); U=None
    g=d.find(b'MGRP'); vb=fb=0      # indices relatifs au groupe de matiere
    for i in range(u(d,g+8)):
        _,nv,nf=struct.unpack_from('<HII',d,g+12+22*i); T[fb:fb+nf]+=vb; vb+=nv; fb+=nf
    assert vb==len(V) and fb==len(T); a=0
    while 1:
        a=d.find(b'TCNL',a+4)
        if a<0: break
        if u(d,a+8)==1 and u(d,a+4)==4+len(V)*8: U=np.frombuffer(d,'<f4',len(V)*2,a+12).reshape(-1,2)
    return V,N,T,U,d.count(b'VRTS')
def rot(q):
    x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def salles():
    c=bloc(F,b'HSRB'); S={}
    for m in re.finditer(rb'models:([ -~]*laboratory_[ -~]{2,60})\.smf\0',c,re.I): S[m.group(1).split(b'\\')[-1].decode().lower()]=(np.array(struct.unpack_from('<3f',c,m.end()+13)),struct.unpack_from('<4f',c,m.end()+37))
    return S
def raster(V,N,T,U,R=256):
    P=np.zeros((R,R,3)); M=np.zeros((R,R,3)); K=np.zeros((R,R),bool)
    for t in T:
        p=U[t]*R; x0,y0=np.floor(p.min(0)-.5).astype(int); x1,y1=np.ceil(p.max(0)+.5).astype(int); x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,R),min(y1,R)
        if x1<=x0 or y1<=y0: continue
        X,Y=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5); a,b,c=p; D=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(D)<1e-9: continue
        w1=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/D; w2=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/D; w0=1-w1-w2; k=(w0>-.02)&(w1>-.02)&(w2>-.02)
        W=np.stack([w0,w1,w2],-1)[k]; P[y0:y1,x0:x1][k]=W@V[t]; M[y0:y1,x0:x1][k]=W@N[t]; K[y0:y1,x0:x1]|=k
    return P,M/np.maximum(np.linalg.norm(M,axis=-1,keepdims=True),1e-6),K
def lampes(P,M,force=1.8):
    O=np.zeros(P.shape)
    for r in LAMPES:
        d=np.array(r[1])-P; l=np.linalg.norm(d,axis=-1); k=l<r[3]
        if k.any(): O[k]+=(force*r[4]*np.clip((d[k]*M[k]).sum(-1)/l[k],0,1)*(1-(l[k]/r[3])**2)**2)[:,None]*np.array(r[2][:3])
    return O
