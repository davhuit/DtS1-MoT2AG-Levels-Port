from simu import *
import collections
# --- creation de la reserve : cherche create_mspace_with_base
def essai_memoire(corr,graine):
    rng=random.Random(graine); m=M(corr,rng); ms=creer(m); faits=[set(),set()]; vus={}
    def prog(t):
        miens=[]
        for _ in range(30):
            if miens and rng.random()<.5: p,n=miens.pop(rng.randrange(len(miens))); verif(p,n,t); vus.pop(p); yield (0x87fb00,ms,[p])
            else:
                n=rng.choice([0x78,0x80,24,40,0x100,0x14c]); p=yield (0x87f960,ms,[n])
                if not p: raise Mort('reserve vide')
                for q,(k,_) in vus.items():
                    if p<q+k and q<p+n: raise Mort('meme bloc donne deux fois')
                vus[p]=(n,t); m.u.mem_write(p,bytes([0x10+t])*n); miens.append((p,n))
    def verif(p,n,t):
        if bytes(m.u.mem_read(p,n))!=bytes([0x10+t])*n: raise Mort('contenu ecrase')
    m.deux(prog(0),prog(1))
def creer(m):
    m.u.mem_write(0xbcec60,struct.pack('<6I',0,0x1000,0x10000,0xffffffff,0x7fffffff,0))  # mparams
    m.u.reg_write(UC_X86_REG_EAX,0); m.prepare(0,0x8741e0,0,[0x200000]); m.u.reg_write(UC_X86_REG_EAX,HEAP)
    while True:
        ms=m.pas(0)
        if ms is not None: break
    o=OBJ+0x100; m.u.mem_write(o,struct.pack('<12I',ms,HEAP,0x200000,0,0,0,0,0,0,0,0,0)); return o
def essai_compteur(corr,graine):
    """objet : 1 reference au demandeur + 1 a la file ; le fil principal relache pendant que le fil d'IA prend puis relache"""
    rng=random.Random(graine); m=M(corr,rng); o=OBJ; vt=OBJ+0x80; dele=FIN+0x200
    m.u.mem_write(vt,struct.pack('<3I',0x406060,0,dele)); m.u.mem_write(o,struct.pack('<II',vt,1))
    m.u.mem_write(dele,b'\xff\x05'+struct.pack('<I',OBJ+0x200)+b'\xc3')
    # AddRef : les vrais octets de 0x576ed7 (add/lock inc [eax+4]) + ret
    m.u.mem_write(FIN+0x300,bytes([0x89,0xc8])+bytes(m.u.mem_read(0x576ed7,4))+b'\xc3')
    def p0(): yield (0x406060,o,[])
    def p1(): yield (FIN+0x300,o,[]); yield (0x406060,o,[])
    m.deux(p0(),p1()); eff=m.rd(OBJ+0x200); n=m.rd(o+4)
    if eff: raise Mort('objet efface alors que la file s\'en sert encore')
    if n!=0: raise Mort('compteur faux (%d)'%n)
    m.seul(0x406060,o,[])
    if m.rd(OBJ+0x200)!=1: raise Mort('jamais efface')

if __name__=='__main__':
    import os,time
    from multiprocessing import Pool
    def un(a):
        f,c,g=a
        try: (essai_memoire if f=='memoire' else essai_compteur)(c,g); return 'ok'
        except Mort as e: return str(e).split(' en ')[0]
    N=200
    with Pool(os.cpu_count()) as p:
        for f in('compteur','memoire'):
            for c in(0,1):
                print(f,'CORRIGE' if c else 'ORIGINE',dict(collections.Counter(p.map(un,[(f,c,g) for g in range(N*(10 if f=='compteur' else 1))],chunksize=5))),flush=True)
