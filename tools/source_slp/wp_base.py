import struct,sys,collections,re
def u(b,p): return struct.unpack_from('<I',b,p)[0]
def mot(x):
    n=u(x,0); p=0x41c; R=[]
    for i in range(n):
        r={'pos':struct.unpack_from('<3f',x,p),'min':struct.unpack_from('<3f',x,p+12),'max':struct.unpack_from('<3f',x,p+24)}; p+=36
        r['a']=u(x,p); r['b1']=x[p+4]; r['b2']=x[p+5]; k=u(x,p+6); p+=10
        assert k<40,(i,hex(p),k); r['l']=[u(x,p+4*j) for j in range(k)]; p+=4*k; r['fin']=struct.unpack_from('<4I',x,p); r['fb']=x[p+16:p+24].hex(); R.append(r); r['p']=p; 
        yield r,p
        p=(yield)
def slp(x):
    n=u(x,0); p=4; R=[]
    for i in range(n):
        s=p; assert u(x,p)==0x804,(i,hex(p),x[p-16:p+16].hex()); r={'b':x[p+4]}; p+=5; k=struct.unpack_from('<H',x,p)[0]; r['nom']=x[p+2:p+2+k-1]; p+=2+k
        r['id'],r['n']=struct.unpack_from('<II',x,p); p+=8
        r['f1']=struct.unpack_from('<27f',x,p)[:3]; r['pos']=r['f1']; r['scl']=struct.unpack_from('<3f',x,p+12); r['q']=struct.unpack_from('<4f',x,p+24); r['m']=struct.unpack_from('<16f',x,p+40); p+=104
        r['bb']=struct.unpack_from('<6f',x,p); p+=24; r['col']=x[p:p+4].hex(); p+=4; r['v'],r['w7'],r['z']=struct.unpack_from('<III',x,p); p+=12
        r['c']=x[p]; r['min']=struct.unpack_from('<3f',x,p+1); r['max']=struct.unpack_from('<3f',x,p+13); p+=25
        r['h']=x[p:p+4].hex(); r['fl']=u(x,p+4); r['z2']=x[p+8:p+13].hex() ; r['suite']=x[p:p+40].hex(' ',4); r['s']=s; r['p']=p; R.append(r)
        if i==0: break
    return R
