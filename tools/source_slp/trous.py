from salle import *
import collections
def cols_tris(d):
    a=d.find(b'COLS'); out=[]
    if a<0: return out
    n=u(d,a+4); p=a+12; k=u(d,a+8)
    for _ in range(k):
        assert d[p:p+4]==b'CSHP',d[p:p+8]; L=u(d,p+4); q=p+8; ln=u(d,q); nm=d[q+4:q+4+ln-1]; q+=4+ln; ty=u(d,q); fl=u(d,q+4); q+=8; tr=struct.unpack_from('<7f',d,q); q+=28; 
        nv=u(d,q); V=np.frombuffer(d,'<f4',nv*3,q+4).reshape(-1,3).astype(float); q+=4+12*nv; nf=u(d,q); T=np.frombuffer(d,'<u2',nf*3,q+4).reshape(-1,3).astype(int)
        A=rot(tr[3:7]); out.append((nm,ty,fl,V@A.T+np.array(tr[:3]),T)); p+=8+L
    return out
def mats(d):
    g=d.find(b'MGRP'); r=[]
    for i in range(u(d,g+8)): r.append(struct.unpack_from('<HII',d,g+12+22*i))
    return r
if __name__=='__main__':
    for f in sorted(glob.glob('/tmp/smf/ProjectY/*reaktor*')):
        d=open(f,'rb').read(); 
        try: C=cols_tris(d)
        except Exception as e: print(f,repr(e)); continue
        V,N,T,U,_=smf(f); print(os.path.basename(f),'faces vues',len(T),[(c[0],c[1],hex(c[2]),len(c[3]),len(c[4])) for c in C], V.min(0).round(),V.max(0).round())
