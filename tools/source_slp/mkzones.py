from visa import *
import sys
P=struct.pack
def wbase(r): return P('<IBH',r['ver'],r['b0'],len(r['name'])+1)+r['name']+b'\0'+P('<II',r['ptr'],r['uid'])+P('<32f',*r['pos'],*r['scl'],*r['q'],*r['m'],*r['bb'])
def ws(s): return P('<H',len(s)+1)+s+b'\0'
def wref(r): return P('<II',*r) if r[0] else P('<I',0)
def wrefs(R): return P('<I',len(R))+b''.join(map(wref,R))
def wbsp(b):
    o=P('<II',0x102,len(b['V']))+b''.join(P('<3f',*v) for v in b['V'])+P('<I',len(b['PL']))+b''.join(P('<4f',*v) for v in b['PL'])+P('<I',len(b['I']))+P('<%dH'%len(b['I']),*b['I'])
    o+=P('<I',len(b['P']))+b''.join(P('<2H3f',*v) for v in b['P'])+P('<I',len(b['N']))+b''.join(P('<4H6f',*v) for v in b['N'])+P('<I',len(b['L']))+b''.join(P('<2H6f',*v) for v in b['L']); return o
def wzone(r,t):
    o=P('<I',r['v'])+wbase(r)+bytes([r['fl']])+ws(r['path'])+P('<6f',*r['max'],*r['min'])+P('<I',len(r['V']))+b''.join(P('<3f',*v) for v in r['V'])+P('<I',len(r['I']))+P('<%dH'%len(r['I']),*r['I'])+P('<I',len(r['P']))+b''.join(P('<3f2H',*v) for v in r['P'])
    if r['fl']&4: o+=wbsp(t['bsp'])
    if r['fl']&8: o+=wrefs(t['l1'])
    o+=t['c238']+t['x240']+t['x244']
    if r['fl']&0x80: o+=wrefs(t['l2'])
    o+=P('<I',t['f2'])+t['x284']
    if t['f2']&1: o+=wrefs(t['l3'])
    o+=t['fix']+ws(t['s2'])+P('<I',len(t['prop']))
    for h,a,b,v in t['prop']: o+=h+P('<2H',a,b)+(v if a else ws(v))
    return o+t['end']
def wport(r):
    o=P('<I',r['v'])+wbase(r)+wref(r['A'])+wref(r['B'])+bytes([r['fl']])+P('<9f',*r['max'],*r['min'],*r['n'])+P('<I',len(r['V']))+b''.join(P('<3f',*v) for v in r['V'])+P('<I',r['1bc'])
    return o+P('<I',r['1c4'])+r['z']
def cr(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
sub=lambda a,b:tuple(x-y for x,y in zip(a,b))
dot=lambda a,b:sum(x*y for x,y in zip(a,b))
def winding(V,I,s,n,N): 
    v=[V[I[s+k]] for k in range(n)]; c=(0,0,0)
    for k in range(1,n-1): c=tuple(a+b for a,b in zip(c,cr(sub(v[k],v[0]),sub(v[k+1],v[0]))))
    return dot(c,N)
def motportals(PR):
    q=8; R=[]
    for i in range(u(PR,0)):
        nm,q=S(PR,q); ptr,a,b,fl,k=struct.unpack_from('<5I',PR,q); q+=20; vs=[struct.unpack_from('<3f',PR,q+12*j) for j in range(k)]; q+=12*k; n=struct.unpack_from('<3f',PR,q); q+=12+24+8; pos=struct.unpack_from('<3f',PR,q); q+=12; R.append((nm,a,b,vs,n,pos))
    return R
def mkbase(name,ptr,uid,pos,lo,hi): return dict(ver=0x804,b0=0,name=name,ptr=ptr,uid=uid,pos=pos,scl=(1,1,1),q=(0,0,0,1),m=(1,0,0,0,0,1,0,0,0,0,1,0,*pos,1),bb=(*lo,*hi))
def propre(V,I,polys):
    # L'export recalcule le BSP a partir de la maille : pas de point double ni aligne, sinon 'Not planar polygon' / 'Degenerate face'
    I2=[]; P2=[]; jete=0
    ln=lambda a:dot(a,a)**.5
    for s,n,*N in polys:
        q=[]
        for k in I[s:s+n]:
            if not q or ln(sub(V[k],V[q[-1]]))>.01: q.append(k)
        while len(q)>1 and ln(sub(V[q[0]],V[q[-1]]))<=.01: q.pop()
        ch=True
        while ch and len(q)>2:
            ch=False
            for i in range(len(q)):
                a,b,c=V[q[i-1]],V[q[i]],V[q[(i+1)%len(q)]]; u1,u2=sub(b,a),sub(c,b)
                if ln(cr(u1,u2))<=1e-3*ln(u1)*ln(u2)+1e-9: q.pop(i); ch=True; break
        if len(q)<3: jete+=1; continue
        n2=(0,0,0)
        for k in range(1,len(q)-1): n2=tuple(x+y for x,y in zip(n2,cr(sub(V[q[k]],V[q[0]]),sub(V[q[k+1]],V[q[0]]))))
        l=ln(n2)
        if l<1e-3: jete+=1; continue
        N2=tuple(-x/l for x in n2)   # sens de l'editeur : enroulement oppose a la normale
        assert dot(N2,N)>.99,(N2,N)
        P2.append((*N2,len(q),len(I2))); I2+=q
    return I2,P2,jete
ZP=lambda i:0x22000000+i*0x400
JETE=[]
def build(Z,PR,tpl,uid):
    oz=P('<I',len(Z)); 
    for i,(z,_) in enumerate(Z):
        b=z['bsp']; vs=b['V']; lo=[min(v[k] for v in vs) for k in range(3)]; hi=[max(v[k] for v in vs) for k in range(3)]; c=struct.unpack('<3f',P('<3f',*[(a+q)/2 for a,q in zip(lo,hi)]))
        L=lambda v:sub(v,c); bb=lambda t:(*L(t[:3]),*L(t[3:6]))
        nb=dict(V=[L(v) for v in vs],PL=[(*p[:3],p[3]+dot(p[:3],c)) for p in b['PL']],I=b['I'],P=b['P'],N=[(*n[:4],*bb(n[4:])) for n in b['N']],L=[(*n[:2],*bb(n[2:])) for n in b['L']])
        I3,P3,jt=propre(nb['V'],b['I'],b['P']); JETE.append((z['name'],len(b['P']),len(P3),jt))
        r=dict(v=0x118,fl=0xd6 if z['vis'] else 0x56,path=b'',max=L(hi),min=L(lo),V=nb['V'],I=I3,P=P3,**mkbase(z['name'],ZP(i),uid+i,c,lo,hi))
        fx=bytearray(tpl['fix']); fl=2 if z['fin'][13]==2 else 1; fx[9:13]=P('<I',fl)
        t=dict(bsp=nb,c238=z['amb'],x240=tpl['x240'],x244=tpl['x244'],l2=[(ZP(k),4) for k in z['vis']],f2=tpl['f2'],x284=tpl['x284'],fix=bytes(fx),s2=b'',prop=[],end=tpl['end']); oz+=wzone(r,t)
    op=P('<I',len(PR)); 
    for i,(nm,a,b,vs,n,pos) in enumerate(PR):
        lo=[min(v[k] for v in vs) for k in range(3)]; hi=[max(v[k] for v in vs) for k in range(3)]; lv=[sub(v,pos) for v in vs]; e=[max(abs(v[k]) for v in lv) for k in range(3)]; e=[x if x>1 else 1.0 for x in e]
        rf=lambda k:(ZP(k),4) if k<len(Z) else (0,0)
        op+=wport(dict(v=0x106,A=rf(a),B=rf(b),fl=2,max=e,min=[-x for x in e],n=n,V=lv,**{'1bc':0,'1c4':1,'z':P('<2f',1.0,0.8)},**mkbase(nm,0x23000000+i*0x400,uid+100+i,pos,[p-x for p,x in zip(pos,e)],[p+x for p,x in zip(pos,e)])))
    return oz,op
