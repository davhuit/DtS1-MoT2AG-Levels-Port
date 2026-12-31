"""Sons d'ambiance de MoT (bloc SDNS) -> .slp + masques de son des zones. python3 sons.py entree.slp sortie.slp [liste_wav.txt]
Memes drapeaux et memes champs dans les deux jeux ; rayons en unites chez MoT (10 = 1 m), en metres dans le .slp."""
import sys
from sons_lire import *
import visa
P=struct.pack; S=lambda s:P('<H',len(s)+1)+s+b'\0'
def ecrire(i,r):
    x=r['pos']; f=r['f']
    return P('<IIB',0,0x804,0)+S(r['nom'])+P('<II',0x26000000+i*0x300,7700+i)+P('<3f3f4f',*x,1,1,1,0,0,0,1)+P('<16f',1,0,0,0,0,1,0,0,0,0,1,0,*x,1)+P('<6f',*[v-2 for v in x],*[v+2 for v in x])+b'\0\xff\xff\xff'+P('<II',0x108,r['fl'])+P('<6f',f[0]/10,f[1]/10,f[2],*[v/10 for v in f[3:]])+bytes([r['pc']])+P('<I',len(r['sons']))+b''.join(map(S,r['sons']))+P('<IfIfIIf',r['q2'],1,2,1,0xffffffff,0,1)
if __name__=='__main__':
    # controle : relire/reecrire un bloc officiel -> memes longueurs, meme structure
    R,p,n=mot(bloc(F,b'SDNS')); assert p==n
    corps=P('<I',len(R))+b''.join(ecrire(i,r) for i,r in enumerate(R))
    # le lecteur officiel attend u32 nombre + u32 0 puis entrees ... la derniere sans u32 suivant
    Q,p2,n2=ag(corps); assert len(Q)==len(R) and p2-n2==4 and all(a['nom']==b['nom'] and a['sons']==b['sons'] and a['fl']==b['fl'] for a,b in zip(Q,R)),(p2,n2)
    Z=motzones(open('visa.bin','rb').read()); M={z['name']:z['fin'][13] for z,*_ in Z}
    d=open(sys.argv[1],'rb').read(); res=d[:8]
    for t,p,n in blocs(d):
        x=d[p+8:p+8+n]
        if t==b'SDNS': raise SystemExit('deja des sons')
        if t==b'ASIV':
            x=bytearray(x); c_=collections.Counter()
            for nom,m in M.items():
                s=x.find(P('<IBH',0x804,0,len(nom)+1)+nom+b'\0')-4; assert s>=0 and u(x,s)==0x118
                r,q=visa.zone(x,s); assert not r['fl']&8; _,q=visa.bsp(x,q); q+=12
                if r['fl']&0x80: _,q=visa.refs(x,q)
                assert u(x,q)==8,(nom,u(x,q)); q+=8; assert x[q:q+9]==bytes.fromhex('0000803f0100000001'); c_[(u(x,q+9),m)]+=1; struct.pack_into('<I',x,q+9,m)
            x=bytes(x); print('masques (avant, MoT)',dict(c_))
        if t==b'TFFE': res+=b'SDNS'+P('<I',len(corps))+corps
        res+=t+P('<I',len(x))+x
    # lampes de table : abat-jour translucide (copie propre au niveau, nom de meme longueur)
    k=len(re.findall(rb'Misc\\table_lamp02\.smf',res)); res=res.replace(b'Misc\\table_lamp02.smf',b'Misc\\table_lampY2.smf'); print('lampes',k)
    open(sys.argv[2],'wb').write(res); print(len(d),'->',len(res),len(R),'sons')
    W=sorted({s.decode() for r in R for s in r['sons'] if s.lower().endswith((b'.wav',b'.ogg'))}); open('/tmp/wav.txt','w').write('\n'.join(W)); print(len(W),'fichiers',[r['sons'] for r in R if len(r['sons'])>1][0])
