from salle import *
from y2 import blocs
import collections
def st(b,p): n=struct.unpack_from('<H',b,p)[0]; return b[p+2:p+1+n] if n else b'',p+2+n
def mot(s):
    p=8; R=[]
    for _ in range(u(s,0)):
        r={}; r['nom'],p=st(s,p); r['pos']=struct.unpack_from('<3f',s,p); r['fl']=u(s,p+12); r['f']=struct.unpack_from('<6f',s,p+16); r['pc']=s[p+40]; n=u(s,p+41); p+=45; r['sons']=[]
        for _ in range(n): x,p=st(s,p); r['sons'].append(x)
        r['q1']=struct.unpack_from('<f',s,p)[0]; r['q2']=u(s,p+4); p+=8; R.append(r)
    return R,p,len(s)
def ag(b):
    p=8; R=[]
    n=u(b,0)
    for _ in range(n):
        r={'v':u(b,p),'b0':b[p+4]}; p+=5; r['nom'],p=st(b,p); r['ptr']=u(b,p); p+=4
        if r['v']&0x4000: r['calque'],p=st(b,p)
        r['uid']=u(b,p); p+=4; f=struct.unpack_from('<32f',b,p); r['pos'],r['scl'],r['q'],r['m'],r['bb']=f[:3],f[3:6],f[6:10],f[10:26],f[26:]; p+=128
        r['col']=b[p:p+4]; r['ver']=u(b,p+4); r['fl']=u(b,p+8); r['f']=struct.unpack_from('<6f',b,p+12); r['pc']=b[p+36]; k=u(b,p+37); p+=41; r['sons']=[]
        for _ in range(k): x,p=st(b,p); r['sons'].append(x)
        r['fin']=b[p:p+32]; p+=32; R.append(r)
    return R,p,len(b)
if __name__=='__main__':
    R,p,n=mot(bloc(F,b'SDNS')); print('MoT',len(R),p,n)
    print(collections.Counter(hex(r['fl']) for r in R),collections.Counter((r['q1'],r['q2']) for r in R),collections.Counter(r['pc'] for r in R),collections.Counter(len(r['sons']) for r in R),collections.Counter(r['f'][2:] for r in R))
    for r in R[:3]+R[60:63]+R[-6:]: print(r)
    for f in ('Level02_Mole.slp','Level11_LivingTwice.slp'):
        d=open(f,'rb').read(); b=[d[p+8:p+8+n] for t,p,n in blocs(d) if t==b'SDNS'][0]
        try: R,p,n=ag(b); print(f,len(R),p,n,b[4:8].hex())
        except Exception as e: print(f,'ECHEC',repr(e)); continue
        print(collections.Counter(hex(r['fl']) for r in R),collections.Counter(r['fin'].hex() for r in R).most_common(8),collections.Counter(np.round(r['f'][2:],2).tobytes()==b'' for r in R),{r['col'].hex() for r in R},{r['ver'] for r in R}); print(R[5])
