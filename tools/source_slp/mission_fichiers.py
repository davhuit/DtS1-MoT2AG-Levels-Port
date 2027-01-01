"""Fabrique dans ..\\mission\\ProjectY : ProjectY.lua (bloc MISSION), missiontext, map, briefing .shadvs, map_floor00.svm, smoke.sef
python3 mission_fichiers.py <Alekhine's Gun> <Moment of Truth>"""
import sys,os,json,struct,re
import shv2
AG,MT=sys.argv[1:3]; N=AG+'/Levels/ProjectY/'; O=MT+'/Levels/ProjectY/'; S='../mission/ProjectY/'
P=struct.pack
def txt(f):
    t=open(O+f,encoding='cp1251').read(); t=re.sub(r'\s*\n\s*',' ',t); t=t.replace('<tab>','   ').replace('<br>','\n'); t=re.sub(r'<[^>]*>','',t); return '\n'.join(l.rstrip() for l in t.strip('\n ').split('\n')).replace('\n ','\n')
def plie(t,n=58):   # ShortDesc : lignes courtes coupees a la main, comme les officiels
    o=[]; l='  '
    for m in t.split():
        if len(l)+len(m)+1>n: o.append(l); l=''
        l+=(' ' if l else '')+m
    return '\\n'.join(o+[l])+'\\n'
nl=lambda t:'   '+t.strip().replace('\n','\\n')
T={'PLCN':'LOS ALAMOS LABORATORY','PLCD':'12/6/1944','MSPY':'PROJECT Y','MP00':'BASEMENT','MP01':'GROUND FLOOR','MP02':'1ST FLOOR','MP03':'2ND FLOOR',
'TSK1':'COPY THE DRAWINGS','TS1S':plie(txt('foto_task.txt')),'TS1L':nl(txt('brief_vch.txt').replace('Berkeley Lab. The Chief','Berkeley Lab.\n   The Chief')),
'TSK2':'GET THE LABORATORY DOCUMENTS','TS2S':plie(txt('docs1_task.txt')),'TS2L':nl(txt('docs1_task.txt')),
'TSK3':"GET THE COLONEL'S DOCUMENTS",'TS3S':plie(txt('docs2_task.txt')),'TS3L':nl(txt('docs2_task.txt')),
'TSK4':'LEAVE THE BUILDING','TS4S':plie(txt('leave_task.txt')),'TS4L':nl(txt('leave_task.txt')),
'PHOT':'TAKE A PHOTO','DOCS':'GET DOCUMENTS','SMKS':'FAKE A FAILURE','CRAL':'ALARM SIGNAL','CLLA':'CALL OFFICER',
'KLAB':'KEY TO THE SAFE IN THE LABORATORY','KKAB':"KEY TO THE SAFE IN THE COLONEL'S OFFICE",
'FMAD':'The drawing has been photographed','PHLP':'LB / RB: adjust the focus until the circle is no longer red. Then A: take the photo.','NKEY':'You have no key to unlock the safe.',
'FCOL':'Colonel Scott Baker has been killed','FPRO':'Professor Charles Brown has been killed',
'KILS':'You have killed too many soldiers.','KILC':'You have killed too many scientists.','KILO':'You have killed too many officers.','KILN':'more left before the guards discover it and raise alarm.',
'ALRM':'The alarm has been raised. Guards are on high alert.','ALTM':'left before all exits from the building are locked','ALTS':'seconds left','ALFA':'All exits from the building have been blocked','ALFI':'Guards are standing down.',
'STP1':"Scientists don't have access to this part of the building.",'STP2':'Only officers are allowed to enter this part of the building.','STP3':'Only scientists and officers are allowed to enter the laboratory.','STP4':'Only officers are allowed to inspect the cyclotron.','STP5':'You are not allowed to pass here.'}
b=lambda n,t='',p=(),s=():{'n':n,'t':t,'p':list(p),'s':list(s)}
s=lambda k,v:(k,[(0,v)]); f=lambda k,*v:(k,[(1,float(x)) for x in v]); i=lambda k,v:(k,[(3,v)]); o=lambda k,v=1:(k,[(4,v)])
def ecrit(nom,r):
    d=shv2.octets(r); open(S+nom,'wb').write(d); assert shv2.octets(shv2.lire(S+nom))==d; print(nom,len(d))
# --- traductions : ..\\..\\Traductions\\ProjectY_textes.txt (repliques S001... : US et FR ; mission : FR). Les autres langues restent en anglais.
def coupe(t):   # deux lignes equilibrees, de preference apres une ponctuation ; une seule si c'est court
    if '\\n' in t: return t.replace('\\n','\n')
    if len(t)<=46: return t
    def cout(z):
        g,d=t[:z],t[z+1:]; c=max(len(g),len(d))-len(t)/2
        return c-(14 if g[-1] in '.!?' else 9 if g[-1] in ',;:' else 0)
    C=[z for z,x in enumerate(t) if x==' ' and t[z+1] not in '?!;:' and min(z,len(t)-z-1)>=12]
    return t[:min(C,key=cout)]+'\n'+t[min(C,key=cout)+1:]
# langue du fichier -> prefixe du jeu, page de codes
LG={'FR':('FR_','cp1252'),'DE':('GE_','cp1252'),'IT':('IT_','cp1252'),'ES':('SP_','cp1252'),'PO':('PT_','cp1252'),'RU':('RU_','cp1251')}
TR={k:{} for k in('US',)+tuple(LG)}; cur=None
for l in open('../../Traductions/ProjectY_textes.txt',encoding='utf-8-sig').read().splitlines():
    m=re.match(r'\[(\w{4})\]$',l.strip())
    if m: cur=m.group(1)
    elif l[:2] in TR and l[2:3]==':': TR[l[:2]][cur]=l[3:].strip()
US=TR['US']; CODE={v.replace('\\n',' '):k for k,v in US.items()}
MSG=('FMAD','PHLP','NKEY','ALRM','ALFI','STP1','STP2','STP3','STP4','STP5')   # affiches comme les sous-titres
E1=dict(T); E1.update((k,coupe(v)) for k,v in US.items()); E1.update((k,coupe(T[k])) for k in MSG)
ecrit('missiontext.shadvs',b('root','',[s(k,v) for k,v in E1.items()]))
for g,(pre,cp) in LG.items():   # texte absent = anglais
    F1=dict(E1)
    for k,v in TR[g].items():
        if k in US or k in MSG: F1[k]=coupe(v)
        elif k in('TS1S','TS2S','TS3S','TS4S'):
            F1[k]=plie(v)
            if k!='TS1S': F1[k[:3]+'L']=nl(v)
        elif k=='TS1L': F1[k]=nl(v)
        else: assert k in T,k; F1[k]=v
    assert set(F1)==set(E1); print(g,'textes traduits',len(TR[g]),'sur',len(E1)); ecrit(pre+'missiontext.shadvs',b('root','',[s(k,v.encode(cp).decode('cp1251')) for k,v in F1.items()]))
# photographie : pas d'appareil a choisir dans AG, il fait partie de l'action
ecrit('briefing.shadvs',b('root','',[i('EquipmentProductionDate',1945)]+[s('EquipItem',x) for x in('KnifeNR43','HiStandart','Chloroform')]))
def hall(x,z): return -442<x<-39 and -44<z<258   # salle du cyclotron : une seule page (sous-sol), passerelles comprises
def etage(p):   # position d'une marque -> page
    x,y,z=p
    return 0 if hall(x,z) or y<-15 else 1 if y<15 else 2 if y<50 else 3
def marque(nom,pos,lien=None,**k):
    et=etage(pos); p=[f('Position',*pos),i('Floors',et),]
    if nom in('SEF1','SEF2','LEAV'): p.append(o('LinkTask'))
    elif lien: p+=[o('LinkTask'),s('LinkId',lien)]
    return b('mark',nom,p+[o('ShowOnCompass'),i('CompassFloor',et)])
import sh1
M=[]
for x in [x for x in sh1.lire(O+'map.shadvs')[0]['s'] if x['n']=='marks'][0]['s']:
    d=dict(x['p']); n=x['t']
    if n=='LEVV': continue   # dans AG la marque LEAV suffit
    M.append(marque(n,[v for _,v in d['pos']],d['LinkTask'][0][1] if 'LinkTask' in d else None))
# zones cliquables (x0,z0,x1,z1) -> page : les escaliers, et la porte de la salle du cyclotron
E01=(148,-687,184,-639); E12=[(-157,-549,-122,-497),(-16,-479,36,-460)]; E23=[(-51,-242,-1,-206),(-96,-325,-45,-289),(-106,-81,-53,-46)]
SAUTS={0:[(E01,1),((-158,-43,-131,-25),2)],1:[(E01,0)]+[(r,2) for r in E12],2:[(r,1) for r in E12]+[(r,3) for r in E23]+[((-441,-43,-40,257),0)],3:[(r,2) for r in E23]}
ecrit('map.shadvs',b('root','',[s('placeName','$PLCN'),s('placeDate','$PLCD'),s('missionName','$MSPY')],[
 *[b('floor',str(z),[s('vmap','Levels\\ProjectY\\map_floor0%d.svm'%z),f('DefaultZoom',.97),f('MinZoom',(.79,.69,.78,.78)[z]),s('Desc','$MP0%d'%z)],[b('JumpZones','',[('zone',[(1,float(c)) for c in r]+[(3,v)]) for r,v in SAUTS[z]])]) for z in range(4)],
 b('Tasks','',(),[b('Task',k,[s('LongDesc','$TS%dL'%z),s('ShortDesc','$TS%dS'%z)]+([s('ShowOnBriefing','TSK%d'%z)] if z<4 else [])) for z,k in enumerate(('FOTO','SEF1','SEF2','LEAV'),1)]),
 b('Marks','',(),M)]))
# --- carte vectorielle 0x100 -> 0x101
d=open(O+'floor01.map','rb').read(); n=struct.unpack_from('<I',d,8)[0]; q=12+12*n; k=struct.unpack_from('<I',d,q)[0]; q2=q+4+2*k; g=struct.unpack_from('<I',d,q2)[0]; p=q2+4; G=[]; fv=fi=0
for _ in range(g):
    fl,a,nv,ii,nt=struct.unpack_from('<5I',d,p)
    if not(a==fv and ii==fi): p+=12; a,nv,ii,nt=struct.unpack_from('<4I',d,p+4); assert a==fv and ii==fi   # escaliers : fleche de 12 octets apres les drapeaux
    G.append((fl,a,nv,ii,nt,d[p+20:p+44])); p+=44; fv+=nv; fi+=3*nt
assert p==len(d) and fv==n and fi==k
st={}
def style(fl,mm):
    x0,_,z0,x1,_,z1=struct.unpack('<6f',mm); w,h=x1-x0,z1-z0
    if min(w,h)<5 and max(w,h)<14: return 0x000e0600   # porte
    if fl&0x40 or fl&3: return 0x020e0400               # escalier
    return 0x030e0600                                   # piece
VT=[struct.unpack_from('<3f',d,12+12*z) for z in range(n)]; IX=struct.unpack_from('<%dH'%k,d,q+4); V2=[]; I2=[]; G2=b''
def sens(a,b,c): return (b[0]-a[0])*(c[2]-a[2])-(b[2]-a[2])*(c[0]-a[0])
def contour(T):   # bord de la forme : aretes vues une seule fois, mises bout a bout
    E=[(t[j],t[(j+1)%3]) for t in T for j in range(3)]; B={}
    for x,y in E:
        if (y,x) not in E:
            if x in B: return None
            B[x]=y
    r=[next(iter(B))]
    while B.get(r[-1]) not in (None,r[0]) and len(r)<=len(B): r.append(B[r[-1]])
    return r if len(r)==len(B) else None
def pages(mm):
    x0,y0,z0,x1,y1,z1=struct.unpack('<6f',mm); x,z=(x0+x1)/2,(z0+z1)/2; R=set()
    if (x1<-39 and x0<-40 and z0>-44) or (x1<-200 and z1<-780): R={0}   # salle du cyclotron ; escalier du hall ouest
    else:
        for y in (y0,y1): R.add(0 if y<-20 else 1 if y<15 else 2 if y<50 else 3)
    for r,(u0,u1) in [(E01,(0,1))]+[(r,(1,2)) for r in E12]+[(r,(2,3)) for r in E23]:   # cages d'escalier : sur les deux pages
        if x0<(r[0]+r[2])/2<x1 and z0<(r[1]+r[3])/2<z1 and max(x1-x0,z1-z0)<110: R|={u0,u1}
    if (x1-x0)>390: R.add(2)   # la salle du cyclotron se voit aussi au 1er (on y entre par la)
    return R
PG={z:[] for z in range(4)}
for g0 in G:
    for z in pages(g0[5]): PG[z].append(g0)
for num,L0 in PG.items():
    V2=[]; I2=[]; G2=b''
    for fl,a,nv,ii,nt,mm in L0:
        c=style(fl,mm); st[c]=st.get(c,0)+1; v=VT[a:a+nv]; T=[IX[ii+3*z:ii+3*z+3] for z in range(nt)]
        # Alekhine ne dessine que les triangles tournes dans le sens negatif (tous les .svm officiels)
        T=[(x,y,w) if sens(v[x],v[y],v[w])<=0 else (x,w,y) for x,y,w in T]; r=contour(T)
        if r is None: r=list(range(nv))   # passerelles repliees : ordre d'origine
        r=r[::-1]; ordre=r+[z for z in range(nv) if z not in r]; w={o:z for z,o in enumerate(ordre)}   # bord d'abord, puis le point central s'il y en a un
        if len(r)<nv: c|=1
        G2+=P('<4I2H',c,len(r),len(V2),len(I2),nv,nt)+mm; V2+=[v[z] for z in ordre]; I2+=[w[z] for x in T for z in x]
    open(S+'map_floor0%d.svm'%num,'wb').write(b'PAMS'+P('<2I',0x101,len(V2))+b''.join(P('<3f',*x) for x in V2)+P('<I',len(I2))+P('<%dH'%len(I2),*I2)+P('<I',len(L0))+G2); print('page',num,len(L0),'formes')
import sef_mot2ag; F=bytearray(sef_mot2ag.convertit(open(O+'smoke.sef','rb').read())); assert F[0x3c:0x40]==bytes(4); F[0x3c]=1; open(S+'smoke.sef','wb').write(F)   # en boucle, comme tube_smoke : c'est le script qui l'eteint
# --- script
L=open(N+'ProjectY.lua',newline='').read(); crlf='\r\n' in L; L=L.replace('\r\n','\n'); L=re.sub(r'-- <MISSION>.*?-- </MISSION>\n+','',L,flags=re.S)
V=json.load(open('mission_photos.json')); m=open('mission.lua').read().replace('--PHOTOS--','\n'.join('\t{ '+', '.join('%.4f'%c for c in V[str(z)]['oeil']+V[str(z)]['dir'])+' },' for z in(1,2,3,4)))
i=L.find("-- Bouton d'alarme enfonce")
if i>=0: L=L[:i]+L[L.index('end\n\n',L.index('function Level.OnFinishAlert',i))+5:]   # maintenant dans mission.lua
for nom in('OnStopMove','OnAddMissionTask','OnCompleteMissionTask','OnTestActionTrigger','OnInventoryChanged'): L=re.sub(r'function Level\.%s\([^)]*\)\n(\treturn true;\n)?end\n+'%nom,'',L)
def rem(a,b):
    global L
    if b in L: return
    assert L.count(a)==1,(L.count(a),a); L=L.replace(a,b)
rem("\tLevel.OnFinishLoad();\nend\n\nfunction Level.OnFinishLoad()","\tLevel.DebutMission();\n\tLevel.OnFinishLoad();\nend\n\nfunction Level.OnFinishLoad()")
rem("\tLevel.OnFinishLoad_Common();\n\tLevel.LireRepliques( true );","\tLevel.OnFinishLoad_Common();\n\tLevel.CoffresMission();\n\tLevel.LireRepliques( true );")
rem("\t\t\tActor.PutWeapon( player, Actor.WEAPON_SLOT_PISTOL, pistol );\n","""\t\t\tActor.PutWeapon( player, Actor.WEAPON_SLOT_PISTOL, pistol );
\t\t\t-- equipement conseille par MoT : couteau et chloroforme
\t\t\tActor.PutWeapon( player, Actor.WEAPON_SLOT_KNIFE, Level.CreateItem( "KnifeNR43", "Weapon" ) );
\t\t\tActor.PutWeapon( player, Actor.WEAPON_SLOT_CHLOROFORM, Level.CreateItem( "Chloroform", "Weapon" ) );
""")
L=L.replace("\tStream.WriteInt(2);\n\tLevel.SauverMission();","\tStream.WriteInt(1);\n\tLevel.SauverMission();").replace("\t\tLevel.ChargerMission( version );\n","\t\tLevel.ChargerMission();\n")
rem("\tStream.WriteInt(0);\n\tLevel.OnSave_Common();","\tStream.WriteInt(1);\n\tLevel.SauverMission();\n\tLevel.OnSave_Common();")
rem("\tlocal version = Stream.ReadInt();\n\tLevel.OnLoad_Common();","\tlocal version = Stream.ReadInt();\n\tif ( version > 0 ) then\n\t\tLevel.ChargerMission();\n\telse\n\t\tLevel.EtatMission();\n\tend;\n\tLevel.OnLoad_Common();")
L=L.replace("\tStream.WriteInt(1);\n\tLevel.SauverMission();","\tStream.WriteInt(2);\n\tLevel.SauverMission();").replace("Level.ChargerMission();\n","Level.ChargerMission( version );\n")
rem("-- <SOUS-TITRES>",m.strip('\n')+'\n\n-- <SOUS-TITRES>') if '-- <MISSION>' not in L else None
# repliques : le script ne garde que le code, le moteur donne le texte de la langue du jeu
L=re.sub(r'(Level\.ST\( "[^"]+", [\d.]+, ")([^"]*)(" \);)',lambda m:m[1]+(m[2] if m[2] in US else CODE[m[2]])+m[3],L)
rem("\tif ( texte == nil ) then\n\t\treturn;\n\tend;\n\tlocal p = AI.GetPosition( npc );","\tif ( texte == nil ) then\n\t\treturn;\n\tend;\n\ttexte = Level.GetMissionText( texte );\n\tlocal p = AI.GetPosition( npc );")
L=L.replace(" : niveau de test, sans mission."," : mission complete (source_slp/mission.lua).")
open(S+'ProjectY.lua','w',newline='').write(L.replace('\n','\r\n') if crlf else L); print('lua',len(L),crlf)
