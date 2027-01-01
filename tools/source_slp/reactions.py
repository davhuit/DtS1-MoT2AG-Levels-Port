"""Reactions des gardes (MoT -> AG) : tenues, zones barrees, points de tir, tournee de l'officier.   python3 reactions.py entree.slp sortie.slp <dossier mission\\ProjectY>
MoT : 8 gardes barrent un passage (AI_GuardRoom + AI_GuardRadius + Level.CheckNeedStop) ; AI_DecamouflageLevel = JUSQU'A QUELLE TENUE il reconnait le joueur (ce n'est pas une vitesse) :
0 personne, 1 civil, 2 civil et soldat, 3 tous. Pendant l'alarme, AI_AlertDecamouflageLevel prend sa place : 0 comme d'habitude, 1 personne, 2 civil, 3 civil et soldat, 4 tous. (Listes de l'editeur de MoT + Truth.exe 0x753dc0.)
AG : une forme par role + zones.shadvs (forme du garde x tenue du joueur x zone -> reaction)."""
import sys,struct,math,collections
from y2 import blocs
import pnj,pnj_lire as L,pnj_mot,wp_mot,wp_ag,trg_ag,shv2
P=struct.pack; U=lambda b,p:struct.unpack_from('<I',b,p)[0]
SCI,SOL,OFF='Scientist','Soldier','Officer'; TENUES=(SCI,SOL,OFF)
# garde : (piece gardee x0,x1,z0,z1), sol, tenues arretees. TOUTE la piece (VisArea de MoT) depuis le 01/01 23:20 : avec le seul rayon du garde, il abandonnait des que le joueur avancait dans la piece (MoT, lui, tire).
# MS09 : sa "piece" est la salle du cyclotron entiere ; seulement le sas et la passerelle derriere sa porte
BARRE={'AS02':((-80,-8,-556,-472),26,(SCI,SOL)),'AS06':((53,203,-363,-211),-9,(SCI,)),'AS08':((214,275,-363,-241),-9,(SCI,SOL)),'AS13':((113,163,-869,-786),-44,(SCI,)),
 'AS14':((-41,112,-868,-821),-44,(SCI,SOL)),'MS08':((-38,13,-75,257),61,(SOL,)),'MS09':((-240,-120,-44,0),26,(SCI,SOL)),'MS18':((-167,-121,-197,-45),26,(SOL,))}
# + une bande devant la porte, jusqu'a 50 cm devant le garde : il tourne le DOS a la piece, sans elle il ne voit jamais le joueur y entrer (MS09, videos 22-31-35 et 23-26-27). Zone d'AS02 : deja des deux cotes.
DEVANT={'AS06':(62,90,-374,-363),'AS08':(233,261,-374,-363),'AS13':(127,155,-786,-775),'AS14':(112,127,-855,-823),'MS08':(-56,-38,-70,-46),'MS09':(-161,-134,-56,-44),'MS18':(-151,-122,-212,-197)}
NOMS={'AS06':'AmericanSoldier06'}   # MoT donne AS06 a trois soldats ; seul celui qui a une AI_GuardRoom barre le passage
BASE={'Actor\\Ranger':SOL,'Actor\\MajorUS':OFF,'Actor\\Scientist':SCI,'Actor\\LieutenantFemale':'Woman'}
def vues(d,a):   # tenues reconnues (tout le temps, pendant l'alarme)
    return TENUES[:d],TENUES[:d if a==0 else a-1]
VITESSE={1:2.,2:4.,3:8.}   # niveau 0 a 3 -> DecamouflageTimeCoeff : plus c'est grand, plus on est reconnu vite (1 : 10 s, 2 : 6,5 s, 4 : 4,8 s, 8 : 3,9 s). Choix de Hiei- le 01/01 : commencer dur, baisser ensuite
def niveau(d,a): return max(d,a-1)   # le plus haut des deux, sans ou avec l'alarme
def vitesse(v): x=niveau(v[1],v[2]); return max(4. if v[3] else 0,VITESSE.get(x,0))   # un garde qui barre un passage : au moins 4
def roles():
    R={}
    for r in pnj_mot.mot(open('enty_mot.bin','rb').read()):
        q={x[3]:x[4] for x in r['props']}
        if 'AI_AlertGroup' in q: R[r['nom']]=(bytes.fromhex(r['tete'])[16:20][::-1].decode('latin1'),q['AI_GuardRoom'],q['AI_DecamouflageLevel'],q['AI_AlertDecamouflageLevel'])
    return R
def personnages(b,F):
    n=U(b,0); p=4; o=P('<I',n); RO=roles(); vus=set()
    for _ in range(n):
        r,p=L.ent(b,p); assert pnj.fiche(r)==r['raw']
        uid,piece,d,a=RO[r['nom']]; base=BASE[r['cls']]
        if piece: assert uid in BARRE; f='Guard'+uid; vus.add(uid)
        else: f=base+(str(d)+str(a) if d or a else '')
        F[f]=(base,d,a,uid if piece else None)
        r['props']=[(t,g,fl,k,f if k=='AI_Form' else (base if base!='Woman' else '') if k=='AI_BodyForm' else v) for t,g,fl,k,v in r['props']]; o+=pnj.fiche(r)
    assert p==len(b) and vus==set(BARRE),vus; return o
def zones_trg(c):
    T,p=trg_ag.lire(c); assert p==len(c) and trg_ag.ecrire(T)==c and not any('ZoneTrigger' in t['lua'] for t in T)
    for i,(g,n,lettre,(x0,x1,z0,z1),sol) in enumerate([(g,'Stop_'+g,'Z',b[0],b[1]) for g,b in BARRE.items()]+[(g,'Devant_'+g,'Y',b,BARRE[g][1]) for g,b in DEVANT.items()]):
        y0,y1=sol-1,sol+19; c=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)
        T.append(dict(tete='0000000003010000000000000408000000',nom=n,id=P('<II',0x5B780000+i*0x200,31700+i).hex(),pos=c,ech=(1,1,1),quat=(0,0,0,1),mat=(1,0,0,0,0,1,0,0,0,0,1,0,*c,1),
          mn=(x0,y0,z0),mx=(x1,y1,z1),col='32ffffff',taille=(x1-x0,y1-y0,z1-z0),lua='scripts:Triggers\\ZoneTrigger.lua',cmd='',uid='00000000',par=['stop_'+g,g[0]+lettre+g[2:],'','false','0','false','','','false','true','','false']))
    return trg_ag.ecrire(T)
def points_tir(x):
    """MoT : direction + drapeaux (1 mur, 2 caisse, 0x10|0x20 tir vers +x, 0x10 tir vers -x ; verifie : 58 points sur 72 et 58 sur 65 ont bien ce cote libre). AG : orientation du point + fiche de 40 octets"""
    M,_=wp_mot.lit(open('wayp_mot.bin','rb').read()); R,fin=wp_ag.lit(x); assert len(M)==len(R) and fin==len(x); o=b''; d=0; C=collections.Counter()
    for m,r in zip(M,R):
        assert not r['feu']
        if not m['feu']: continue
        assert r['pos']==m['pos']   # 3 points deplaces par couple_escalier.py, aucun de tir
        dx,_,dz,f=m['feu']; n=math.hypot(dx,dz); s,c=dx/n,dz/n; a=math.atan2(s,c); f&=~8
        t=b'FPCB' if f&2 else b'FPCW' if f&0x20 or f==1 else b'FCWR'; C[t]+=1
        k=r['s']+7+struct.unpack_from('<H',x,r['s']+5)[0]+8; assert struct.unpack_from('<3f',x,k)==r['pos']
        q=k+132; assert x[q+37:q+41].hex()==r['sig'] and U(x,q+45)==0
        w=bytearray(x[d:q+49]); z=k-d; w[z+24:z+40]=P('<4f',0,math.sin(a/2),0,math.cos(a/2)); w[z+40:z+88]=P('<12f',c,0,-s,0,0,1,0,0,s,0,c,0); w[-4:]=P('<I',1)
        o+=bytes(w)+bytes.fromhex('021000006a69c673dba45d00a0f81800')+P('<I',0x11)+t[::-1]+P('<4f',0,0,0,0); d=q+49
    o+=x[d:]; V,p=wp_ag.lit(o); assert p==len(o) and sum(bool(v['feu']) for v in V)==sum(C.values()) and [v['l'] for v in V]==[v['l'] for v in R]; print('points de tir',dict(C)); return o
def tournee(c):
    """3 ancres CheckGuardian : l'officier AmericanOfficer04 passe voir MS18, MS09 et MS08"""
    for tag,g in((b'05NA','MS18'),(b'15NA','MS09'),(b'25NA','MS08')):
        i=c.index(b'\xff'*4+tag+b'RIAC')+8; h=c[i+4:i+12]; q=c.index(b'PTf\0',i); _,pr,e=L.props(c,q); V={x[3]:x[4] for x in pr}
        n=[(1,0xffffffff,0,'Execute time',V['Use time']),(1,0xffffffff,0,'Use time',4.),(9,0xffffffff,0,'Script','Scripts:Anchor\\AnimAnchorFunction.lua'),(17,0xffffffff,0,'Animation Name','Custom_Yes'),(2,0xffffffff,0,'Use Group',V['Use Group']),
           (4,0xffffffff,0,'Setup Function Name','OnSetup_Voir'+g),(4,0xffffffff,0,'Execute Function Name',''),(4,0xffffffff,0,'Notify Function Name',''),(1,0xffffffff,0,'Setup Wait Time',0.),(1,0xffffffff,0,'Execute Wait Time',0.),(1,0xffffffff,0,'Notify Wait Time',0.)]
        m=modele_anfn(c); assert [x[:4] for x in n]==[x[:4] for x in m[:len(n)]],([x[3] for x in m]); n+=m[len(n):]
        c=c[:i]+b'ANFN'[::-1]+pnj.ecr(0x14c060e5,n)+c[e:]
    return c
def modele_anfn(c):   # une ancre ANFN posee par mission.py
    i=c.index(b'ANFN'[::-1]); return L.props(c,i+4)[1]
def fichier(F,S):
    b=lambda n,t='',p=(),s=():{'n':n,'t':t,'p':list(p),'s':list(s)}; s=lambda k,v:(k,[(0,v)]); i=lambda k,v:(k,[(4,v)])
    ref=shv2.lire(sys.argv[4] if len(sys.argv)>4 else 'zones_modele.shadvs')
    for x in ref['s']:   # memes types de valeurs qu'un niveau officiel
        for y in x['s']:
            for k,v in y['p']:
                if k in('KnowPlayer','Guard','ScoreCivilian'): i=lambda k,v,t=v[0][0]:(k,[(t,v)])
    Z=[b('Zone','global'),b('Zone','global:know',[i('KnowPlayer',1)]),b('Zone','#body'),b('Zone','#lockpick'),b('Zone','alarm')]+[b('Zone','stop_'+g) for g in BARRE]
    fo=[b('Form',t,([i('ScoreCivilian',1)] if t==SCI else [i('Guard',1)] if t==SOL else [])) for t in TENUES]
    fo+=[b('Form',f,([('DecamouflageTimeCoeff',[(1,vitesse(v))])] if vitesse(v) else [])+([i('ScoreCivilian',1)] if v[0] in(SCI,'Woman') else [i('Guard',1)] if v[0]==SOL else [])) for f,v in sorted(F.items()) if f not in TENUES]
    re=[]; r=lambda f,t,z,x:re.append(b('Reaction','',[s('ActorForm',f),s('PlayerForm',t),s('PlayerZone',z),s('Reaction',x)]))
    for f,(base,d,a,g) in sorted(F.items()):
        arme=base in(SOL,OFF)
        for t in TENUES:
            if g and t in BARRE[g][2]: r(f,t,'stop_'+g,'StopMove')
            r(f,t,'#lockpick','Interrupt' if arme else 'Decamouflage')
            n,x=vues(d,a); assert set(n)<=set(x)   # aucun cas ou l'alarme rend moins mefiant dans Project Y
            if t in n: r(f,t,'global','Decamouflage')
            if a and t in x: r(f,t,'alarm','Decamouflage')
    d=shv2.octets(b('root','',(),[b('Zones','',(),Z),b('Forms','',(),fo),b('Reactions','',(),re)])); open(S+'/zones.shadvs','wb').write(d); assert shv2.octets(shv2.lire(S+'/zones.shadvs'))==d
    assert len(fo)<=32; print('formes',len(fo),'reactions',len(re),collections.Counter(x['p'][3][1][0][1] for x in re))
def main(e,s,S):
    d=open(e,'rb').read(); res=d[:8]; F={}
    for t,p,m in blocs(d):
        c=d[p+8:p+8+m]
        if t==b'YTNE': c=personnages(c,F)
        if t==b'RGRT': c=zones_trg(c)
        if t==b'PYAW': c=points_tir(c)
        if t==b'PGAT': c=tournee(c)
        res+=t+P('<I',len(c))+c
    res+=d[p+8+m:]; open(s,'wb').write(res); print(len(d),'->',len(res)); print(collections.Counter(F)); fichier(F,S)
if __name__=='__main__': main(*sys.argv[1:4])
