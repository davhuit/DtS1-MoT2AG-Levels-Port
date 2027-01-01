"""Largeur du joueur : Alekhine 5.5 (debout et accroupi), MoT 5.0, gardes 4.5 -> il accroche dans les portes. python3 gabarit_joueur.py Scripts_ProjectY/Templates/Actors.shadvs [rayon=5.0]"""
import sys,shv2
f=sys.argv[1]; g=float(sys.argv[2]) if len(sys.argv)>2 else 5.0; r=shv2.lire(f); assert shv2.octets(r)==open(f,'rb').read(); n=0
def c(x,ch):
    global n
    for y in x['s']:
        h=ch+'/'+str(y['t'] or y['n'])
        if h.endswith('/Player/Physics/Collision/default') or h.endswith('/Player/Physics/Collision/crouched'):
            for i,(k,V) in enumerate(y['p']):
                if k=='radius': y['p'][i]=(k,[(V[0][0],g),V[1],(V[2][0],g)]); n+=1; print(h,[v[1] for v in V],'->',[v[1] for v in y['p'][i][1]])
        c(y,h)
c(r,''); assert n==2; open(f,'wb').write(shv2.octets(r))
