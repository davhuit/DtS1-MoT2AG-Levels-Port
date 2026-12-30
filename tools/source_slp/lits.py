from c import *
def rd(L,p):
    s=p; typ=u(L,p); p+=4; r={'type':typ}
    r['ver'],r['b0']=struct.unpack_from('<IB',L,p); p+=5
    n=struct.unpack_from('<H',L,p)[0]; r['name']=L[p+2:p+1+n]; p+=2+n
    if r['b0']: raise Exception('b0 %d'%r['b0'])
    r['ptr'],r['uid']=struct.unpack_from('<II',L,p); p+=8
    r['pos']=struct.unpack_from('<3f',L,p); r['scl']=struct.unpack_from('<3f',L,p+12); r['q']=struct.unpack_from('<4f',L,p+24); r['m']=struct.unpack_from('<16f',L,p+40); r['bb']=struct.unpack_from('<6f',L,p+104); r['col']=L[p+128:p+132]; p+=132
    r['v'],r['fl'],r['a']=struct.unpack_from('<3I',L,p); r['pw'],r['i184']=struct.unpack_from('<fI',L,p+12); r['spec']=struct.unpack_from('<4f',L,p+20); r['f']=struct.unpack_from('<6f',L,p+36); p+=60
    if r['fl']&0x400: r['box']=struct.unpack_from('<6f',L,p); p+=24
    r['sr']=L[p]; r['ai'],=struct.unpack_from('<f',L,p+1); p+=5
    r['link']=u(L,p); p+=4
    if typ==1:
        r['pf']=k=u(L,p); r['rad'],r['mul']=struct.unpack_from('<2f',L,p+4); p+=12; r['opt']=[]
        for b in (1,2,4,8,16,32):
            if k&b: r['opt'].append(u(L,p)); p+=4
        if k&0x40: r['bl']=struct.unpack_from('<4f',L,p); p+=16
    return r,p
def wr(r):
    P=struct.pack; o=P('<IIBH',r['type'],r['ver'],r['b0'],len(r['name'])+1)+r['name']+b'\0'+P('<II',r['ptr'],r['uid'])+P('<3f3f4f16f6f',*r['pos'],*r['scl'],*r['q'],*r['m'],*r['bb'])+r['col']
    o+=P('<3IfI4f6f',r['v'],r['fl'],r['a'],r['pw'],r['i184'],*r['spec'],*r['f'])
    if r['fl']&0x400: o+=P('<6f',*r['box'])
    o+=P('<BfI',r['sr'],r['ai'],r['link'])+P('<I2f',r['pf'],r['rad'],r['mul'])+b''.join(P('<I',x) for x in r['opt'])
    if r['pf']&0x40: o+=P('<4f',*r['bl'])
    return o
