"""Scientist_23 (va-et-vient entre la passerelle AN31 et le panneau electrique AN30) : il passait a 90 cm de l'officier du couple et reglait des boutons dans le vide, a 2 m du panneau.
- AN30 et sa place de depart : devant le boitier de droite, meme distance et meme angle que Scientist_25 devant celui de gauche ; geste Custom_AdjustDevice (le meme), 12 s au lieu de 3.
- Chemins : les passants longent le mur du panneau au lieu de froler le couple.
python3 panneau.py ProjectY_mission9.slp ProjectY_mission10.slp"""
import struct,sys
import detour_escalier as D,pnj,pnj_lire as L,verif_tagp
from y2 import blocs
P=struct.pack; S=pnj.S
PLACE=(-170.6,245.1); D.DEPLACE={'WayPoint_1771':(-157.,246.5),'WayPoint_1772':(-143.,244.),'WayPoint_1770':(-168.5,243.5)}
D.COUPE=[(1209,1804),(1209,1274),(1292,1772)]; D.AJOUTE=[(1210,1772)]
def ancre(c,qs):
    T,_=verif_tagp.lire(c); r,=[r for r in T if r['typ']==1 and r['nom']=='AIAnchor_30']; p=r['pos']; b=P('<3f',*p); i=c.index(b); j=c.index(b,i+12); assert c.count(b)==2 and j-i==88,(c.count(b),j-i)
    q=(0.,-qs[3],0.,qs[1]); q=q if q[3]>0 else tuple(-v for v in q); import routines; assert max(abs(abs(a)-abs(b)) for a,b in zip(routines.demi(q),qs))<1e-5
    n=(PLACE[0],p[1],PLACE[1]); B=struct.unpack_from('<6f',c,j+16); d=[a-e for a,e in zip(n,p)]; o=bytearray(c)
    assert all(abs(a-e)<1e-4 for a,e in zip(routines.rot(r['q']),struct.unpack_from('<12f',c,i+40)))
    o[i:i+12]=P('<3f',*n); o[i+24:i+40]=P('<4f',*q); o[i+40:i+88]=P('<12f',*routines.rot(q)); o[j:j+12]=P('<3f',*n); o[j+16:j+40]=P('<6f',*[v+d[k%3] for k,v in enumerate(B)])
    print('AN30',[round(v,1) for v in p],'->',n,'angle',[round(v,2) for v in r['q']],'->',[round(v,2) for v in q]); o=bytes(o)
    a=S('Custom_AdjustCtron'); k=o.index(a,j); assert k-j<250,k-j; z=S('Use time'); m=o.index(z,k); assert m-k<80 and struct.unpack_from('<f',o,m+len(z))[0]==3.
    return o[:k]+S('Custom_AdjustDevice')+o[k+len(a):m+len(z)]+P('<f',12.)+o[m+len(z)+4:]
def main(e,s):
    d=open(e,'rb').read(); res=d[:8]; f=8; y=[d[p+8:p+8+m] for t,p,m in blocs(d) if t==b'YTNE'][0]; n=L.u(y,0); q=4; qs=None
    for _ in range(n):
        r,q=L.ent(y,q)
        if r['nom']=='Scientist_25': qs=r['q']
    for t,p,m in blocs(d):
        c=d[p+8:p+8+m]
        if t==b'PYAW': c,_=D.wayp(c)
        if t==b'PGAT': c=ancre(c,qs); verif_tagp.lire(c)
        if t==b'YTNE':
            q=4; o=b''; k=0
            for _ in range(n):
                r,q2=L.ent(c,q); x=c[q:q2]
                if r['nom']=='Scientist_23': r['pos']=(PLACE[0],r['pos'][1],PLACE[1]); r['q']=qs; x=pnj.fiche(r); k+=1
                o+=x; q=q2
            assert k==1; c=c[:4]+o+c[q:]
        res+=d[p:p+4]+P('<I',len(c))+c; f=p+8+m
    res+=d[f:]; open(s,'wb').write(res); print(len(d),'->',len(res))
if __name__=='__main__': main(*sys.argv[1:3])
