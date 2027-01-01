"""Le moteur d'AG cherche la reponse a la ligne N dans le N-ieme bloc d'enchainements (FSM / State) : il ne regarde PAS le nom du bloc.
Il faut donc un bloc State par ligne (Node), dans le MEME ORDRE, vide s'il n'y a pas de suite. (Les cibles, elles, sont cherchees par nom.)
A PASSER EN DERNIER, apres repliques_mixtes.py et sons_phrases.py.   python3 aligne_etats.py <ConfLogic>"""
import sys,copy,shv2
C=sys.argv[1]
for n in('py_male_usa','py_male_usa_guards','py_female_usa'):
    r=shv2.lire(C+'/'+n+'.shadvs'); N,S=r['s'][0]['s']; E={x['t']:x for x in S['s']}; assert len(E)==len(S['s'])
    vide=dict(copy.deepcopy(S['s'][0]),s=[],p=[]); assert S['s'][0]['t']=='TALK_WAIT' and not S['s'][0]['s']
    ids=[x['t'] for x in N['s']]; assert set(E)<=set(ids); avant=sum(a!=b for a,b in zip(ids,[x['t'] for x in S['s']]))
    S['s']=[E.get(t) or dict(copy.deepcopy(vide),t=t) for t in ids]
    o=shv2.octets(r); q,_=shv2.bloc(o,8); assert shv2.octets(q)==o; open(C+'/'+n+'.shadvs','wb').write(o); print(n,len(ids),'lignes =',len(S['s']),'blocs ; mal ranges avant :',avant)
