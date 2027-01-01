"""Ancres (NAIA) et chemins (HTAP) de la carte MoT."""
import struct,collections
from pnj_lire import st,u
def ancres(b):
    n=u(b,0); p=8; R=[]
    for _ in range(n):
        d=p; r={}; r['nom'],p=st(b,p); r['pos']=struct.unpack_from('<3f',b,p); r['q']=struct.unpack_from('<4f',b,p+12); p+=28
        r['tag']=b[p:p+4][::-1]; r['type']=b[p+4:p+8][::-1].decode(); p+=8; assert b[p]==1; r['usage']=u(b,p+1); g=u(b,p+5); p+=9; r['groupes']=[u(b,p+4*z) for z in range(g)]; p+=4*g; r['fl']=u(b,p); r['duree']=struct.unpack_from('<f',b,p+4)[0]; p+=8
        for saut in (0,4,8,12,16):   # selon le type : durees et fonctions en plus
            k=u(b,p+saut); q=p+saut+4; L=[]
            if not 0<k<12: continue
            try:
                for _ in range(k):
                    m=struct.unpack_from('<H',b,q)[0]; t,q=st(b,q); assert 0<m<200 and b[q-1]==0 and all(31<ord(c)<127 for c in t); L.append(t)
            except Exception: continue
            if b[q+2:q+10]==b'AIAnchor' or len(R)==n-1: break
        else: raise SystemExit(('perdu',r,b[p:p+200]))
        r['saut']=[struct.unpack_from('<f',b,p+z)[0] for z in range(0,saut,4)]; r['par']=L; p=q
        R.append(r)
        if b[p+2:p+10]!=b'AIAnchor' and len(R)<n: print('??',r,b[p:p+200]); break
    return R,p
if __name__=='__main__':
    b=open('ancres_mot.bin','rb').read(); 
    try: R,p=ancres(b); print(len(R),hex(p),hex(len(b)))
    except Exception as e:
        import traceback; traceback.print_exc()
    for r in R: print(r['nom'],r['tag'],r['type'],[round(x,1) for x in r['pos']],r['usage'],r['groupes'],r['fl'],r['duree'],r['saut'],r['par'])
    print(collections.Counter(r['type'] for r in R))
