"""Conversations de MoT -> Alekhine's Gun (rien n'est modifie dans le jeu d'origine).
python3 dialogues.py <dossier de MoT> <dossier d'Alekhine's Gun> <Scripts_ProjectY> [ecrire]
 - Scripts_ProjectY/ConfLogic/py_*.shadvs : lots de repliques convertis (0x101 -> 0x200 ; poses equivalentes ; Node/Dest -> State/Transition ; Alekhine IGNORE "Dest")
 - Scripts_ProjectY/pysoundsfx.shadvs     : basesoundsfx.shadvs d'Alekhine + un groupe "py" avec les voix de MoT (lu a la place de l'original par NOTRE COPIE de l'exe, voir Surveiller_AG.ps1)
 - Alekhine's Gun/Sounds/Enemies/Voice/MoT/... : les .wav (fichiers ajoutes)"""
import sys,os,struct,shutil
import sh1,shv2
M,A,N=sys.argv[1:4]; ECRIRE=len(sys.argv)>4
LOTS=['male_usa_conf','male_usa_guards_conf','female_usa_conf']
VOIX={'male_usa_conf':'male_usa_civ','male_usa_guards_conf':'male_usa','female_usa_conf':'female_usa'}
POSE={'Relaxed_Talk_1':'Custom_Stroy_Tell','Relaxed_Talk_2':'Custom_Stroy_Tell','Relaxed_Talk_3':'Custom_Talk_Evidence5','Relaxed_Talk_Express1':'Custom_Talk_Workers5','Relaxed_Talk_Express2':'Custom_Talk_Workers5',
 'Relaxed_Talk_Rub':'Custom_Talk_Workers6','Act_Hotel_Yell':'Custom_Talk_Workers5','Act_Hotel_TalkAlarm':'Custom_Talk_Workers6',"Relaxed_Talk_Don'tKnow":'Custom_Talk_Evidence5',"Relaxed_Talk_Don'tKnow2":'Custom_Talk_Evidence5',
 'Relaxed_Talk_Kivok1':'Custom_Yes','Relaxed_Talk_Kivok2':'Custom_Yes','Relaxed_Talk_Laugh1':'Custom_Yes','Relaxed_Talk_Laugh2':'Custom_Yes','Relaxed_Talk_Laugh3':'Custom_Yes',
 'Relaxed_Talk_Scratch1':'Custom_HeadScratch','Relaxed_Talk_Scratch2':'Custom_Chin','':'','@idle_anim':'@idle_anim'}
BOUCLE={'Custom_Stroy_Tell','Custom_Talk_Evidence5','Custom_Talk_Workers5','Custom_Talk_Workers6'}   # dans les lots officiels, ces poses ont ": time = duree"
def tous(r,L=None):
    L=[] if L is None else L; L.append(r); [tous(x,L) for x in r['s']]; return L
def duree(f):
    b=open(f,'rb').read(4096); i=b.find(b'fmt '); d=b.find(b'data'); return struct.unpack_from('<I',b,d+4)[0]/struct.unpack_from('<I',b,i+16)[0]
sfx=sh1.lire(M+'/Sounds/BaseSoundsfx.shadvs')[0]; EFF={r['t']:[V[0][1] for k,V in r['p'] if k=='audio'] for r in tous(sfx) if r['n']=='effect'}
ai=sh1.lire(M+'/Scripts/ai.shadvs')[0]; TPL={r['t']:{x['t']:[y['t'] for y in x['s']] for x in r['s']} for r in tous(ai) if r['n']=='Template'}
son={}; wav={}; manque=set()
def effet(nom,voix):
    if not nom: return ''
    src=TPL[voix].get(nom[1:],[]) if nom[0]=='@' else [nom]; n=(voix+'_'+nom[1:]) if nom[0]=='@' else nom; L=[]
    for s in src:
        for f in EFF.get(s,[]):
            if os.path.exists(M+'/'+f.replace('\\','/')): L.append(f)
            else: manque.add(f)
    if not L: manque.add(nom); return ''
    for f in L: wav[f]=f.replace('\\Voice\\','\\Voice\\MoT\\')
    son[n]=L; return 'py_'+n
TY={'Priority':3,'Length':1,'PauseTime':1,'RandomMsgTime':1,'RandomMsgProbability':1,'Probability':1}
def conv(lot):
    r=sh1.lire(M+'/Scripts/ConfLogic/%s.shadvs'%lot)[0]; c=r['s'][0]; nodes,fsm=c['s']; N2=[]; inf=[]
    for x in nodes['s']:
        P={k:V[0][1] for k,V in x['p'] if k[0]!='_'}; e=effet(P.get('SoundName',''),VOIX[lot]); L=float(P.get('Length',0) or 0)
        d=[duree(M+'/'+f.replace('\\','/')) for f in son[e[3:]]] if e else []
        if P['Type']!='WAIT' : L=max([L]+[round(z+.2,1) for z in d]) if d else (L or 2.)
        elif x['t']!='TALK_WAIT' and not L: L=2.
        a=POSE[P.get('AnimationName','')]; 
        if x['t']=='TALK_WAIT': a='Custom_Stroy_Listen'
        if a in BOUCLE: a+=': time = %g'%L
        P.update(AnimationName=a,SoundName=e,Length=L); inf.append((x['t'],L,[round(z,1) for z in d]))
        N2.append({'n':'Node','t':x['t'],'s':[],'p':[(k,[(0 if isinstance(v,str) else TY.get(k,4),v if isinstance(v,str) else float(v) if TY.get(k)==1 else int(v))]) for k,v in P.items()]})
    noms={x['t'] for x in N2}; S2=[]
    for x in fsm['s']:
        assert x['t'] in noms; D=[]
        for y in x['s']:
            assert y['n']=='Dest' and y['t'] in noms,(y['n'],y['t']); D.append({'n':'Transition','t':y['t'],'s':[],'p':[(k,[(TY.get(k,4),float(V[0][1]) if TY.get(k)==1 else int(V[0][1]))]) for k,V in y['p']]})
        S2.append({'n':'State','t':x['t'],'p':[],'s':D})
    return {'n':'root','t':'','p':[],'s':[{'n':'conferention','t':'','p':[],'s':[{'n':'Nodes','t':'','p':[],'s':N2},{'n':'FSM','t':'','p':[],'s':S2}]}]},inf
def verifie(r,f=None):
    o=shv2.octets(r); x,p=shv2.bloc(o,8); assert p==len(o) and shv2.octets(x)==o; return o
if __name__=='__main__':
    SORT={}
    for l in LOTS:
        r,inf=conv(l); SORT['ConfLogic/py_'+l.replace('_conf','')+'.shadvs']=verifie(r); print(l,len(inf),'repliques, durees',inf[:14])
    b=shv2.lire(A+'/Sounds/basesoundsfx.shadvs'); ch=[x for x in b['s'] if x['t']=='voice'][0]
    f=lambda v:[(1,float(v))]
    g={'n':'group','t':'py','p':[],'s':[{'n':'effect','t':n,'s':[],'p':[('minDistance',f(.1)),('maxDistance',f(100)),('cacheLifetime',[(3,30)])]+[('audio',[(0,wav[a])]) for a in L]+[('volume',f(3)),('Obstacles',[(4,1)]),('IsVoice',[(4,1)])]+([('DontRepeat',[(4,1)])] if len(L)>1 else [])} for n,L in sorted(son.items())]}
    ch['s'].append(g); SORT['pysoundsfx.shadvs']=verifie(b)
    print(len(son),'sons,',len(wav),'wav,',sum(os.path.getsize(M+'/'+a.replace('\\','/')) for a in wav)//2**20,'Mo ; manquants :',sorted(manque))
    if ECRIRE:
        for k,v in SORT.items(): open(N+'/'+k,'wb').write(v); print('ecrit',k,len(v))
        for a,z in wav.items():
            z=A+'/'+z.replace('\\','/'); os.makedirs(os.path.dirname(z),exist_ok=True)
            if not os.path.exists(z): shutil.copyfile(M+'/'+a.replace('\\','/'),z)
