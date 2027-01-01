"""Petites reponses : un son par PHRASE (py_..._talk_other_24, _66...) au lieu d'un son qui tire au hasard entre plusieurs phrases : le nom dit donc exactement ce qui est dit (sous-titres justes).
Les lignes TALK_x_1, _2... des trois fichiers de repliques prennent chacune une phrase ; lignes ajoutees A LA FIN, dans le meme ordre partout (voir repliques_mixtes.py).
python3 sons_phrases.py <pysoundsfx.shadvs> <ConfLogic> <Voix_a_transcrire>      (a passer une seule fois, apres repliques_mixtes.py)"""
import sys,os,re,copy,collections,shv2
P,C,V=sys.argv[1:4]; num={}
for w in os.listdir(V):
    m=re.match(r'(\d\d)_([HF])_(.+)\.wav$',w)
    if m: num[m.group(2),m.group(3)]=int(m.group(1))
def phrase(p):
    b=p.split('\\')[-1]; m=re.match(r'(dialog_\d\d)_(\d\d)(p\d)?_(us|br)\.wav$',b) or re.match(r'(\w+?_\d\d)_(\d\d)(p\d)?_(us|br)\.wav$',b)
    return num['F' if 'FEMALE' in p.upper() else 'H',m.group(1)+(m.group(3) or '')]
r=shv2.lire(P); multi={}
def w(b):
    for x in b['s']:
        if x['n']=='group' and x['t']=='py':
            for y in list(x['s']):
                G=collections.OrderedDict()
                for k,W in y['p']:
                    if k=='audio': G.setdefault(phrase(W[0][1]),[]).append(W)
                if len(G)<2: continue
                multi['py_'+y['t']]=sorted(G)
                for n in sorted(G):
                    z=copy.deepcopy(y); z['t']+='_%02d'%n; z['p']=[]; fait=0
                    for k,W in y['p']:
                        if k!='audio': z['p'].append((k,copy.deepcopy(W)))
                        elif not fait: z['p']+=[('audio',q) for q in G[n]]; fait=1
                    if len(G[n])<2: z['p']=[q for q in z['p'] if q[0]!='DontRepeat']
                    x['s'].append(z)
        else: w(x)
w(r); assert multi,'deja fait ?'; print(multi)
F={n:shv2.lire(C+'/'+n+'.shadvs') for n in('py_male_usa','py_male_usa_guards','py_female_usa')}
val=lambda x,k:dict(x['p'])[k][0][1]; besoin=collections.OrderedDict(); fam=lambda t:re.sub(r'_\d$','',t)
for f in F.values():
    for x in f['s'][0]['s'][0]['s']:
        if val(x,'SoundName') in multi: g=fam(x['t']); besoin[g]=max(besoin.get(g,0),len(multi[val(x,'SoundName')]),int(x['t'][-1]))
print(dict(besoin))
for n,f in F.items():
    N,S=f['s'][0]['s']; ids=[x['t'] for x in N['s']]; new=[]
    for g,k in besoin.items():
        for i in range(1,k+1):
            t='%s_%d'%(g,i)
            if t not in ids: y=copy.deepcopy(N['s'][ids.index(g+'_1')]); y['t']=t; N['s'].append(y); new.append(t)
    for x in N['s']:
        s=val(x,'SoundName')
        if s in multi and fam(x['t']) in besoin: L=multi[s]; i=int(x['t'][-1])-1; x['p']=[(k,[(0,'%s_%02d'%(s,L[i%len(L)]))] if k=='SoundName' else W) for k,W in x['p']]
    et={x['t']:x for x in S['s']}
    for t in new:                                   # une nouvelle ligne est proposee partout ou la ligne _1 l'est
        for x in S['s']:
            for y in [y for y in x['s'] if y['t']==fam(t)+'_1']: x['s'].append(dict(copy.deepcopy(y),t=t))
        if fam(t)+'_1' in et: S['s'].append(dict(copy.deepcopy(et[fam(t)+'_1']),t=t))
    o=shv2.octets(f); assert len(N['s'])<128; open(C+'/'+n+'.shadvs','wb').write(o); print(n,len(N['s']),'lignes, ajoutees',new)
I=[[x['t'].replace('AUTRE_','TALK_') for x in f['s'][0]['s'][0]['s']] for f in F.values()]; assert I[0]==I[1]==I[2]
open(P,'wb').write(shv2.octets(r))
