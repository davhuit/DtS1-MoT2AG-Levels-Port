"""Prepare X:\\AG_Tools\\MoT_vers_AG\\Voix_a_transcrire : une voix par phrase, dans l'ordre des conversations, + une feuille a remplir.
python3 voix.py <Sounds/Enemies/Voice/MoT> <Scripts_ProjectY> <dossier de sortie>"""
import os,re,sys,wave,shutil,collections,shv2
V,N,O=sys.argv[1:4]; G=collections.defaultdict(list)
for d,_,F in os.walk(V):
    for f in F:
        m=re.match(r'(dialog_\d\d)_(\d\d)(p\d)?_(us|br)\.wav$',f) or re.match(r'(\w+?_\d\d)_(\d\d)(p\d)?_(us|br)\.wav$',f); assert m,f
        w=wave.open(d+'/'+f); G[('F' if 'FEMALE' in d else 'H',m.group(1)+(m.group(3) or ''))].append((w.getnframes()/w.getframerate(),d+'/'+f,f))
# ordre : on suit les enchainements des trois lots de repliques
ordre=[]; vus=set()
for lot,s in(('male_usa','H'),('male_usa_guards','H'),('female_usa','F')):
    r=shv2.lire(N+'/ConfLogic/py_%s.shadvs'%lot)['s'][0]; nodes,fsm=r['s']; E={x['t']:[y['t'] for y in x['s']] for x in fsm['s']}; cle={}
    for x in nodes['s']:
        m=re.match(r'TALK_DIALOG(?:_(\d\d))?(?:_P(\d))?$',x['t'])
        if m: cle[x['t']]='dialog_%s%s'%(m.group(1) or '01','p'+m.group(2) if m.group(2) else '')
    cibles={y for v in E.values() for y in v}; deb=[t for t in cle if t not in cibles]+list(cle)
    for t in deb:
        c=[]
        while t and t in cle and t not in c and (s,cle[t]) not in vus:
            c.append(t); vus.add((s,cle[t])); S=[y for y in E.get(t,[]) if y in cle]; t=S[0] if S else None
        c=[(s,cle[a]) for a in c if (s,cle[a]) in G]
        if c: ordre.append(c)
faits={k for c in ordre for k in c}; reste=sorted(k for k in G if k not in faits)
L=['VOIX DE MOMENT OF TRUTH A TRANSCRIRE','','Une ligne par phrase. Ecris le texte anglais apres "US :" ; "FR :" sera pour plus tard.','Si un mot est incomprehensible, mets (?). Les autres voix qui disent la meme phrase sont dans le dossier "autres_voix" : utiles si un mot est mal prononce.','Si une autre voix ne dit PAS la meme chose, note-le a cote.','H = homme, F = femme. Les phrases d\'un meme bloc se suivent dans la conversation.','']
n=0; nc=0
def ajoute(k):
    global n
    n+=1; T=sorted(G[k],reverse=True); d,p,f=T[0]; nom='%02d_%s_%s.wav'%(n,k[0],k[1]); shutil.copyfile(p,O+'/'+nom)
    for _,q,z in T[1:]: shutil.copyfile(q,O+'/autres_voix/%02d_%s_%s'%(n,k[0],z))
    L.extend(['%s   (%.1f s, %d voix)'%(nom,d,len(T)),'   US : ','   FR : ',''])
os.makedirs(O+'/autres_voix',exist_ok=True)
for c in ordre:
    nc+=1; L.append('=== Conversation %d ===%s'%(nc,'' if len(c)>1 else ' (phrase seule)')); [ajoute(k) for k in c]
L.append('=== Petites reponses (oui, ouais, rires...) ==='); [ajoute(k) for k in reste]
t=O+'/transcription.txt'; assert not os.path.exists(t),'feuille deja la : ne pas ecraser'
open(t,'wb').write(('\ufeff'+'\r\n'.join(L)).encode('utf-8')); print(n,'phrases',sum(len(v) for v in G.values()),'wav ;',nc,'conversations ; duree des voix principales %.0f s'%sum(max(G[k])[0] for k in G)); print([[k[0]+k[1][7:] for k in c] for c in ordre]); print(reste)
