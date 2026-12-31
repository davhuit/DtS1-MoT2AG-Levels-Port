"""Repare la collision de la passerelle du cyclotron : coins du dessus remontes + fentes bouchees. python3 passerelle.py dossier_entree dossier_sortie"""
from trous import *
import sys
HAUT=0
def lire(d):
    a=d.find(b'COLS'); assert u(d,a+8)==1; p=a+12; assert d[p:p+4]==b'CSHP'; q=p+8; ln=u(d,q); q+=4+ln+8+28; hv=q; nv=u(d,q); V=[list(struct.unpack_from('<3f',d,q+4+12*i)) for i in range(nv)]; q+=4+12*nv
    nf=u(d,q); T=[list(struct.unpack_from('<3H',d,q+4+6*i)) for i in range(nf)]; q+=4+6*nf; assert d[q:q+4]==b'CTRE'; n=u(d,q+8); assert u(d,q+4)==33*n+4
    N=[struct.unpack_from('<BII',d,q+12+33*i+24) for i in range(n)]; m=q+8+u(d,q+4); assert d[m:m+4]==b'CMID' and u(d,m+8)==nf; assert d[m+12]==0; M=list(d[m+13:m+13+nf]); fin=m+13+nf; assert fin==p+8+u(d,p+4)==a+8+u(d,a+4),(fin,p+8+u(d,p+4),a+8+u(d,a+4)); assert fin==8+u(d,4) and d[fin:fin+4]==b'SDVS',(fin,8+u(d,4),d[fin:fin+4])
    return a,p,hv,V,T,N,fin,M
def ecrire(d,V,T,ajout,oter=()):   # oter : faces supprimees (parois cachees dans la fente)
    a,p,hv,V0,T0,N,fin,M=lire(d); nT=len(T)
    def arbre(i): ty,l,r=N[i]; return (('t',l) if ty&1 else arbre(l),('t',r) if ty&2 else arbre(r))
    def elague(n):
        if n[0]=='t': return None if n[1] in oter else n
        x,y=elague(n[0]),elague(n[1]); return y if x is None else x if y is None else (x,y)
    R=elague(arbre(0)); f=len(T); T=T+[t for q in ajout for t in q]
    for q in range(len(ajout)): R=(R,(('t',f),('t',f+1))); f+=2
    out=[]
    def boite(n):
        if n[0]=='t': P=np.array([V[i] for i in T[n[1]]]); return P.min(0),P.max(0)
        x,y=boite(n[0]),boite(n[1]); return np.minimum(x[0],y[0]),np.maximum(x[1],y[1])
    def pose(n):
        me=len(out); out.append(None); ty=0; r=[]
        for b,k in enumerate(n):
            if k[0]=='t': ty|=1<<b; r.append(k[1])
            else: r.append(pose(k))
        lo,hi=boite(n); out[me]=struct.pack('<6fBII',*((lo+hi)/2),*((hi-lo)/2),ty,*r); return me
    sys.setrecursionlimit(10000); pose(R)
    c=struct.pack('<I',len(V))+b''.join(struct.pack('<3f',*v) for v in V)+struct.pack('<I',len(T))+b''.join(struct.pack('<3H',*t) for t in T)
    c+=b'CTRE'+struct.pack('<II',33*len(out)+4,len(out))+b''.join(out)
    
    mat=[M[k] for k,t in enumerate(T0) if ny([V0[i] for i in t])>.9 and abs(np.mean([V0[i][1] for i in t])-HAUT)<.3]; mat=max(set(mat),key=mat.count) if mat else M[0]
    M=M+[mat]*(len(T)-nT); c+=b'CMID'+struct.pack('<IIB',5+len(M),len(M),0)+bytes(M); cs=d[p+8:hv]+c; co=d[a+8:p]+b'CSHP'+struct.pack('<I',len(cs))+cs; x=d[:a]+b'COLS'+struct.pack('<I',len(co))+co
    body=d[fin+8:]; vs=body[4+u(body,0):]; o=len(x); pad=-(o+12)%4
    x=bytearray(x+b'SDVS'+struct.pack('<I',4+pad+len(vs))+struct.pack('<I',pad)+bytes(pad)+vs); struct.pack_into('<I',x,4,o-8); return bytes(x)
def ny(t): t=np.array(t); q=np.cross(t[1]-t[0],t[2]-t[0]); return q[1]/(np.linalg.norm(q)+1e-9)
def remonte(V,T,bon,bas):   # sommets du dessus entre bas et bon -> bon (sommets neufs, le dessous ne bouge pas)
    neuf={}
    for t in T:
        P=[V[i] for i in t]
        if ny(P)>.9 and all(bas-.02<=v[1]<=bon+.02 for v in P):
            for k in range(3):
                if V[t[k]][1]<bon-.02:
                    i=t[k]
                    if i not in neuf: neuf[i]=len(V); V.append([V[i][0],bon,V[i][2]])
                    t[k]=neuf[i]
    return len(neuf)
def dalle(V,x0,x1,z0,z1,y): return dalle4(V,[(x0,z0),(x0,z1),(x1,z1),(x1,z0)],y)
def dalle4(V,C,y):
    b=len(V); V+=[[x,y,z] for x,z in C]; q=[[b,b+1,b+2],[b,b+2,b+3]]
    if ny([V[i] for i in q[0]])<0: q=[t[::-1] for t in q]
    return q
if __name__=='__main__':
    E_,S_=sys.argv[1:3]; os.makedirs(S_,exist_ok=True)
    POS={1:(-296.5,.29,160.67),2:(-159.72,10.08,163.28),3:(-159.15,.29,51.39),4:(-297.32,.29,51.97)}
    for i in (2,3,4):
        f='%s/cyclotron%d.SMF'%(E_,i); d=open(f,'rb').read(); _,_,_,V,T,_,_,_=lire(d); p=POS[i]; HAUT=10.2-p[1]; assert ecrire(d,[v[:] for v in V],[t[:] for t in T],[])==d or print('reecriture non identique',i) is None
        p=POS[i]; L=lambda x0,x1,z0,z1,y=10.25: dalle(V,x0-p[0],x1-p[0],z0-p[2],z1-p[2],y-p[1])
        A=[]; n=0
        if i==2: n=remonte(V,T,10.06-p[1],9.57-p[1])
        oter=set()
        if i==2:   # jonction palier d'escalier / passerelle : fente + trou du coin contre la rambarde
            W0=np.array(V)+np.array(p); C=np.array([-113.35,167.96]); dd=np.array([-153.6,201.65])-C; dd/=np.linalg.norm(dd); nn=np.array([-dd[1],dd[0]]); nn*=np.sign(nn@np.array([1,1]))
            for k,t in enumerate(T):
                w=W0[t]; e=np.abs((w[:,[0,2]]-C)@nn)
                if (e<.4).all() and w[:,1].min()>9.4 and w[:,1].max()<10.2 and abs(ny(w))<.1: oter.add(k)
            loc=lambda Q:[(x-p[0],z-p[2]) for x,z in Q]
            A.append(dalle4(V,loc([C+dd*a+nn*b for a,b in ((-1.5,-4),(-1.5,4),(18.5,4),(18.5,-4))]),10.09-p[1]))
            e2=np.array([-91.19,120.39])-C; L2=np.linalg.norm(e2); e2/=L2; n2=np.array([-e2[1],e2[0]]); n2*=np.sign(n2@np.array([1,0]))
            A.append(dalle4(V,loc([C+e2*a+n2*b for a,b in ((-2,-3),(-2,1.1),(L2,1.1),(L2,-3))]),10.09-p[1])); print('parois otees',len(oter))
        if i==3: n=remonte(V,T,10.25-p[1],9.76-p[1]); A=[L(-170,-91,106.5,108.9,10.25)]
        if i==4: A=[L(-364,-283,106.8,109.1)]; A+=[L(-231.1,-228.3,-4,28)]
        x=ecrire(d,V,T,A,oter); open('%s/cyclotron%d.SMF'%(S_,i),'wb').write(x); C=cols_tris(x)[0]; W=C[3]+np.array(p)
        print(i,'sommets remontes',n,'dalles',len(A),len(d),'->',len(x),'penches restants',sum(ny(t)>.9 and np.ptp(t[:,1])>.05 and 8.5<t[:,1].mean()<11 for t in W[C[4]])); lire(x)
