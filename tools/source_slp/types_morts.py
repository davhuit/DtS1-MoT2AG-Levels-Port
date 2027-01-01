"""AG range la classe d'acteur Scientist parmi les soldats (Type Soldier) : morts comptes comme soldats, alarme donnee aux scientifiques.
Dans NOTRE copie des scripts : Type Civilian, comme LieutenantFemale.   python3 types_morts.py <Scripts_ProjectY> [ecrire]"""
import sys,shv2
f=sys.argv[1]+'/Templates/Actors.shadvs'; b=open(f,'rb').read(); r=shv2.lire(f)
x=[x for x in r['s'] if x['n']=='Actor' and x['t']=='Scientist']; assert len(x)==1
q=[y for y in x[0]['s'] if y['n']=='Properties'][0]['p']; i=[k for k,_ in q].index('Type'); print(q[i])
assert q[i][1]==[(0,'Soldier')]; assert shv2.octets(r)==b,'relecture differente'
q[i]=('Type',[(0,'Civilian')]); o=shv2.octets(r); print(len(b),len(o),sum(1 for a in(o,) for _ in a) and 'ok')
if len(sys.argv)>2: open(f,'wb').write(o); print('ecrit')
