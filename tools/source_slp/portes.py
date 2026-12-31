# 34 vraies portes : BRSH de MoT (module ROOD) -> module Door/TSUC des objets du .slp
# Drapeaux Door : 1 RightHand, 2 SeeThrough, 4 CloseByTime, 0x10 OnUserOpen, 0x20 NoCollision, 0x40 NotifyScript, 0x80 LayCanOpen, 0x20000000 serrure (+1 flottant)
from br import objs
from portes_mot import portes_mot
from c import *
P=struct.pack
S=lambda s:P('<H',len(s)+1)+s+b'\0'
def module(fl,vit,ang,portail,v,o,cl,second=0): # sans portail : un seul u32 0 ; octet 0x13 = porte jumelle (ptr, classe 1)
    return (b'\x13' if second else b'\x12')+P('<I2f',fl,vit,ang)+(P('<II',portail,5) if portail else P('<I',0))+P('<I',v)+(P('<II',second,1) if second else b'')+S(o)+S(cl)+P('<If',0,1.0)
OUVERTES={1223:(1,0),1224:(-1,0),1228:(0,1),1229:(0,-1)}   # portes vitrees des sas : restent ouvertes dans MoT (un PNJ y passe) ; valeur = direction (x,z) de l'interieur du sas
def ouverte(o):   # gonds = bord +x local (demi-largeur 6) ; battant rabattu de 90 degres vers l'interieur
    import math
    x,y,z=o['pos']; _,qy,_,qw=o['q']; ix,iz=OUVERTES[o['i']]; hx,hz=x+6*(1-2*qy*qy),z-6*2*qy*qw; t=math.atan2(iz,-ix)
    return (hx+6*ix,y,hz+6*iz),(0,math.sin(t/2),0,math.cos(t/2))
def poser_portes(hsrb,f,portails):   # portails : {ptr MoT : ptr .slp}
    R=objs(hsrb); O=[o for o in portes_mot(f) if b'ROOD' in o['x']]; c=bytearray(hsrb); fait=[]
    for o in sorted(O,key=lambda o:-o['i']):
        a,n=R[o['i']]; assert n.lower()==o['nom'].lower(),(n,o['nom']); e=R[o['i']+1][0] if o['i']+1<len(R) else len(c)
        q=a+len(n)+1; x=o['x']; k=x.index(b'ROOD')+8; fl,vit,ang,pp,v=struct.unpack_from('<I2f2I',x,k); sec=struct.unpack_from('<I',x,k+20)[0]; assert vit==1 and ang==90 and (pp==0 or pp in portails)
        # fin de l'objet : matrice..., nombre de modules (0), 16 octets de queue
        if 1:
            z=bytes(c); f1=z.rfind(b'\0\0\x80\x3f\x04\0\0\0',0,e) if o['i']+1<len(R) else len(z)-4
            m=re.compile(rb'\0\0\x80\x3f\0{9}.\0{8}\x80\x3f$',re.S).search(z[q+44:f1+4]); fin=q+44+m.start()+4
        assert u(c,fin)==0
        assert u(c,q+40)&0xfffffff==0x40005,hex(u(c,q+40))
        metal=b'meta' in x; so=(b'safe_door_open',b'safe_door_clos') if b'seif' in n.lower() else (b'metal2_door_open',b'metal2_door_clos') if metal else (b'wood_door_open',b'wood_door_clos')
        if o['i'] in OUVERTES:   # simple decor ouvert tant qu'il n'y a pas de PNJ
            po,qo=ouverte(o); c[q:q+44]=P('<3f3f4fI',*po,1,1,1,*qo,0x40005); print('ouverte',o['i'],[round(v,1) for v in o['pos']],'->',[round(v,1) for v in po],[round(v,2) for v in qo]); continue
        jum=u(c,R[o['i']+1][0]-10) if sec else 0   # jumelle = objet suivant (1225 -> 1226)
        M=module(fl&0x1fffffff,vit,ang,portails.get(pp,0),v,*so,jum); M=S(b'Door')+b'TSUC'+P('<I',len(M))+M
        c[fin:fin+4]=P('<I',1)+M
        c[q:q+44]=P('<3f3f4fI',*o['pos'],1,1,1,*o['q'],0x4440005 if pp else 0x40005); fait.append((o['i'],n,metal,hex(fl)))
    return bytes(c),fait
