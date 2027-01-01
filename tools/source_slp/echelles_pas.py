"""Hauteur des 3 echelles ajustee pour que la montee s'arrete mains sur un barreau : (h-18.5)/7.399 doit finir par .23 ou .73 comme les officielles. python3 echelles_pas.py entree.slp sortie.slp"""
import sys,decor as D
from echelle_b import DZ
d=open(sys.argv[1],'rb').read(); n=len(d)
for i,(c,h,l) in enumerate(D.ECH):
    if i==1: c=(c[0],c[1],c[2]+DZ)
    k=(h-18.5)/7.399; f=min((m+x for m in range(6) for x in (.23,.73)),key=lambda v:abs(v-k)); H=round(18.5+7.399*f,2)
    a=D.echelle(i,c,h,l); b=D.echelle(i,c,H,l); assert len(a)==len(b) and d.count(a)==1; d=d.replace(a,b); print('echelle',i+1,h,'->',H,'pas',round(k,2),'->',round((H-18.5)/7.399,2),'haut/bas',round(c[1]+H/2,2),round(c[1]-H/2,2))
assert len(d)==n; open(sys.argv[2],'wb').write(d)
