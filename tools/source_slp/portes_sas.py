"""Les 4 portes vitrees des sas (1223,1224,1228,1229) redeviennent de vraies portes FERMEES et ouvrables, comme dans MoT ; + apparence (visage) des personnages de MoT.
python3 portes_sas.py entree.slp sortie.slp ProjectY.SWD_de_MoT"""
import sys,struct
from y2 import blocs
import br,portes as Q,pnj_lire as L,pnj_mot
from portes_mot import portes_mot
P=struct.pack; u=Q.u
def sas(h,f):
    R=br.objs(h); O={o['i']:o for o in portes_mot(f)}; c=bytearray(h)
    for i in sorted(Q.OUVERTES,reverse=True):
        o=O[i]; a,n=R[i]; q=a+len(n)+1; x=o['x']; k=x.index(b'ROOD')+8; fl,vit,ang,pp,v=struct.unpack_from('<I2f2I',x,k); assert vit==1 and ang==90 and pp==0,(i,vit,ang,hex(pp)); sec=struct.unpack_from('<I',x,k+20)[0]; print(i,hex(fl),'v',v,'jumelle',hex(sec),[round(t,1) for t in o['pos']],[round(t,2) for t in o['q']],x[k:k+70])
        metal=b'meta' in x; so=(b'metal2_door_open',b'metal2_door_clos') if metal else (b'wood_door_open',b'wood_door_clos')
        z=bytes(c); e=R[i+1][0]; t=z.rfind(bytes.fromhex('0000803f')+b'\0'*9+b'\x20'+b'\0'*8+bytes.fromhex('803f04000000'),q,e); assert t>0,i; fin=t+4; assert u(c,fin)==0 and u(c,fin+8)==0x2000,i
        M=Q.module(fl&0x1fffffff,vit,ang,0,v,*so,0); M=Q.S(b'Door')+b'TSUC'+P('<I',len(M))+M; c[fin:fin+4]=P('<I',1)+M; c[q:q+44]=P('<3f3f4fI',*o['pos'],1,1,1,*o['q'],0x40005)
    return bytes(c)
def visages(y):
    S={r['nom']:struct.unpack_from('<I',bytes.fromhex(r['tete']),12)[0] for r in pnj_mot.mot(open('enty_mot.bin','rb').read())}; c=bytearray(y); p=4; n=0
    for _ in range(u(y,0)):
        d=p; r,p=L.ent(y,p); s=S.get(r['nom'],0); assert r['z']==0
        if s: struct.pack_into('<I',c,d+r['ppos']+40,s); n+=1; print('visage',s,r['nom'],[round(v) for v in r['pos']])
    print(n,'personnages avec une autre apparence'); return bytes(c)
if __name__=='__main__':
    d=open(sys.argv[1],'rb').read(); f=open(sys.argv[3],'rb').read(); res=d[:8]
    for t,p,n in blocs(d):
        x=d[p+8:p+8+n]
        if t==b'HSRB': x=sas(x,f)
        if t==b'YTNE': x=visages(x)
        res+=t+P('<I',len(x))+x
    res+=d[p+8+n:]; open(sys.argv[2],'wb').write(res); print(len(d),'->',len(res))
