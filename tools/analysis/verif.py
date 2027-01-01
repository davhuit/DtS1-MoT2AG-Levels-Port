import sys; sys.path.insert(0,'/tmp/slp')
import re as _r
src=open('/tmp/slp/trous3.py').read().split("if __name__")[0]
def charge(dos):
    g={}; exec(src.replace('/tmp/hall/c*',dos+'/c*'),g); return g
from trous import *
for dos in ('/tmp/hall','/tmp/hall2'):
    if dos=='/tmp/hall2':
        import shutil; shutil.copy('/tmp/hall/cyclotron1.SMF','/tmp/hall2/')
    g=charge(dos); CT=[t for n,t in g['CT'] if 8<t[:,1].mean()<12]; ny=g['ny']; up=[t for t in CT if ny(t)[0]>.6]; dn=[t for t in CT if ny(t)[0]<-.6]
    def cov(L,x,z):
        r=[]
        for t in L:
            M=np.array([t[:,0],t[:,2],[1,1,1]]); 
            if abs(np.linalg.det(M))<1e-6: continue
            w=np.linalg.solve(M,[x,z,1])
            if (w>-1e-6).all(): r.append(w@t[:,1])
        return r
    # parcours : milieu de la passerelle le long du bord exterieur, 2 a 5 unites vers l'interieur
    B=[(-113.3,168),(-91.2,120.4),(-91,107.9),(-91,107.4),(-90.9,88.6),(-113,41)]; tr=mince=tot=0; h=[]
    for a,b in zip(B,B[1:]):
        a,b=np.array(a),np.array(b); L=np.linalg.norm(b-a); n=np.array([-(b-a)[1],(b-a)[0]])/L
        if n@(np.array([-160,110])-a)<0: n=-n
        for s in np.arange(0,L,.1):
            for e in (.5,2,4,6):
                x,z=a+(b-a)*s/L+n*e; U=cov(up,x,z); D=cov(dn,x,z); tot+=1
                if not U: tr+=1
                else: h.append(max(U)); mince+=bool(D) and max(U)-max(D)<.3
    print(dos,'points',tot,'sans sol',tr,'sol trop mince',mince,'hauteur',round(min(h),2),round(max(h),2))
