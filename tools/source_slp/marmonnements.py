"""Les gens de MoT parlent aussi tout seuls (voix v_idle, phrases casual_01 a casual_11). Alekhine a le meme systeme ("Idle sounds" deja allume dans nos fiches) mais presque que des toux et des soupirs.
Ajoute les phrases de MoT a v_idle dans NOTRE copie AI.shadvs (modeles default, male_usa_civ, female_usa), les sons dans pysoundsfx.shadvs (groupe py) et les .wav ; puis les numeros 75+ dans Voix_a_transcrire (transcription_2.txt).
python3 marmonnements.py <MoT> <Alekhine's Gun> <Scripts_ProjectY> <Voix_a_transcrire>"""
import sys,os,re,wave,shutil,collections,sh1,shv2
M,A,N,V=sys.argv[1:5]
def tous(r,ch=''):
    for x in r['s']:
        yield ch,x; yield from tous(x,ch+'/'+str(x['t'] or x['n']))
W=lambda a:a.replace('\\','/')
EF={x['t']:[v[0][1] for k,v in x['p'] if k=='audio'] for c,x in tous(sh1.lire(M+'/Sounds/BaseSoundsfx.shadvs')[0]) if x['n']=='effect'}
src={c.split('/')[-1]:x for c,x in tous(sh1.lire(M+'/Scripts/ai.shadvs')[0]) if x['n']=='Voice' and x['t']=='v_idle'}
a=shv2.lire(N+'/AI.shadvs'); assert shv2.octets(a)==open(N+'/AI.shadvs','rb').read(); TY=collections.Counter()
for c,x in tous(a):
    if x['n']=='Sample':
        for k,v in x['p']: TY[(k,v[0][0])]+=1
ty=lambda k:max([(n,t) for (q,t),n in TY.items() if q==k] or [(0,4)])[1]
print('types',{k:ty(k) for k in('PlayerDistance','Interval','Type','Probability','AttentionRelax','ActorAtRoom','TacticalGroup','MinTacticalDistanceSmall','PlayerDistanceSmall')})
utiles=set(); n=0
for c,x in tous(a):
    t=c.split('/')[-1]
    if x['n']=='Voice' and x['t']=='v_idle' and c.startswith('/sounds/') and t in('default','male_usa_civ','female_usa'):
        o=src[{'default':'male_usa'}.get(t,t)]; x['s']=[y for y in x['s'] if not re.match(r'py_|(fe)?male_usa_casual_casual',str(y['t']))]   # les phrases d'Alekhine laissent la place a celles de MoT : 30 entrees au plus ("num < 31", AI_Probability.h)
        for y in o['s']:
            if not re.match(r'(fe)?male_usa_casual_casual',y['t']): continue
            p=[(k,[(ty(k),float(v[0][1]) if ty(k)==1 else int(v[0][1]))]) for k,v in y['p']]
            x['s'].append({'n':'Sample','t':'py_'+y['t'],'s':[],'p':p}); utiles.add(y['t']); n+=1
        assert len(x['s'])<=30,(t,len(x['s']))
        for i,(k,v) in enumerate(x['p']):
            if k=='LocalInterval': x['p'][i]=(k,[(1,1.0)])
b=shv2.octets(a); assert shv2.octets(shv2.lire(N+'/AI.shadvs'))  and n>20; open(N+'/AI.shadvs','wb').write(b); print(n,'phrases ajoutees aux listes')
s=shv2.lire(N+'/pysoundsfx.shadvs'); g=[x for c,x in tous(s) if x['n']=='group' and x['t']=='py'][0]; deja={x['t'] for x in g['s']}; mod=g['s'][0]; nw=0; groupes=[]
for e in sorted(utiles):
    L=[]
    for f in EF[e]:
        if not os.path.exists(M+'/'+W(f)): continue
        z=f.replace('\\Voice\\','\\Voice\\MoT\\'); d=A+'/'+W(z); os.makedirs(os.path.dirname(d),exist_ok=True)
        if not os.path.exists(d): shutil.copyfile(M+'/'+W(f),d); nw+=1
        L.append(z)
    assert L,e; groupes.append((e,L))
    if e not in deja: g['s'].append({'n':'effect','t':e,'s':[],'p':[q for q in mod['p'] if q[0] in('minDistance','maxDistance','cacheLifetime')]+[('audio',[(0,z)]) for z in L]+[q for q in mod['p'] if q[0] not in('minDistance','maxDistance','cacheLifetime','audio')]})
open(N+'/pysoundsfx.shadvs','wb').write(shv2.octets(s)); shv2.lire(N+'/pysoundsfx.shadvs'); print(nw,'wav ajoutes,',len(g['s']),'sons dans le groupe')
# feuille 2
f2=V+'/transcription_2.txt'
if os.path.exists(f2): print('feuille 2 deja la'); sys.exit()
i=max(int(x[:2]) for x in os.listdir(V) if re.match(r'\d\d_',x)); T=['GENS QUI PARLENT TOUT SEULS (meme principe que transcription.txt)','']
dur=lambda z:(lambda w:w.getnframes()/w.getframerate())(wave.open(A+'/'+W(z)))
for e,L in sorted(groupes,key=lambda q:(q[0].startswith('female'),q[0])):
    k='H' if e.startswith('male') else 'F'; c='casual_%02d'%int((re.search(r'casual_(\d\d)$',e) or [0,1])[1])
    if c=='casual_11': continue      # deja le numero 65
    i+=1; Q=sorted(L,key=dur,reverse=True); nom='%02d_%s_%s.wav'%(i,k,c); shutil.copyfile(A+'/'+W(Q[0]),V+'/'+nom)
    for z in Q[1:]: shutil.copyfile(A+'/'+W(z),V+'/autres_voix/%02d_%s_%s'%(i,k,z.split('\\')[-1]))
    T+=['%s   (%.1f s, %d voix)'%(nom,dur(Q[0]),len(Q)),'   US : ','   FR : ','']
open(f2,'wb').write(('\ufeff'+'\r\n'.join(T)).encode('utf-8')); print('dernier numero',i)
