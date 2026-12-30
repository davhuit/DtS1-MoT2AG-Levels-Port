# Construit ProjectY_zones.slp : decor pose par l'editeur + 101 lampes + 48 VisAreas + 62 portails lus dans la carte de Moment of Truth.
# usage : python3 construire_projecty.py <ProjectY.SWD de MoT> <decor.slp (ex. _vieux/ProjectY_0514.slp)> <sortie.slp>
import sys
from mkzones import *
import lits
from halos import *
from portes import poser_portes
def ptr_portails(PR):   # {ptr du portail dans MoT : ptr du portail dans le .slp (mkzones.build)}
    q=8; R={}
    for i in range(u(PR,0)):
        _,q=S(PR,q); p,a,b,fl,k=struct.unpack_from('<5I',PR,q); q+=20+12*k+12+24+8+12; R[p]=0x23000000+i*0x400
    return R
def bloc(f,t):
    q=8
    while f[q:q+4]!=t: q+=8+u(f,q+4)
    return f[q+8:q+8+u(f,q+4)]
def lampes_mot(c):
    N=[m for m in re.finditer(rb'[A-Za-z][ -~]{4,60}\0',c) if struct.unpack_from('<H',c,m.start()-2)[0]==len(m.group())]+[None]; R=[]
    for a,b in zip(N,N[1:]):
        q=a.end(); e=b.start()-6 if b else len(c); v=struct.unpack_from('<15f',c,q+12); fl=u(c,q+8); box=None
        if fl&0x400: box=v[13:15]+struct.unpack_from('<4f',c,q+72); rad,mul=struct.unpack_from('<2f',c,q+88)
        else: rad,mul=v[13],v[14]
        R.append((a.group()[:-1],v[:3],v[3:6],rad,mul,box))
    return R
# Reglage Alekhine : MoT = 2*min(1,I(1-r2)), Alekhine = I(1-r2)^2 + halo des que ca depasse 1 (HDRBrightPass.psh).
# x1.25 / x1.5 essaye le 30/12 : pire (grosse boule blanche). On vise donc ambiance+lampe < seuil du halo : x1.4 / x0.6 (seuil mesure : 245 dans le modele 200*(0.57+L)).
def ecrire_lampes(R,force=0.6,portee=1.4):
    o=P('<I',len(R))
    for i,(n,p,c,rad,mul,box) in enumerate(R):
        p=tuple(round(x,3) for x in p); c=[min(255,round(round(x,3)*255)) for x in c]; rad=(round(rad,3) if box is None else rad)*portee; mul=round(mul,3) if box is None else mul
        # drapeau 0x40 = Brightness2x : trop fort dans Alekhine (pas de plafond dans ses shaders), donc jamais mis
        o+=lits.wr(dict(type=1,ver=4,b0=0,name=n,ptr=0x21000000+i*0x300,uid=5000+i,pos=p,scl=(1,1,1),q=(0,0,0,1),m=(1,0,0,0,0,1,0,0,0,0,1,0,*p,1),bb=(*[x-rad for x in p],*[x+rad for x in p]),col=bytes([c[2],c[1],c[0],255]),v=5,fl=0x1a85|(0x400 if box else 0),a=0,pw=5000.0,i184=5000,spec=(1,1,1,1),f=(0.3,1.0,2.0,0.0009,0.00015,1.0),box=box,sr=0,ai=1.0,link=0,pf=0x40,rad=rad,mul=mul*force,opt=[],bl=(0,0,0,0)))
    return o
MODELE=dict(x240=b'\xff'*4,x244=P('<f',1.0),x284=b'\0'*4,f2=8,fix=bytes.fromhex('0000803f010000000101000000ffffffffff01000000803f'),end=bytes.fromhex('00000000000000000000000000000000000000000000000000000000000000000000000000000000000000803f0000000000000000000000000000000000000000000000000000803f0000803f00000000'))
if __name__=='__main__':
    f=open(sys.argv[1],'rb').read(); b=open(sys.argv[2],'rb').read(); o=b[:8]
    # SANS_RAYON : bit 1 du drapeau = pas de test de rayon ampoule->camera (sinon le modele de l'ampoule cache le halo par moments)
    H=halos_mot(bloc(f,b'RALF'))
    for h in H: h['fl']|=1
    HA=ecrire_halos(H)
    k,p=map(float,sys.argv[4:6]) if len(sys.argv)>5 else (0.6,1.4)  # options : intensite portee (0.6 1.4 avec HDR ; 2.1 1.2 = comme MoT, HDR coupe)
    L=ecrire_lampes(lampes_mot(bloc(f,b'STIL')),k,p); oz,op=build(motzones(bloc(f,b'ASIV')),motportals(bloc(f,b'LTRP')),MODELE,6000)
    for t,_,c in chunks(b):
        if t in(b'STIL',b'ASIV',b'LTRP',b'TFFE'): continue
        if t==b'SSIM': c=P('<I',0x101)+b'\x09\0ProjectY\0'*2
        if t==b'LIFP': o+=b'TFFE'+P('<I',len(HA))+HA+b'STIL'+P('<I',len(L))+L
        if t==b'HSRB': c,FP=poser_portes(c,f,ptr_portails(bloc(f,b'LTRP'))); print('portes',len(FP),'dont metal',sum(x[2] for x in FP))
        o+=t+P('<I',len(c))+c
        if t==b'HSRB': o+=b'ASIV'+P('<I',len(oz))+oz+b'LTRP'+P('<I',len(op))+op
    open(sys.argv[3],'wb').write(o); print('ok',len(o),[t.decode()[::-1] for t,_,_ in chunks(o)])
