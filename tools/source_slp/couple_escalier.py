"""American_Officer01 et Scientist_24 : leur place de MoT est sur le point de passage de l'escalier (WayPoint_1240 -> 812), tout le monde leur rentre dedans.
On les met 2,5 m plus loin, le long du mur, face a face ; et on leur laisse 2,5 m de tolerance (comme ceux de la passerelle) pour qu'un choc ne les renvoie pas a leur place au lieu de parler.
python3 couple_escalier.py ProjectY_serrures1.slp sortie.slp"""
import struct,sys
import pnj,pnj_lire as L
from y2 import blocs
P=struct.pack; Q=.70710678
PLACE={'American_Officer01':((-141.5,-24.27,250.5),(0.,Q,0.,Q)),'Scientist_24':((-151.,-23.98,250.5),(0.,-Q,0.,Q))}
TOL=25.; QUI=('American_Officer01','Scientist_24','AmericanOfficer03')
def main(e,s):
    d=open(e,'rb').read(); res=d[:8]; n1=n2=0
    for t,p,m in blocs(d):
        c=d[p+8:p+8+m]
        if t==b'YTNE':
            n=L.u(c,0); q=4; out=b''
            for _ in range(n):
                r,q=L.ent(c,q); assert pnj.fiche(r)==r['raw']
                if r['nom'] in PLACE: r['pos'],r['q']=PLACE[r['nom']]; n1+=1
                if r['nom'] in QUI: r['jp']=[(a[0],a[1],a[2],a[3],TOL if a[3]=='Spawn place return limit' else a[4]) for a in r['jp']]; n2+=1
                out+=pnj.fiche(r)
            c=P('<I',n)+out+c[q:]
        res+=d[p:p+4]+P('<I',len(c))+c
    assert (n1,n2)==(2,3); open(s,'wb').write(res); print('ok',len(d),len(res))
main(*sys.argv[1:3])
