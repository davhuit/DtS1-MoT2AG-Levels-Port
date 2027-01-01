"""Mission de Project Y -> .slp : bloc TRGR (declencheurs), 4 ancres a fonction (SCRT de MoT), noms des deux coffres.
python3 mission.py entree.slp sortie.slp   (trg_mot.json vient de trg_mot.py)"""
import sys,struct,math,json
sys.path.insert(0,'.')
import routines as RO,pnj,ancre_mot,trg_ag
from br import objs
from y2 import blocs
P=struct.pack; S=pnj.S; u=lambda b,p:struct.unpack_from('<I',b,p)[0]
# --- planches a dessin : numero d'objet, photo la plus proche
PLANCHE={1:191,2:1045,3:1044,4:595}; DIST=17.
DESSIN=(-.85,2.65,-1.3); NORM=(0.,.17,-.985)
def tourne(v,q):   # rotation par quaternion (x,y,z,w)
    x,y,z,w=q; t=(2*(y*v[2]-z*v[1]),2*(z*v[0]-x*v[2]),2*(x*v[1]-y*v[0]))
    return (v[0]+w*t[0]+y*t[2]-z*t[1],v[1]+w*t[1]+z*t[0]-x*t[2],v[2]+w*t[2]+x*t[1]-y*t[0])
def objet(h,R,i): a,n=R[i]; q=a+len(n)+1; return n,struct.unpack_from('<3f',h,q),struct.unpack_from('<4f',h,q+24)
ACTION='scripts:Triggers\\ActionTrigger.lua'; ZONE='scripts:Triggers\\FunctionTrigger.lua'
def act(f,txt,uid,test='false'): return ACTION,[f,'','',txt,'0','false',uid,'','false',test,'','false']
def zone(f): return ZONE,[f]+['']*3+['false']+['']*7
QUOI={'FotoTrigger_1':act('OnAction_FOT1','PHOT','FOT1'),'FotoTrigger_02':act('OnAction_FOT2','PHOT','FOT2'),'FotoTrigger_03':act('OnAction_FOT3','PHOT','FOT3'),'FotoTrigger_04':act('OnAction_FOT4','PHOT','FOT4'),
 'GetDocsTrigger01':act('OnAction_SEF1','DOCS','SEF1','false'),'GetDocsTrigger02':act('OnAction_SEF2','DOCS','SEF2','false'),
 'SmokeStationTrigger_1':act('OnAction_SMKS','SMKS','SMKS'),'CrashAlertTrigger_01':act('OnAction_CRAL','CRAL','CRAL'),'LocalAlarmTrigger_01':act('OnAction_CLLA','CLLA','CLLA'),
 'ExitTrigger':zone('OnEnter_Exit'),'MarkTrigger_3':zone('OnEnter_Mark3'),'MarkTualet':zone('OnEnter_MarkTualet'),'CheckKey_1':zone('OnEnter_CheckKey1'),'CheckKey_2':zone('OnEnter_CheckKey2'),'RoomTrigger_01':zone('OnEnter_Room')}
def declencheurs(vue):
    L=[]; i=0
    for t in json.load(open('trg_mot.json')):
        if t['nom'] not in QUOI: continue
        lua,par=QUOI[t['nom']]; pos=list(t['pos']); n=t['nor']; w,h,d=[a-b for a,b in zip(t['mx'],t['mn'])]; mi,ma=t['mn'],t['mx']
        if t['nom'].startswith('Foto'):   # on regarde la planche
            c=vue[int(t['uid'][0])]['centre']; n=(c[0]-pos[0],0,c[2]-pos[2])
        l=math.hypot(n[0],n[2]); n=(n[0]/l,0,n[2]/l); s=math.atan2(n[0],n[2])
        bas=RO.sol((pos[0],mi[1]-4,pos[2])); bas=bas if mi[1]-9<bas<mi[1]+2 else mi[1]
        y0=min(mi[1],bas+.3); pos=[(mi[0]+ma[0])/2,(y0+ma[1])/2,(mi[2]+ma[2])/2]; h=ma[1]-y0
        if abs(n[0])>.85: w,d=d,w       # boite de MoT alignee sur les axes -> boite tournee d'Alekhine
        if t['nom'].startswith('Foto'): w=d=26.; pos[0]+=6*n[0]; pos[2]+=6*n[2]   # Hiei- : trop dur de bien se placer avec les boites de MoT
        elif lua==ACTION: k=14. if 'Docs' in t['nom'] else 20.; w,d=max(w,k),max(d,k)
        ax=abs(math.cos(s))*w/2+abs(math.sin(s))*d/2; az=abs(math.sin(s))*w/2+abs(math.cos(s))*d/2
        C,Z=math.cos(s),math.sin(s)
        L.append(dict(tete='0000000003010000000000000408000000',nom=t['nom'],id=P('<II',0x5B700000+i*0x200,31500+i).hex(),pos=pos,ech=(1,1,1),quat=(0,math.sin(s/2),0,math.cos(s/2)),
          mat=(C,0,-Z,0, 0,1,0,0, Z,0,C,0, *pos,1),mn=(pos[0]-ax,y0,pos[2]-az),mx=(pos[0]+ax,ma[1],pos[2]+az),col='32ffffff',taille=(w,h,d),lua=lua,cmd='',uid='00000000',par=par)); i+=1
        print('%-22s'%t['nom'],[round(x,1) for x in pos],'boite',[round(x,1) for x in(w,h,d)],'sol',round(bas,1),'regard',[round(x,2) for x in n],par[0])
    return L
FONC={b'AN69':('OnSetup_TalkScientist','',"Relaxed_Talk_1"),b'AN70':('','OnExecute_ResetStation','Relaxed_Act1'),b'AN73':('OnSetup_TalkOfficer','',"Relaxed_Talk_Don'tKnow"),b'AN76':('','OnExecute_ResetCrash','Act_Rasplata_Radio')}
def ancres():
    out=[]; i=100
    for a in ancre_mot.ancres(open('ancres_mot.bin','rb').read())[0]:
        if a['tag'] not in FONC: continue
        fs,fe,anim=FONC[a['tag']]; b=dict(a); b['type']='CAIR'; b['groupes']=[0]; b['par']=[anim,a['par'][1]]; k,info=RO.ancre(i,b)
        j=k.index(b'CAIR'[::-1]); w=a['par'][1]
        pr=[(1,0xffffffff,0,'Execute time',a['duree']),(1,0xffffffff,0,'Use time',a['saut'][0]),(9,0xffffffff,0,'Script','Scripts:Anchor\\AnimAnchorFunction.lua'),(17,0xffffffff,0,'Animation Name',info[3]),(2,0xffffffff,0,'Use Group',0),
            (4,0xffffffff,0,'Setup Function Name',fs),(4,0xffffffff,0,'Execute Function Name',fe),(4,0xffffffff,0,'Notify Function Name',''),(1,0xffffffff,0,'Setup Wait Time',0.),(1,0xffffffff,0,'Execute Wait Time',0.),(1,0xffffffff,0,'Notify Wait Time',0.),(1,0xffffffff,0,'Notify time',100000.)]
        out.append(k[:j]+b'ANFN'[::-1]+pnj.ecr(0x14c060e5,pr)+P('<I',len(w)+1)+w.encode()+b'\0'); print('ancre',a['tag'],info[3],fs or fe,a['duree'],a['saut'][0],[round(x,1) for x in info[4]]); i+=1
    return out
def coffres(h):
    c=bytearray(h); R=objs(h)
    for i,nom in((1258,b'SEF1'),(1259,b'SEF2')):
        n,p,_=objet(h,R,i); assert b'seif_mod_door' in n.lower(); z=R[i+1][0]; q=h.rfind(bytes(5)+b'\x20'+bytes(8)+b'\x80\x3f\x04\0\0\0\0',0,z); assert R[i][0]<q and z-q<48,(z-q)
        c[q:q+4]=nom[::-1]; print('coffre',i,nom,[round(x,1) for x in p])
    return bytes(c)
def etages(c):   # numero d'etage de chaque zone (fix[8]) : le jeu ouvre la carte sur la page de la zone du joueur
    from visa import zone,tail
    import collections
    n=u(c,0); p=4; o=bytearray(c); C=collections.Counter()
    for _ in range(n):
        r,p=zone(c,p); q=p; t,p=tail(c,p,r['fl']); k=c.index(t['fix'],q)
        assert c.count(t['fix'],q,p)==1
        bas=r['pos'][1]+r['min'][1] if r['min'][1]<0 else r['min'][1]; nom=r['name'].decode()
        et=2 if nom=='VisArea09' else 0 if bas<-20 else 1 if bas<10 else 2 if bas<50 else 3
        o[k+8]=et; C[et]+=1
    assert p==len(c); print('zones par etage',dict(C)); return bytes(o)
def fumee(c):
    nom=b'Panne_01'; path=b'game:Levels\\ProjectY\\smoke.sef'; p=(153.,-3.,-356.); lo,hi=(-8,-1.5,-8),(8,40,8)
    o=P('<IIBH',1,0x804,0,len(nom)+1)+nom+b'\0'+P('<II',0x25010000,7690)+P('<3f3f4f',*p,1,1,1,0,0,0,1)+b'\0\xff\0\xff'+b'SMKS'[::-1]+P('<16f',1,0,0,0,0,1,0,0,0,0,1,0,*p,1)
    o+=P('<6f',*[a+b for a,b in zip(p,lo)],*[a+b for a,b in zip(p,hi)])+P('<IH',6,len(path)+1)+path+b'\0'; return P('<I',u(c,0)+1)+c[4:]+o
LAVABO=(-201.21,30.06,-238.39),(-.8,0,.65)   # robinet en face et meme distance que dans les niveaux officiels (ancre a 8,6 du bac)
def lavabo(c):   # AN48 : MoT reutilise "uriner" devant un lavabo. La vraie animation d'Alekhine est Custom_Bathe_Hands (Custom_HandsWash n'est que le nom de son SON)
    i=c.index(b'84NA'); a=S('Custom_Toilet'); j=c.index(a,i); assert j-i<200; return c[:j]+S('Custom_Bathe_Hands')+c[j+len(a):]
RECUL=[((2.0,65.0,69.7),(-2.2,0,0)),((1.7,65.0,116.2),(-2.2,0,0))]   # Custom_TurnRadio devant les armoires vertes : la main entrait dedans (video 18-30-57, 3:43)
def reculer(c):
    import verif_tagp
    L,_=verif_tagp.lire(c); o=bytearray(c)
    for (x,y,z),d in RECUL+[LAVABO]:
        r,=[r for r in L if r['typ']==1 and abs(r['pos'][0]-x)<.06 and abs(r['pos'][1]-y)<.1 and abs(r['pos'][2]-z)<.06]; p=r['pos']; b=P('<3f',*p)
        i=c.index(b); j=c.index(b,i+12); assert c.count(b)==2 and j-i==12+12+16+48,(c.count(b),j-i)   # position, puis derniere ligne de la matrice
        n=[a+e for a,e in zip(p,d)]; B=struct.unpack_from('<6f',c,j+16); assert B[0]<p[0]<B[3]
        o[i:i+12]=o[j:j+12]=P('<3f',*n); o[j+16:j+40]=P('<6f',*[v+d[k%3] for k,v in enumerate(B)]); print('recul',[round(v,1) for v in p],'->',[round(v,1) for v in n])
    return bytes(o)
def main(e,s):
    d=open(e,'rb').read(); res=d[:8]; T=[t for t,_,_ in blocs(d)]; assert b'RGRT' not in T
    h=[d[p+8:p+8+m] for t,p,m in blocs(d) if t==b'HSRB'][0]; R=objs(h); vue={}
    for k,i in PLANCHE.items():
        n,p,q=objet(h,R,i); assert b'kulman' in n.lower(); c=[a+b for a,b in zip(p,tourne(DESSIN,q))]; v=tourne(NORM,q); o=[a+DIST*b for a,b in zip(c,v)]; vue[k]=dict(centre=c,oeil=o,dir=[-x for x in v]); print('photo',k,'oeil',[round(x,1) for x in o],'direction',[round(-x,2) for x in v])
    json.dump(vue,open('mission_photos.json','w'))
    TR=declencheurs(vue)
    for t,p,m in blocs(d):
        c=d[p+8:p+8+m]
        if t==b'HSRB': c=coffres(c)
        if t==b'ASIV': c=etages(c)
        if t==b'TFFE': c=fumee(c)
        if t==b'PGAT': A=ancres(); c=reculer(lavabo(c)); c=P('<I',u(c,0)+len(A))+c[4:]+b''.join(A)
        if t==b'SDNS': k=trg_ag.ecrire(TR); res+=b'RGRT'+P('<I',len(k))+k
        res+=t+P('<I',len(c))+c
    res+=d[p+8+m:]; open(s,'wb').write(res); print(len(d),'->',len(res))
if __name__=='__main__': main(*sys.argv[1:3])
