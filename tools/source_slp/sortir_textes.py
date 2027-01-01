"""Ecrit Traductions\\briefing_7langues.txt : textes de mission a traduire (US et FR remplis, les autres vides)."""
import sys,os,re; import shv2
M='../mission/ProjectY/'; D='../../Traductions/'
A,F=[{k:v[0][1].encode('cp1251').decode('cp1252') for k,v in shv2.lire(M+p+'missiontext.shadvs')['p']} for p in('','FR_')]
plat=lambda t:re.sub(r'\s+',' ',t.replace('\\n',' ')).strip()
G=[('TITRES (en majuscules, courts : 28 lettres au plus)',[('PLCN','nom du lieu'),('PLCD','date, au format de la langue'),('MSPY','nom de la mission'),('TSK1','objectif 1'),('TSK2','objectif 2'),('TSK3','objectif 3'),('TSK4','objectif 4')]),
('ETAGES DE LA CARTE (en majuscules)',[('MP00','sous-sol'),('MP01','rez-de-chaussee'),('MP02','1er etage au-dessus du rez-de-chaussee (US "1ST FLOOR" ici)'),('MP03','2e etage au-dessus du rez-de-chaussee')]),
('BRIEFING ET OBJECTIFS',[('TS1L','message radio du briefing ; \\n = retour a la ligne, a garder'),('TS1S','objectif 1, en detail'),('TS2S','objectif 2, en detail'),('TS3S','objectif 3, en detail'),('TS4S','objectif 4, en detail')]),
('ACTIONS ET OBJETS (en majuscules, courts)',[('PHOT','action'),('DOCS','action'),('SMKS','action : saboter un appareil pour detourner l\'attention'),('CRAL','action : lancer un signal de panne'),('CLLA','action : appeler l\'officier'),('KLAB','objet'),('KKAB','objet')]),
('MESSAGES',[('FMAD',''),('PHLP','LB, RB et A = boutons de la manette, ne pas les traduire'),('NKEY',''),('FCOL','mission perdue'),('FPRO','mission perdue'),('STP1','dit par un garde'),('STP2','dit par un garde'),('STP3','dit par un garde'),('STP4','dit par un garde'),('STP5','dit par un garde'),('ALRM',''),('ALFA','mission perdue'),('ALFI','')]),
('MORCEAUX DE PHRASES (le jeu met un nombre avec ; garder l\'ordre)',[('KILS','debut'),('KILC','debut'),('KILO','debut'),('KILN','suite des trois precedents : "You have killed too many soldiers. 3 more left before..." (encore 3 morts et l\'alarme sonne)'),('ALTM','apres un temps : "02:30 left before..."'),('ALTS','apres un nombre : "10 seconds left"')])]
o=['TEXTES DE MISSION DE PROJECT Y A TRADUIRE','','Meme principe que transcription.txt : ecrire apres DE, IT, ES, PO, RU. Ne pas toucher aux codes entre crochets.','Le FR est une premiere version de Claude, a corriger si besoin.','']; n=0
for t,L in G:
    o+=['=== '+t+' ===','']
    for k,c in L:
        nl=k=='TS1L'; f=(lambda x:x.strip()) if nl else plat; n+=1
        o+=['[%s]'%k+('   ('+c+')' if c else ''),'   US : '+f(A[k]),'   FR : '+f(F[k])]+['   %s : '%x for x in('DE','IT','ES','PO','RU')]+['']
reste=[k for k in A if not re.match(r'S\d{3}$',k) and k not in[k for _,L in G for k,_ in L] and k not in('TS2L','TS3L','TS4L')]; assert not reste,reste
p=D+'briefing_7langues.txt'; assert not os.path.exists(p); open(p,'w',encoding='utf-8-sig',newline='').write('\r\n'.join(o)); print(n,'textes')
