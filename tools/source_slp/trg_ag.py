"""bloc TRGR d'un .slp d'Alekhine"""
import struct,sys
U=lambda b,p:struct.unpack_from('<I',b,p)[0]
def bloc(f,t=b'TRGR'):
    b=open(f,'rb').read(); p=8
    while p<len(b):
        n=U(b,p+4)
        if b[p:p+4]==t[::-1]: return b[p+8:p+8+n]
        p+=8+n
def st(d,p): k=struct.unpack_from('<H',d,p)[0]; return d[p+2:p+1+k].decode('cp1251'),p+2+k

def es(t): t=t.encode('cp1251')+b'\0'; return struct.pack('<H',len(t))+t
def lire(d):
    n=U(d,0); p=4; L=[]
    for _ in range(n):
        r={'tete':d[p:p+17].hex()}; p+=17
        r['nom'],p=st(d,p); r['id']=d[p:p+8].hex(); p+=8
        f=struct.unpack_from('<32f',d,p); p+=128
        r['pos'],r['ech'],r['quat'],r['mat'],r['mn'],r['mx']=f[:3],f[3:6],f[6:10],f[10:26],f[26:29],f[29:32]
        r['col']=d[p:p+4].hex(); r['taille']=struct.unpack_from('<3f',d,p+4); p+=16
        r['lua'],p=st(d,p); r['cmd'],p=st(d,p); r['uid']=d[p:p+4].hex(); k=d[p+4]; p+=5; r['par']=[]
        for _ in range(k): x,p=st(d,p); r['par'].append(x)
        L.append(r)
    return L,p
def ecrire(L):
    o=struct.pack('<I',len(L))
    for r in L:
        o+=bytes.fromhex(r['tete'])+es(r['nom'])+bytes.fromhex(r['id'])+struct.pack('<32f',*r['pos'],*r['ech'],*r['quat'],*r['mat'],*r['mn'],*r['mx'])
        o+=bytes.fromhex(r['col'])+struct.pack('<3f',*r['taille'])+es(r['lua'])+es(r['cmd'])+bytes.fromhex(r['uid'])+bytes([len(r['par'])])+b''.join(map(es,r['par']))
    return o
if __name__=='__main__':
    import collections
    for f in sys.argv[1:]:
        d=bloc(f)
        if not d: print(f,'pas de TRGR'); continue
        try: L,p=lire(d); print(f,len(L),p==len(d),ecrire(L)==d[:p],collections.Counter((r['lua'],len(r['par']),r['tete'][:8]+'/'+r['tete'][16:]) for r in L))
        except Exception as e: print(f,repr(e)); continue
        for r in [x for x in L if 'ActionTrigger' in x['lua']][:6]: print('  ',r['nom'],r['uid'],r['cmd'],r['par'],[round(x,1) for x in r['pos']],[round(x,1) for x in r['taille']],[round(x,1) for x in r['ech']],[round(x,2) for x in r['quat']],r['mn'],r['mx'],r['mat'][8:11])
