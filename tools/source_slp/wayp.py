"""Points de passage de l'IA : les 1808 points et 7170 liens de MoT -> bloc PYAW (WAYP) de l'editeur d'Alekhine. python3 wayp.py entree.slp sortie.slp [wayp_mot.bin]
wayp_mot.bin = bloc PYAW extrait de Levels\\ProjectY\\ProjectY.SWD de MoT. Pas encore repris : la direction de tir des 164 points de tir (drapeau 0x20 de MoT)."""
import sys,struct,colorsys,collections
from y2 import blocs
import wp_mot,wp_ag
P=struct.pack
def bloc(R):
    ids={r['soi']:0x5B100100+i*0x228 for i,r in enumerate(R)}; Z=sorted({r['soi']>>24 for r in R}-{255}); fin={z:i for i,z in enumerate(Z)}; fin[255]=0xffffffff; b=P('<I',len(R))
    for i,r in enumerate(R):
        z=r['soi']>>24; x,y,w=r['pos']; nom=b'WayPoint_%d\0'%(i+1)
        c=(255,0,0) if z==255 else tuple(int(255*v) for v in colorsys.hsv_to_rgb((fin[z]*.381966)%1,.8,.95))
        b+=P('<IBH',0x804,0,len(nom))+nom+P('<II',ids[r['soi']],20001+i)+P('<3f3f4f',x,y,w,1,1,1,0,0,0,1)+P('<16f',1,0,0,0,0,1,0,0,0,0,1,0,x,y,w,1)+P('<6f',x-1.909,y-2.009,w-1.958,x+1.909,y+2.009,w+1.958)+bytes(c)+b'\xff'
        b+=P('<II',262,7)+b'\0'+P('<I',r['z'])+P('<3f3f',*r['min'],*r['max'])+bytes.fromhex('ed8cc273')+P('<II',0x20|(0x10 if r['fl']&8 else 0),0)+b'\0'+P('<3f',1,1.3,1)
        b+=P('<I',len(r['l']))+b''.join(P('<II',ids[l],9) for l in r['l'])+P('<I',fin[z])
    return b
def main(e,s,w='wayp_mot.bin'):
    R,_=wp_mot.lit(open(w,'rb').read()); b=bloc(R); O,p=wp_ag.lit(b); assert p==len(b) and len(O)==len(R)
    for o,r in zip(O,R): assert o['pos']==r['pos'] and o['min']==r['min'] and o['max']==r['max'] and len(o['l'])==len(r['l'])
    d=open(e,'rb').read(); res=d[:8]; f=8
    for t,p,n in blocs(d):
        assert t!=b'PYAW','deja present'
        if t==b'SDNS': res+=b'PYAW'+P('<I',len(b))+b
        res+=d[p:p+8+n]; f=p+8+n
    res+=d[f:]; assert len(res)==len(d)+8+len(b); open(s,'wb').write(res); print(s,len(O),'points',sum(len(o['l']) for o in O),'liens, reseaux',len({o['fin'] for o in O}),'numeros de porte',sum(1 for r in R if r['z'] and r['z']&0xffff!=0x5741),[t.decode() for t,_,_ in blocs(res)])
if __name__=='__main__': main(*sys.argv[1:])
