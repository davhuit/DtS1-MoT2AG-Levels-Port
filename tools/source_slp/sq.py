import json,struct,numpy as np,re
D='/mnt/user-data/uploads/AG_Tools/MoT_vers_AG/_vieux/os_%s.json'
u=lambda b,p:struct.unpack_from('<I',b,p)[0]
def R(q):
    x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def squel(n,conj=False):
    J=json.load(open(D%n)); W=[]
    for nom,v,w,_ in J:
        q=v[3:]; r=R([-q[0],-q[1],-q[2],q[3]] if conj else q); t=np.array(v[:3])
        if w[0]>=0: P=W[w[0]]; r,t=P[0]@r,P[0]@t+P[1]
        W.append((r,t))
    return [j[0] for j in J],W,[j[2][0] for j in J]
def corps(f):
    d=open(f,'rb').read(); a=[m.start() for m in re.finditer(b'NODE',d) if d[m.start()+8:m.start()+12]==b'MESH' and b'VSKN' in d[m.start():m.start()+8+u(d,m.start()+4)]][0]
    e=a+8+u(d,a+4); c={}; p=d.index(b'FACE',a)
    while p<e: t=d[p:p+4]; n=u(d,p+4); c.setdefault(t,[]).append((p,d[p+8:p+8+n])); p+=8+n
    assert p==e; return d,a,e,c
def skin(b):
    k=b.index(b'\0')+1; n=u(b,k); k+=4; m=(len(b)-k)//(6*n); A=np.frombuffer(b[k:],dtype=[('b','<u2'),('w','<f4')]).reshape(m,n); return b[:k-5],A['b'],A['w']
if __name__=='__main__':
    for f,s in (('persos/mot/AmericanSoldier.SMF','mot'),('persos/mot/madam.SMF','motf'),('persos/ag/hgRangerUS.SMF','ag')):
        d,a,e,c=corps(f); v=c[b'VRTS'][0][1]; B=skin(c[b'VSKN'][0][1])
        if s=='ag': print(v[:7].hex()); v=v[7:]
        V=np.frombuffer(v,'<f4').reshape(-1,3); print(f,V.shape,B[1].shape,V.min(0),V.max(0),[k.decode() for k in c])
        for cj in (False,True):
            N,W,P=squel(s,cj); er=[]
            for i,n in enumerate(N):
                k=(B[1]==i)&(B[2]>.6)
                if k.any(): er.append((n,np.linalg.norm(V[k.any(1)].mean(0)-W[i][1])))
            print(' conj',cj,'ecart moyen',np.mean([x for _,x in er]).round(2),'max',max(er,key=lambda x:x[1]))
        N,W,P=squel(s); 
        for n,w in list(zip(N,W))[:28]: print('   ',n,w[1].round(2),end=';')
        print()
