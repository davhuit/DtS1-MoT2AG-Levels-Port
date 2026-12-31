"""Personnage de MoT (SMF v202, squelette 'bone ...') -> modele pour Alekhine's Gun (SMF v203, squelette 'hgbip_...').
Chaque os de MoT est aligne sur l'os equivalent d'Alekhine (posture de depart), le corps suit, puis les poids sont renommes."""
from sq import *
P=struct.pack
N_M,W_M,P_M=None,None,None
def conj(n): 
    N,W,Pa=squel(n,True); return N,W,Pa,{a:w[1] for a,w in zip(N,W)},{a:w[0] for a,w in zip(N,W)}
NA,WA,PA,JA,RA=conj('ag'); IA={n:i for i,n in enumerate(NA)}
def nom_ag(n):
    s={'L':'L','R':'R'}.get(n[-1]); 
    if n in('ctrl Pivot','bone Spine 1'): return 'hgbip_Spine'
    if n=='bone Spine 2': return 'hgbip_Spine2_Scripted'
    if n=='bone Neck': return 'hgbip_Neck1'
    if n=='bone Head': return 'hgbip_Head'
    m=re.match(r'grm_bone_finger_(\d)_(\d)_(\w)',n)
    if m: k,j,c=m.groups(); return 'hgbip_%s_Finger%s%s'%(c.upper(),k,'' if j=='1' else str(int(j)-1))
    if n.startswith('test_twist'): return 'hgbip_%s_ForeTwist2_Help'%n[-1]
    return {'bone Hip':'hgbip_%s_Thigh_Help','bone Calf':'hgbip_%s_Calf_Help','bone Foot':'hgbip_%s_Foot','bone Toes':'hgbip_%s_Toe01','bone Clavicle':'hgbip_%s_Clavicle_Help','bone UpperArm':'hgbip_%sUpArmTwist_Help','bone Forearm':'hgbip_%s_ForeTwist_Help','bone Hand':'hgbip_%s_Hand'}[n[:-2]]%s
def unit(v): return v/np.linalg.norm(v)
def aligne(a,b):
    a,b=unit(a),unit(b); v=np.cross(a,b); c=a@b; K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
def repere(x,y): x=unit(x); z=unit(np.cross(x,y)); return np.stack([x,np.cross(z,x),z],1)
def _ref():
    P=[];D=[];Z=[]
    for f in('hgMajor','hgScientist','hgRangerUS'):
        d,a,e,c=corps('/tmp/pers/persos/ag/%s.SMF'%f); V=np.frombuffer(c[b'VRTS'][0][1][7:],'<f4').reshape(-1,3); _,B,w=skin(c[b'VSKN'][0][1]); x=np.zeros((len(V),70))
        for k in range(3): np.add.at(x,(np.arange(len(V)),B[:,k]),w[:,k])
        t=x[:,IA['hgbip_Head']]+x[:,27:36].sum(1)+x[:,46:50].sum(1); x4=np.stack([x[:,IA['hgbip_Spine2_Scripted']],x[:,IA['hgbip_Neck1']],t],1); q=(V[:,1]>15.2)&(V[:,1]<17.3)&(np.abs(V[:,0])<1.1)&(x4.sum(1)>.95); P.append(V[q]); D.append(x4[q]/x4[q].sum(1,keepdims=True))
        q=(t>.9)&(np.abs(V[:,1]-17.3)<.35); Z.append((V[q,2].min()+V[q,2].max())/2)
    return np.concatenate(P),np.concatenate(D),float(np.mean(Z))
REF_P,REF_D,REF_Z=_ref()
SOL=[0]; CORPS=[None]
def articulations(NM,JM,V,B,w):
    # centre du membre au niveau de chaque articulation, mesure sur le corps
    J=dict(JM); ix={n:i for i,n in enumerate(NM)}
    for s in 'LR':
        for amont,av in (('bone Calf ','bone Hip '),('bone Forearm ','bone UpperArm '),('bone Foot ','bone Calf '),('bone Hand ','bone Forearm ')):
            bout=amont in('bone Foot ','bone Hand '); os_=[ix[av+s]]+([] if bout else [ix[amont+s]]); m=(np.isin(B,os_)*w).sum(1)>.5; X=V[m]
            a=unit(J[amont+s]-J[av+s]); c=J[amont+s].copy()
            for _ in range(6):
                h=(X-c)@a; q=np.abs(h)<.7
                if q.sum()<6: q=np.argsort(np.abs(h))[:12]
                k=X[q]; k=k-np.outer((k-c)@a,a); c2=(k.min(0)+k.max(0))/2; c2+=a*((c-c2)@a); c=c2; a=unit(c-J[av+s])
            J[amont+s]=c
    return J
def transfo(sk):
    NM,WM,PM,JM,RM=conj(sk); T={}; JM=articulations(NM,JM,*CORPS[0])
    for n in NM:
        a=nom_ag(n); s=n[-1]; m=re.match(r'grm_bone_finger_(\d)_(\d)_(\w)',n); R=np.eye(3); e=1.; d=None
        suite={'bone Hip':'bone Calf ','bone Calf':'bone Foot ','bone UpperArm':'bone Forearm ','bone Forearm':'bone Hand '}
        if n[:-2] in suite: d=(JM[suite[n[:-2]]+s]-JM[n],JA[nom_ag(suite[n[:-2]]+s)]-JA[a])
        elif n.startswith('test_twist'): n0='bone Forearm '+s; T[n]=(n0,); continue
        elif n[:-2]=='bone Hand':
            q=s.lower(); f=lambda k:JM['grm_bone_finger_%d_1_%s'%(k,q)]; g=lambda k:JA['hgbip_%s_Finger%d'%(s,k)]
            R=repere(g(2)-JA[a],g(1)-g(4))@repere(f(2)-JM[n],f(1)-f(4)).T
        elif m:
            k,j,q=m.groups(); j=int(j); j0=min(j,2); f=lambda j:JM['grm_bone_finger_%s_%d_%s'%(k,j,q)]; g=lambda j:JA['hgbip_%s_Finger%s%s'%(q.upper(),k,'' if j==1 else j-1)]
            H=T['bone Hand '+q.upper()][0]; dm,da=f(j0+1)-f(j0),g(j0+1)-g(j0); R=aligne(H@dm,da)@H; e=np.linalg.norm(da)/np.linalg.norm(dm); e=min(max(e,.8),1.25); ax=unit(da)
        if d is not None: R=aligne(*d); e=np.linalg.norm(d[1])/np.linalg.norm(d[0]); ax=unit(d[1])
        S=np.eye(3)+(e-1)*np.outer(ax,ax) if e!=1 else np.eye(3)
        T[n]=(R,S@R,JM[n],JA[a])
    for n in list(T):
        if len(T[n])==1: T[n]=T[T[n][0]]
    fy=-0.02-SOL[0]
    for s in 'LR':
        t=JA['hgbip_%s_Foot'%s]-JM['bone Foot '+s]; t[1]=fy
        for n in('bone Foot ','bone Toes '): T[n+s]=(np.eye(3),np.eye(3),np.zeros(3),t)
    # tronc : deplacement interpole entre le bassin et le cou
    b0=(JM['bone Hip L']+JM['bone Hip R'])/2; b1=(JA['hgbip_L_Thigh_Help']+JA['hgbip_R_Thigh_Help'])/2; c0=JM['bone Neck']; Vb,Bb,wb=CORPS[0]; h=((Bb==NM.index('bone Head'))*wb).sum(1)>.9
    q=h&(np.abs(Vb[:,1]-17.3)<.35); dep=np.array([-(Vb[q,0].min()+Vb[q,0].max())/2, JA['hgbip_RUpArmTwist_Help'][1]-(JM['bone UpperArm L'][1]+JM['bone UpperArm R'][1])/2, REF_Z-(Vb[q,2].min()+Vb[q,2].max())/2]); c1=c0+dep
    for n in('bone Neck','bone Head'): T[n]=(np.eye(3),np.eye(3),np.zeros(3),dep)
    T['tronc']=(b0,b1,c0,c1); return NM,JM,RM,T
def deplace(V,NN,TT,B,w,sk):
    SOL[0]=V[:,1].min(); CORPS[0]=(V,B,w); NM,JM,RM,T=transfo(sk); b0,b1,c0,c1=T['tronc']; o=np.zeros_like(V,dtype=float); n=np.zeros_like(o); t=np.zeros_like(o)
    k=np.clip((V[:,1]-b0[1])/(c0[1]-b0[1]),0,1)[:,None]; tr=V+(1-k)*(b1-b0)+k*(c1-c0)
    for i,nm in enumerate(NM):
        for c in range(B.shape[1]):
            q=(B[:,c]==i)&(w[:,c]>0)
            if not q.any(): continue
            z=w[q,c][:,None]
            if nm in('ctrl Pivot','bone Spine 1','bone Spine 2') or 'Clavicle' in nm: 
                x=tr[q]; R=np.eye(3)
                if 'Clavicle' in nm: # epaule : suit l'articulation du bras
                    s=nm[-1]; u0=JM['bone UpperArm '+s]; u1=JA['hgbip_%sUpArmTwist_Help'%s]; h=np.clip((V[q]-JM[nm])@(u0-JM[nm])/((u0-JM[nm])@(u0-JM[nm])),0,1)[:,None]; x=(1-h)*x+h*(V[q]-u0+u1)
            else: R,S,a,b=T[nm]; x=(V[q]-a)@S.T+b
            o[q]+=z*x; n[q]+=z*(NN[q]@R.T); t[q]+=z*(TT[q,:3]@R.T)
    n/=np.linalg.norm(n,axis=1)[:,None]+1e-9; t/=np.linalg.norm(t,axis=1)[:,None]+1e-9
    # poids
    D=np.zeros((len(V),70))
    for i,nm in enumerate(NM):
        for c in range(B.shape[1]):
            q=(B[:,c]==i)&(w[:,c]>0)
            if not q.any(): continue
            a=nom_ag(nm); z=w[q,c]
            def seg(p0,p1,r): d=p1-p0; return np.clip(((o[q]-p0)@d/(d@d)-r[0])/(r[1]-r[0]),0,1)
            if nm=='bone Spine 2':
                y=o[q][:,1]; h=np.clip((y-JA['hgbip_Spine1'][1]+.6)/(JA['hgbip_Spine2_Scripted'][1]-JA['hgbip_Spine1'][1]+.3),0,1); D[q,IA['hgbip_Spine1']]+=z*(1-h); D[q,IA[a]]+=z*h
            elif 'UpperArm' in nm: s=nm[-1]; b='hgbip_%sUpArmTwist2_Help'%s; h=seg(JA[a],JA['hgbip_%s_ForeTwist_Help'%s],(.35,.75)); D[q,IA[a]]+=z*(1-h); D[q,IA[b]]+=z*h
            elif 'Forearm' in nm: s=nm[-1]; b='hgbip_%s_ForeTwist2_Help'%s; h=seg(JA[a],JA['hgbip_%s_Hand'%s],(.35,.75)); D[q,IA[a]]+=z*(1-h); D[q,IA[b]]+=z*h
            else: D[q,IA[a]]+=z
    ih,ic,isp=NM.index('bone Head'),NM.index('bone Neck'),NM.index('bone Spine 2'); f=lambda i:((B==i)*w).sum(1); wh,wc,wsp=f(ih),f(ic),f(isp)
    cou=(wh+wc+wsp>.98)&(np.abs(o[:,0])<1.0)&(o[:,1]>15.5)&(o[:,1]<17.0)&(((wh<.98)&(wsp<.999))|((wh>=.98)&(o[:,2]>-1.0+.0*o[:,1])&(o[:,1]<16.75)))
    for i in np.where(cou)[0]:
        d2=((REF_P-o[i])**2).sum(1); k=np.argsort(d2)[:8]; z=1/(d2[k]+.01); x=(REF_D[k]*z[:,None]).sum(0)/z.sum()
        if wh[i]>=.98: h=np.clip((16.75-o[i,1])/.35,0,1)*np.clip((o[i,2]+1.0)/.25,0,1); x=h*x+(1-h)*np.array([0,0,1.])
        D[i]=0; D[i,IA['hgbip_Spine2_Scripted']],D[i,IA['hgbip_Neck1']],D[i,IA['hgbip_Head']]=x
    B3=np.argsort(-D,1)[:,:3]; w3=np.take_along_axis(D,B3,1); w3/=w3.sum(1,keepdims=True); B3[w3<=0]=0
    return o,n,t,B3,w3
def bloc(t,b): return t+P('<I',len(b))+b
def vrts(o,b): pad=(-(len(o)+12))&3; return b'VRTS'+P('<II',len(b)+4+pad,pad)+b'\0'*pad+b
def maillage(at,nom,parent,V,N,T,uv,F,G,skl=None,B=None,w=None):
    """at = position du noeud dans le fichier (alignement)"""
    s=b'MESH'+nom.encode()+b'\0'+P('<i',-1)+P('<I',len(parent)+1)+parent.encode()+b'\0'+P('<3f3f4f',0,0,0,1,1,1,0,0,0,1)+P('<4I',len(V),len(F),1,1)
    s+=bloc(b'FACE',F.astype('<u2').tobytes())+bloc(b'MGRP',P('<I',len(G))+b''.join(P('<HII3f',*g) for g in G)); s0=b'\0'*(at+8)+s; s+=vrts(s0,V.astype('<f4').tobytes())
    s+=bloc(b'NRML',N.astype('<f4').tobytes())+bloc(b'TCNL',P('<I',0)+uv.astype('<f4').tobytes())+bloc(b'TANG',T.astype('<f4').tobytes())
    if skl:
        k=np.zeros((len(V),3),dtype=[('b','<u2'),('w','<f4')]); k['b']=B; k['w']=w; s+=bloc(b'VSKN',skl+b'\0'+P('<I',3)+k.tobytes())
        ix=np.zeros((len(V),4),'u1'); pal=[]; a=0
        for g in G:
            q=slice(a,a+g[1]); p=sorted(set(B[q].ravel().tolist())); pal.append(p); z={b:i for i,b in enumerate(p)}; ix[q,:3]=np.vectorize(z.get)(B[q])[:,::-1]; a+=g[1]
        L=sum(pal,[]); L+=[0]*(len(L)&1); s+=bloc(b'BNPL',P('<I',69)+ix.tobytes()+P('<II',len(L),len(pal))+P('<%dH'%len(L),*L)+P('<%dI'%len(pal),*map(len,pal)))
    return b'NODE'+P('<I',len(s))+s
def noeuds(d):
    a=d.index(b'BLOD'); e=a+8+u(d,a+4); p=a+8; R=[]
    while p<e: n=u(d,p+4); R.append((d[p+8:p+12],d[p:p+8+n])); p+=8+n
    return R
def lire_mesh(x):
    p=12; q=x.index(b'\0',p); nom=x[p:q].decode(); p=q+1+4; n=u(x,p); p+=4+n; tr=struct.unpack_from('<10f',x,p); p+=40+16; c={}
    while p<len(x): t=x[p:p+4]; n=u(x,p+4); c.setdefault(t,[]).append(x[p+8:p+8+n]); p+=8+n
    f=lambda t,k:np.frombuffer(c[t][0],'<f4').reshape(-1,k).astype(float); g=c[b'MGRP'][0]
    r=dict(nom=nom,tr=tr,V=f(b'VRTS',3),N=f(b'NRML',3),T=f(b'TANG',4),uv=np.frombuffer(c[b'TCNL'][0][4:],'<f4').reshape(-1,2),F=np.frombuffer(c[b'FACE'][0],'<u2').reshape(-1,3),G=[struct.unpack_from('<HII3f',g,4+22*i) for i in range(u(g,0))])
    if b'VSKN' in c: _,r['B'],r['w']=skin(c[b'VSKN'][0])
    return r
# --- materiaux SDVS
def sdvs_lire(b):
    p=0; h=struct.unpack_from('<4I',b,0); p=16
    def s():
        nonlocal p; n=u(b,p); r=b[p+4:p+4+n]; p+=4+n; return r
    def noeud():
        nonlocal p; n=s(); v=s(); nc,na=struct.unpack_from('<2I',b,p); p+=8; A=[]
        for _ in range(na):
            an=s(); k=u(b,p); p+=4; vs=[]
            for _ in range(k):
                t=u(b,p); p+=4
                if t==0: vs.append((0,s()))
                else: vs.append((t,b[p:p+4])); p+=4
            A.append((an,vs))
        return [n,v,A,[noeud() for _ in range(nc)]]
    r=noeud(); return h,r,p
def sdvs_ecrire(ver,r):
    c=[0,0,0]; S=lambda x:P('<I',len(x))+x
    def e(n):
        c[0]+=1; o=S(n[0])+S(n[1])+P('<2I',len(n[3]),len(n[2]))
        for an,vs in n[2]:
            c[1]+=1; c[2]+=len(vs); o+=S(an)+P('<I',len(vs))+b''.join(P('<I',t)+(S(v) if t==0 else v) for t,v in vs)
        return o+b''.join(map(e,n[3]))
    o=e(r); return P('<4I',ver,c[0]-1,c[1],c[2])+o
def mat_de(d):
    e=u(d,4)+8; t=d[e+8:]
    if u(d,8)==203: t=t[4+u(t,0):]
    return t
