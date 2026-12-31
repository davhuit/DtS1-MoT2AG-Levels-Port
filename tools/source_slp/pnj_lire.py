import struct,sys
from collections import Counter
u=lambda b,p:struct.unpack_from('<I',b,p)[0]
def st(b,p):
    n=struct.unpack_from('<H',b,p)[0]; return (b[p+2:p+1+n].decode('latin1') if n else ''),p+2+n
def props(b,p,ag=True):
    assert b[p:p+4]==b'PTf\0',(hex(p),b[p:p+16]); h=u(b,p+4); n=u(b,p+8); p+=12; R=[]
    for _ in range(n):
        t=u(b,p); g=u(b,p+4); p+=8; fl=0
        if ag: fl=u(b,p); p+=4
        nom,p=st(b,p)
        if t in(1,): v=struct.unpack_from('<f',b,p)[0]; p+=4
        elif t in(0,2,3,8): v=struct.unpack_from('<i',b,p)[0]; p+=4
        elif t in (5,6): v=struct.unpack_from('<3f',b,p); p+=12
        elif t==11: v,p=st(b,p); v=(v,u(b,p)); p+=4
        else: v,p=st(b,p)
        R.append((t,g,fl,nom,v))
    return h,R,p
def ent(b,p):
    d=p; r={'typ':u(b,p),'v':u(b,p+4),'b0':b[p+8]}; p+=9
    r['nom'],p=st(b,p); r['ptr']=u(b,p); p+=4
    if r['v']&0x4000: r['calque'],p=st(b,p)
    r['uid']=u(b,p); p+=4; r['x']=b[p:p+20]; p+=20; r['ppos']=p-d
    r['pos']=struct.unpack_from('<3f',b,p); r['scl']=struct.unpack_from('<3f',b,p+12); r['q']=struct.unpack_from('<4f',b,p+24); p+=40; r['z']=u(b,p); p+=4
    r['tag']=b[p:p+4][::-1]; p+=4; r['mod'],p=st(b,p); r['cls'],p=st(b,p)
    r['pp']=p-d; r['h'],r['props'],p=props(b,p); r['pj']=p-d; r['job']=''; r['jp']=None
    if r['typ']==0: r['raw']=b[d:p]; return r,p
    r['jh']=u(b,p); p+=4; r['job'],p=st(b,p)
    if b[p:p+4]==b'PTf\0': r['jph'],r['jp'],p=props(b,p)
    r['raw']=b[d:p]; return r,p
if __name__=='__main__':
    for f in sys.argv[1:]:
        b=open(f,'rb').read(); n=u(b,0); p=4; R=[]
        try:
            for i in range(n): r,p=ent(b,p); R.append(r)
        except Exception as e: print('ECHEC',i,hex(p),repr(e),R and R[-1]['nom'],b[p:p+100])
        print(f,n,len(R),p,len(b)); print(Counter((r['typ'],hex(r['v']),r['x'].hex(),r['cls']) for r in R)); print(Counter(r['job'] for r in R))
