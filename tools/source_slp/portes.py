# 34 vraies portes : BRSH de MoT (module ROOD) -> module Door/TSUC des objets du .slp
# Drapeaux Door : 1 RightHand, 2 SeeThrough, 4 CloseByTime, 0x10 OnUserOpen, 0x20 NoCollision, 0x40 NotifyScript, 0x80 LayCanOpen, 0x20000000 serrure (+1 flottant)
from br import objs
from portes_mot import portes_mot
from c import *
P=struct.pack
S=lambda s:P('<H',len(s)+1)+s+b'\0'
def module(fl,vit,ang,portail,v,o,cl): return b'\x12'+P('<I2f',fl,vit,ang)+P('<II',portail,5)+P('<I',v)+S(o)+S(cl)+P('<If',0,1.0)
def poser_portes(hsrb,f,portails):   # portails : {ptr MoT : ptr .slp}
    R=objs(hsrb); O=[o for o in portes_mot(f) if b'ROOD' in o['x']]; c=bytearray(hsrb); fait=[]
    for o in sorted(O,key=lambda o:-o['i']):
        a,n=R[o['i']]; assert n.lower()==o['nom'].lower(),(n,o['nom']); e=R[o['i']+1][0] if o['i']+1<len(R) else None
        q=a+len(n)+1; x=o['x']; k=x.index(b'ROOD')+8; fl,vit,ang,pp,v=struct.unpack_from('<I2f2I',x,k); assert vit==1 and ang==90 and pp in portails
        # fin de l'objet : matrice..., nombre de modules (0), 16 octets de queue
        if e: 
            m=re.compile(rb'\0\0\x80\x3f\0{9}.\0{8}\x80\x3f$',re.S).search(bytes(c[q+44:c.rfind(b'\0\0\x80\x3f\x04\0\0\0',0,e)+4])); fin=q+44+m.start()+4
        else: raise Exception('derniere')
        assert u(c,fin)==0
        assert u(c,q+40)&0xfffffff==0x40005,hex(u(c,q+40))
        metal=b'meta' in x; so=(b'metal2_door_open',b'metal2_door_clos') if metal else (b'wood_door_open',b'wood_door_clos')
        M=module(fl&0x1fffffff,vit,ang,portails[pp],v,*so); M=S(b'Door')+b'TSUC'+P('<I',len(M))+M
        c[fin:fin+4]=P('<I',1)+M
        c[q:q+44]=P('<3f3f4fI',*o['pos'],1,1,1,*o['q'],0x4440005); fait.append((o['i'],n,metal,hex(fl)))
    return bytes(c),fait
