from c import *
def S(d,p): n=struct.unpack_from('<H',d,p)[0]; return d[p+2:p+1+n] if n else b'',p+2+n
def base(d,p):
    r={}; r['ver'],r['b0']=struct.unpack_from('<IB',d,p); p+=5; r['name'],p=S(d,p); r['ptr'],r['uid']=struct.unpack_from('<II',d,p); p+=8
    f=struct.unpack_from('<32f',d,p); r['pos'],r['scl'],r['q'],r['m'],r['bb']=f[:3],f[3:6],f[6:10],f[10:26],f[26:32]; return r,p+128
def zone(d,p,bsp=None):
    r={'v':u(d,p)}; b,p=base(d,p+4); r.update(b); r['fl']=d[p]; r['path'],p=S(d,p+1)
    r['max'],r['min']=struct.unpack_from('<3f',d,p),struct.unpack_from('<3f',d,p+12); p+=24
    n=u(d,p); p+=4; r['V']=[struct.unpack_from('<3f',d,p+12*i) for i in range(n)]; p+=12*n
    n=u(d,p); p+=4; r['I']=list(struct.unpack_from('<%dH'%n,d,p)); p+=2*n
    n=u(d,p); p+=4; r['P']=[struct.unpack_from('<3f2H',d,p+16*i) for i in range(n)]; p+=16*n
    r['bspat']=p
    return r,p
def bsp(d,p):
    b={'v':u(d,p)}; assert b['v']==0x102,hex(b['v']); p+=4
    n=u(d,p); p+=4; b['V']=[struct.unpack_from('<3f',d,p+12*i) for i in range(n)]; p+=12*n
    n=u(d,p); p+=4; b['PL']=[struct.unpack_from('<4f',d,p+16*i) for i in range(n)]; p+=16*n
    n=u(d,p); p+=4; b['I']=list(struct.unpack_from('<%dH'%n,d,p)); p+=2*n
    n=u(d,p); p+=4; b['P']=[struct.unpack_from('<2H3f',d,p+16*i) for i in range(n)]; p+=16*n
    n=u(d,p); p+=4; b['N']=[struct.unpack_from('<4H6f',d,p+32*i) for i in range(n)]; p+=32*n
    n=u(d,p); p+=4; b['L']=[struct.unpack_from('<2H6f',d,p+28*i) for i in range(n)]; p+=28*n
    return b,p
def ref(d,p):
    a=u(d,p); return ((a,u(d,p+4)),p+8) if a else ((0,0),p+4)
def refs(d,p):
    n=u(d,p); p+=4; R=[]
    for i in range(n): r,p=ref(d,p); R.append(r)
    return R,p
def tail(d,p,fl):
    r={}
    if fl&4: r['bsp'],p=bsp(d,p)
    if fl&8: r['l1'],p=refs(d,p)
    r['c238'],r['x240'],r['x244']=d[p:p+4],d[p+4:p+8],d[p+8:p+12]; p+=12
    if fl&0x80: r['l2'],p=refs(d,p)
    r['f2'],r['x284']=u(d,p),d[p+4:p+8]; p+=8
    if r['f2']&1: r['l3'],p=refs(d,p)
    r['fix']=d[p:p+4+4+1+4+4+1+1+1+4]; p+=24; r['s2'],p=S(d,p)
    n=u(d,p); p+=4; r['prop']=[]
    for i in range(n):
        h=d[p:p+4]; a,b=struct.unpack_from('<2H',d,p+4); p+=8
        if a: v=d[p:p+4]; p+=4
        else: v,p=S(d,p)
        r['prop'].append((h,a,b,v))
    r['end']=d[p:p+1+16+4+4+40+16]; p+=81
    return r,p
def motzones(V):
    p=4; ver=u(V,4); p=8; Z=[]
    for i in range(u(V,0)):
        z={}; z['name'],p=S(V,p); z['h']=V[p:p+4]; p+=4; z['bsp'],p=bsp(V,p); z['bb']=struct.unpack_from('<6f',V,p); p+=24; z['a0']=u(V,p); z['amb']=V[p+4:p+8]; z['c2']=V[p+8:p+12]; p+=12
        n=u(V,p); p+=4; z['vis']=list(struct.unpack_from('<%dI'%n,V,p)); p+=4*n; z['fin']=V[p:p+27]; p+=0; Z.append((z,p))
        # enregistrement suivant : chercher le nom
        k=re.compile(rb'(..)VisArea\d*\0',re.S).search(V,p); p=k.start() if k else len(V)
    return Z
def port(d,p):
    r={'v':u(d,p)}; b,p=base(d,p+4); r.update(b); r['A'],p=ref(d,p); r['B'],p=ref(d,p); r['fl']=d[p]; p+=1
    r['max'],r['min'],r['n']=[struct.unpack_from('<3f',d,p+12*i) for i in range(3)]; p+=36; k=u(d,p); p+=4; r['V']=[struct.unpack_from('<3f',d,p+12*i) for i in range(k)]; p+=12*k
    r['1bc']=u(d,p); p+=4
    if r['fl']&8: r['1dc']=d[p:p+4]; p+=4
    if r['fl']&0x40: r['1e4']=d[p:p+12]; p+=12
    r['1c4']=u(d,p); r['z']=d[p+4:p+12]; p+=12; return r,p
