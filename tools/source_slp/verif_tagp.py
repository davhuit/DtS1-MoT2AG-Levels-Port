"""relit TOUT le bloc TAGP (notre niveau et les officiels) : chaque fiche doit finir pile ou commence la suivante"""
import sys; sys.path.insert(0,'/tmp/slp')
from pnj_lire import *; from ancre_ag import tete
def lire(b):
    n=u(b,0); p=4; R=[]
    for i in range(n):
        d=p; t=u(b,p); p+=4
        if t in(1,2): p+=4          # masque
        r,p=tete(b,p-4) # tete() attend typ,v : on lui laisse relire 4 octets
        r['typ']=t; c=p; p+=4
        if t==1:
            r['tag'],r['type']=b[p:p+4][::-1],b[p+4:p+8][::-1]; _,r['pr'],p=props(b,p+8); k=u(b,p); r['w']=b[p+4:p+3+k].decode('latin1'); p+=4+k
        elif t==3: p+=32
        elif t==2: raise StopIteration((i,n))
        R.append(r)
    return R,p
if __name__=='__main__':
    from y2 import blocs
    for f in sys.argv[1:]:
        d=open(f,'rb').read(); b=[d[p+8:p+8+m] for t,p,m in blocs(d) if t==b'PGAT'][0]
        try: R,p=lire(b); print(f,len(R),'fiches, fin',p==len(b),Counter(r['typ'] for r in R),'secours',[(r['nom'],r['w']) for r in R if r.get('w')][:6],len({r['uid'] for r in R}))
        except StopIteration as e: print(f,'arret sur type 2',e)
        except Exception as e: print(f,'ECHEC',repr(e)[:200])
