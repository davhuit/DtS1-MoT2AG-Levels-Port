"""Officier + scientifique, homme + femme : une meme numerotation dans les trois fichiers de repliques.
Le moteur d'AG passe la replique entendue par NUMERO DE LIGNE ; celui qui repond cherche ce numero dans SON fichier.
Donc : memes lignes dans le meme ordre partout. Lignes communes (attente, rires, oui...) + dialogues des hommes (H) + dialogues des femmes (F).
Une ligne de l'autre sexe est une ligne muette (Priority 0, jamais lancee) qui ne sert qu'a savoir quoi repondre.
Va avec la levee de la regle "meme fichier" dans notre copie de l'exe (0x5149e7, Surveiller_AG.ps1).
python3 repliques_mixtes.py <ConfLogic d'avant> <ConfLogic a ecrire>"""
import sys,copy,shv2
E,O=sys.argv[1:3]
def lit(n): r=shv2.lire(E+'/'+n+'.shadvs'); c=r['s'][0]; return r,c['s'][0],c['s'][1]
H,F,G=lit('py_male_usa'),lit('py_female_usa'),lit('py_male_usa_guards')
ids=lambda t:[x['t'] for x in t[1]['s']]
dial=lambda t:t.startswith('TALK_DIALOG') or t=='TALK_DA_LADNO'
com=[t for t in ids(H) if not dial(t)]; assert set(com)=={t for t in ids(F) if not dial(t)}=={t for t in ids(G) if not dial(t)}
com.sort(key=lambda t:t!='TALK_WAIT'); dh=[t for t in ids(H) if dial(t)]; df=[t for t in ids(F) if dial(t)]
ordre=[('C',t) for t in com]+[('H',t) for t in dh]+[('F',t) for t in df]
MEME=['TALK_DIALOG_03','TALK_DIALOG_03_P1','TALK_DIALOG_04','TALK_DIALOG_04_P1','TALK_DIALOG_05','TALK_DIALOG_06']  # meme texte chez les hommes et les femmes
# echange mixte de MoT (male_female_usa_conf) : H33 -> F17 -> H35 -> F19 -> rire de l'homme
MIXTE={('F','TALK_DIALOG_33'):'TALK_DIALOG_17',('H','TALK_DIALOG_17'):'TALK_DIALOG_35',('F','TALK_DIALOG_35'):'TALK_DIALOG_19'}
def prop(b,k,v):
    for i,(q,V) in enumerate(b['p']):
        if q==k: b['p'][i]=(k,[(V[0][0],v)]); return
    assert 0,k
def ecrit(nom,sexe,src):
    r,N,S=copy.deepcopy(src); hr,hN,hS=H; autre='F' if sexe=='H' else 'H'; oN,oS=(F if sexe=='H' else H)[1:]
    nn={x['t']:x for x in N['s']}; ss={x['t']:x for x in S['s']}
    for x in hN['s']:                       # gardes : connaissent toutes les repliques des hommes, mais ne lancent que les leurs
        if sexe=='H' and x['t'] not in nn: y=copy.deepcopy(x); prop(y,'Priority',0); nn[x['t']]=y
    if sexe=='H':
        for x in hS['s']: ss.setdefault(x['t'],copy.deepcopy(x))
    os_={x['t']:x for x in oS['s']}; vague=ss['TALK_DIALOG_11' if sexe=='H' else 'TALK_DIALOG_07']['s']
    muet=nn['TALK_SPEAK_PAUSE_HALF']; A=[]; B=[]
    for g,t in ordre:
        if g in('C',sexe):
            A.append(nn[t])
            if t in ss: B.append(ss[t])
            continue
        m=copy.deepcopy(muet); m['t']='AUTRE_'+t[5:]; prop(m,'Priority',0); A.append(m)
        T=[]
        if (sexe,t) in MIXTE:
            y=copy.deepcopy(ss['TALK_DIALOG_03']['s'][0]); y['t']=MIXTE[sexe,t]; T=[y]
        elif t in MEME: T=copy.deepcopy(ss[t]['s'])
        elif t in os_:
            for y in os_[t]['s']:
                if y['t']=='TALK_DIALOG_SHUTNIK': T+=[dict(copy.deepcopy(y),t='TALK_LAUGHT_%d'%i) for i in(1,2)]
                elif not dial(y['t']) or y['t'] in MEME: T.append(copy.deepcopy(y))
            if os_[t]['s'] and not T: T=copy.deepcopy(vague)
        if T: z=copy.deepcopy(ss['TALK_DIALOG_03']); z['t']=m['t']; z['s']=T; B.append(z)
    N['s']=A; S['s']=B; tous=[x['t'] for x in A]; assert len(set(tous))==len(tous)==len(ordre)<128
    for x in B:
        assert x['t'] in tous
        for y in x['s']: assert y['t'] in tous and y['n']=='Transition' and not y['t'].startswith('AUTRE'),(x['t'],y['t'])
    o=shv2.octets(r); q,_=shv2.bloc(o,8); assert shv2.octets(q)==o; open(O+'/'+nom+'.shadvs','wb').write(o)
    dep=[x['t'] for x in A if dict(x['p'])['Priority'][0][1]]; assert len(dep)<=32
    print(nom,len(A),'lignes',len(B),'etats',sum(len(x['s']) for x in B),'liens ; lancent :',len(dep)); return tous
R=[ecrit('py_male_usa','H',H),ecrit('py_male_usa_guards','H',G),ecrit('py_female_usa','F',F)]
assert R[0]==R[1]; print('alignes :',all(a.replace('AUTRE_','TALK_')==b.replace('AUTRE_','TALK_') for a,b in zip(R[0],R[2])))
