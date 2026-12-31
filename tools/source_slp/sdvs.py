import struct
def lire(b): # b : apres SDVS+taille(+pad) ; version 0x101
    P=[16 if b[0]==1 else 4]; u=lambda: (struct.unpack_from('<I',b,P[0])[0],P.__setitem__(0,P[0]+4))[0]
    def s(): n=u(); r=b[P[0]:P[0]+n]; P[0]+=n; return r
    def nd():
        n=s(); v=s(); nc=u(); na=u(); A=[]
        for _ in range(na):
            an=s(); k=u(); vs=[]
            for _ in range(k):
                t=u()
                if t==0: vs.append((0,s()))
                else: vs.append((t,b[P[0]:P[0]+4])); P[0]+=4
            A.append((an,vs))
        return [n,v,A,[nd() for _ in range(nc)]]
    h=struct.unpack_from('<I',b,0); return h,nd(),P[0]
def ecrire(ver,r):
    c=[0,0,0]; I=lambda x:struct.pack('<I',x); S=lambda x:I(len(x))+x
    def e(n):
        c[0]+=1; o=S(n[0])+S(n[1])+I(len(n[3]))+I(len(n[2]))
        for an,vs in n[2]: c[1]+=1; c[2]+=len(vs); o+=S(an)+I(len(vs))+b''.join(I(t)+(S(v) if t==0 else v) for t,v in vs)
        return o+b''.join(map(e,n[3]))
    o=e(r)
    if ver==0x100: return struct.pack('<I',ver)+o
    return struct.pack('<4I',ver,c[0]-1,c[1],c[2])+o
def smf(d):
    e=struct.unpack_from('<I',d,4)[0]+8; assert d[e:e+4]==b'SDVS'; t=d[e+8:]
    if struct.unpack_from('<I',d,8)[0]==203: t=t[4+struct.unpack_from('<I',t,0)[0]:]
    return e,t
def remettre(d,t):
    e,_=smf(d); pad=(-(e+12))&3; return d[:e]+b'SDVS'+struct.pack('<II',4+pad+len(t),pad)+b'\0'*pad+t
