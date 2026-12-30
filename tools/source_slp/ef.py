import sys; sys.path.insert(0,'/tmp/slp')
from c import *
import collections
def ef(c):
    p=4;R=[]
    for i in range(u(c,0)):
        a=p; r=dict(type=u(c,p),ver=u(c,p+4),b0=c[p+8]); p+=9
        n=struct.unpack_from('<H',c,p)[0]; r['name']=c[p+2:p+1+n]; p+=2+n; r['ptr']=c[p:p+4]; p+=4
        if r['ver']&0x4000: n=struct.unpack_from('<H',c,p)[0]; r['layer']=c[p+2:p+1+n]; p+=2+n
        r['uid']=u(c,p); p+=4
        r['pos']=struct.unpack_from('<3f',c,p); r['scl']=struct.unpack_from('<3f',c,p+12); r['q']=struct.unpack_from('<4f',c,p+24)
        r['raw']=c[p+40:p+170]; r['a']=a; r['p']=p; R.append(r); yield r
        # suite : on cherche le prochain debut
        m=re.compile(rb'[\1-\x0f]\0\0\0..\0\0\0[\2-\x30]\0[A-Za-z][ -~]{2,40}\0',re.S).search(c,p+120)
        if not m: return
        r['fin']=m.start(); p=m.start()
if __name__=='__main__':
    c={t:c for t,_,c in chunks(open('Level02_Mole.slp','rb').read())}[b'TFFE']
    R=list(ef(c)); print(len(R),collections.Counter(r['type'] for r in R))
    for r in R[:4]+R[-2:]:
        x=c[r['p']+40:r.get('fin',len(c))]; print(r['type'],r['name'],r['ptr'].hex(),r['uid'],[round(v,2) for v in r['pos']],[round(v,2) for v in r['scl']]); print('   ',[round(struct.unpack_from('<f',x,i)[0],2) for i in range(0,96,4)],x[96:].hex(),x[96:])
