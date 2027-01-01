"""Autorise soldats/officiers et civils (scientifiques, femmes) a discuter ensemble, comme dans MoT.
AG : ConferenceMask du Soldier = MASK_SOLDIER seul, Civilian = rien. MoT : soldats ET civils ennemis, dans les deux sens.
python3 masque_discussion.py Scripts_ProjectY/AI.shadvs"""
import sys,shv2
f=sys.argv[1]; r=shv2.lire(f); assert shv2.octets(r)==open(f,'rb').read(); n=0
def c(x):
    global n
    for y in x['s']:
        if y['n']=='Logic' and y['t'] in('Soldier','Civilian'):
            y['p']=[(k,V) for k,V in y['p'] if k!='ConferenceMask']+[('ConferenceMask',[(0,'MASK_SOLDIER'),(0,'MASK_CIVILIAN')])]; n+=1
        c(y)
c(r); assert n==2; b=shv2.octets(r); open(f,'wb').write(b)
def d(x):
    for y in x['s']:
        if y['n']=='Logic': print(y['t'],[(k,V) for k,V in y['p'] if 'Mask' in k])
        d(y)
d(shv2.lire(f))
