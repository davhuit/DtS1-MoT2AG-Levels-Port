# Halos (flares) : bloc RALF des .SWD <-> objets de type 2 du bloc TFFE des .slp
from c import *
P=struct.pack
def mat(c,q): # 16 flottants, sans la derniere ligne (position)
    return struct.unpack_from('<12f',c,q)
def halos_mot(c):
    p=4; R=[]
    for i in range(u(c,0)):
        n=struct.unpack_from('<H',c,p+28)[0]; R.append(dict(pos=struct.unpack_from('<3f',c,p+4),col=c[p+20:p+24],taille=struct.unpack_from('<f',c,p+24)[0],tex=c[p+30:p+29+n],fl=u(c,p)&~0x101 if i==0 else u(c,p))); p+=30+n
    assert len(c)-p==4; return R
def ecrire_halo(nom,ptr,uid,h,ver=0x804,layer=None,m=(1,0,0,0,0,1,0,0,0,0,1,0),q=(0,0,0,1),scl=(1,1,1)):
    x,s=h['pos'],h['taille']
    return P('<IIBH',2,ver,0,len(nom)+1)+nom+b'\0'+P('<I',ptr)+(P('<H',len(layer)+1)+layer+b'\0' if layer else b'')+P('<I3f3f4f',uid,*x,*scl,*q)+h['col'][:3]+b'\xff'+P('<I',0)+P('<16f',*m,*x,1)+P('<6f',*[v-s for v in x],*[v+s for v in x])+b'\1'+P('<ffH',h.get('a',h['col'][3]/255),s,len(h['tex'])+1)+h['tex']+b'\0'+P('<I',h['fl'])
def ecrire_halos(H,uid=7000): return P('<I',len(H))+b''.join(ecrire_halo(b'Flare_%03d'%(i+1),0x24000000+i*0x300,uid+i,h) for i,h in enumerate(H))
if __name__=='__main__':   # controle : relire/reecrire les halos officiels a l'identique
    from ef import ef
    for fn in ('Level02_Mole.slp','Level11_LivingTwice.slp'):
        c={t:c for t,_,c in chunks(open(fn,'rb').read())}[b'TFFE']; ok=n=0
        for r in ef(c):
            if r['type']!=2: continue
            q=r['p']+40; e=q+96; ln=struct.unpack_from('<H',c,e+9)[0]; fin=e+11+ln+4
            h=dict(pos=r['pos'],col=c[q:q+4],taille=struct.unpack_from('<f',c,e+5)[0],a=struct.unpack_from('<f',c,e+1)[0],tex=c[e+11:e+10+ln],fl=u(c,e+11+ln))
            w=ecrire_halo(r['name'],u(r['ptr'],0),r['uid'],h,r['ver'],r.get('layer'),mat(c,q+8),r['q'],r['scl']); o=c[r['a']:fin]; n+=1; ok+=len(w)==len(o) and max([abs(i-j) for i,j in zip(struct.unpack('<%df'%6,w[-(ln+15)-24:-(ln+15)]),struct.unpack('<6f',o[-(ln+15)-24:-(ln+15)]))])<.01 and w[:-(ln+15)-24]==o[:-(ln+15)-24] and w[-(ln+15):]==o[-(ln+15):]
        print(fn,'identiques',ok,'/',n)
