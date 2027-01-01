"""Routines de MoT (roles, ancres, chemins) -> .slp d'Alekhine.
python3 routines.py entree.slp sortie.slp    (enty_mot.bin, ancres_mot.bin, chemins_mot.bin, mot_PYAW.bin et un niveau officiel a cote)
Patrouilles : 5 (TASK_PATROL + bloc AIRA). Personnages a ancres : AnchorQueue ou groupe (AI_IdleGroup = Use Group). Poses : equivalents mesures."""
import struct,sys,math
import pnj,pnj_lire as L,pnj_mot,ancre_mot,ancre_ag,wp_mot,raia
from y2 import blocs
P=struct.pack; S=pnj.S
NF=' : can_fiber=false'
# pose de MoT -> (pose d'Alekhine[, bassin MoT, lacet, bassin AG, lacet]) ; avec les mesures, le personnage est decale pour que le corps tombe au meme endroit
E={'Relaxed_Idle_Guard':('Custom_Guard2',),'Relaxed_Idle_GuardLook':('Custom_HandsBack',),'Relaxed_Act1':('Custom_HandSide',),
 'Relaxed_Talk_Scratch1':('Custom_HeadScratch',),'Relaxed_Talk_Scratch2':('Custom_Chin',),'Relaxed_Talk_Rub':('Custom_Chin',),
 'Relaxed_Talk_1':('Custom_Talk_Board1',),'Relaxed_Talk_3':('Custom_Talk_Board1',),"Relaxed_Talk_Don'tKnow":('Custom_HandChin',),'Relaxed_Talk_Kivok1':('Custom_Yes',),'Relaxed_Talk_Kivok2':('Custom_Yes',),'Relaxed_Idle4':('Custom_HandSide',),
 'Act_Rasplata_Radio':('Custom_TurnRadio',(.19,9.67,-4.23),0,(.04,9.67,0.),0),'Act_ProjectY_WatchDevice':('Custom_AdjustCtron_Think',),
 'Act_ProjectY_TalkDevice1':('Custom_AdjustCtron',),'Act_ProjectY_TalkDevice2':('Custom_HandChin',),'Act_ProjectY_TuningDevice1':('Custom_AdjustDevice',),
 'Act_Madam_Cleaning':('Custom_TableDust',(0,9.8,0),0,(0,9.8,-1.5),0),'Act_Madam_Cleaning2':('Custom_WashWall',),'Act_Madam_Cleaning3':('Custom_WashWall2',),'Act_Madam_Cleaning4':('Custom_Bar_Dust',),
 'Act_Stand_AboutRailing1':('Custom_Rail',(0,9.8,0),0,(0,9.8,-1.8),0),'Act_Stand_AboutWall':('Custom_BackWall',),'Act_Rasplata_Sweep':('Custom_Besom',),
 'Act_Rasplata_Smoking':('Custom_Smoke',),'Act_Stand_Urinate':('Custom_Toilet',),'Act_Stand_Waiter':('Custom_HandChin',),'Act_Look_Up':('Custom_LookAround_Relax',),'Act_Posilka_Cold1':('Custom_HeatHands',),
 'Act_Sit_Chair':('Custom_Sit_Table_Write'+NF,(.21,6.57,-.06),-4.4,(-6.0,6.21,-1.91),-1.9),'Act_Rasplata_Morse':('Custom_Sit_RadioTune'+NF,(3.22,6.57,-3.09),0,(-6.0,6.21,-1.91),0)}
E.update({k:v for k,v in pnj.ASSIS.items() if k not in E})
def rot(q): # 3 premieres lignes de la matrice officielle (colonnes de la rotation)
    x,y,z,w=q; return (1-2*(y*y+z*z),2*(x*y+w*z),2*(x*z-w*y),0.,2*(x*y-w*z),1-2*(x*x+z*z),2*(y*z+w*x),0.,2*(x*z+w*y),2*(y*z-w*x),1-2*(x*x+y*y),0.)
def tete(typ,v,nom,ptr,uid,pos,q,mi,ma):
    return P('<IIB',typ,v,0)+S(nom)+P('<II',ptr,uid)+P('<3f3f4f',*pos,1,1,1,*q)+P('<16f',*rot(q),*pos,1.)+P('<6f',*mi,*ma)
W=None
def sol(p):
    global W
    if W is None: W=wp_mot.lit(open('mot_PYAW.bin','rb').read())[0]
    w=min((w for w in W if abs(w['pos'][1]-p[1])<14),key=lambda w:math.hypot(w['pos'][0]-p[0],w['pos'][2]-p[2])); y=w['pos'][1]-.03
    return y if -.3<p[1]-y<2 else p[1]
HORS=[]
HAUT=3.93   # les ancres officielles sont ~3,9 au-dessus du sol ; posees au sol, le personnage s'enfonce de ~4 u
def demi(q): return (0.,q[3],0.,-q[1])   # demi-tour vertical
PTS={P('<I',r['z'])[::-1].decode('latin1') for r in wp_mot.lit(open('mot_PYAW.bin','rb').read())[0] if r['z']}
def libre(p):
    return any(w['min'][0]<=p[0]<=w['max'][0] and w['min'][2]<=p[2]<=w['max'][2] and w['min'][1]-1<=p[1]<=w['max'][1] for w in W)
def ancre(i,a):
    t={'nom':'','pos':(a['pos'][0],sol(a['pos']),a['pos'][2]),'q':a['q']}; n=a['par'][0].split(':')[0] if a['type']=='CAIR' else 'Relaxed_Talk_Scratch1' # CheckGuardian : un simple regard
    e=E[n]
    if len(e)>1:
        # l'ancre regarde a l'oppose du personnage (les deux jeux) : on tourne d'un demi-tour pour placer le corps, puis on revient
        p0=t['pos']; t['q']=demi(t['q']); pnj.asseoir(t,e); t['q']=demi(t['q']); ok=libre(t['pos']); ok0=libre(p0)
        if not ok and ok0 and 'Sit' not in e[0]:   # trop pres du meuble : on recule jusqu'a la zone libre
            for f in(.75,.5,.25,0):
                c=tuple(a+(b-a)*f for a,b in zip(p0,t['pos']))
                if libre(c): break
            t['pos']=c; ok='recule %g'%f
        HORS.append((a['nom'],e[0],ok0,ok))
    p=(t['pos'][0],t['pos'][1]+HAUT,t['pos'][2]); g=a['groupes'][0] if a['groupes'] else 0
    k=tete(0x101,0x804,a['nom'],0x5B500000+i*0x200,31000+i,p,t['q'],(p[0]-6,p[1]-4,p[2]-6),(p[0]+6,p[1]+5.86,p[2]+6))
    w=a['par'][1] if a['type']=='CAIR' else ''; assert not w or w in PTS,w   # point de secours (TeleportWaypoint), texte a la fin de la fiche
    pr=[(17,0xffffffff,0,'Animation Name',e[0]),(1,0xffffffff,0,'Use time',a['duree']),(2,0xffffffff,0,'Use Group',g)]
    return P('<I',1)+k+b'\xff'*4+a['tag'][::-1]+b'CAIR'[::-1]+pnj.ecr(0x7fc0fce1,pr)+P('<I',len(w)+1)+w.encode()+b'\0',(a['nom'],a['tag'],g,e[0],p)
def chemins():
    b=open('chemins_mot.bin','rb').read(); n=L.u(b,0); pts=[struct.unpack_from('<3f',b,4+12*i) for i in range(n)]; p=4+12*n; R=[]
    for z in range(L.u(b,p)):
        q=p+4+41*z; i,k=struct.unpack_from('<2I',b,q+32); R.append((b[q:q+8].split(b'\0')[0].decode(),pts[i:i+k]))
    return R
def chemin(i,nom,pts):
    mi=[min(c) for c in zip(*pts)]; ma=[max(c) for c in zip(*pts)]; c=[(a+b)/2 for a,b in zip(mi,ma)]; T=[tuple(a-b for a,b in zip(q,c)) for q in pts]; n=len(T)
    lo=[a-b for a,b in zip(mi,c)]; hi=[a-b for a,b in zip(ma,c)]; lo[1]-=1; hi[1]+=1
    o=tete(0x109,0x804,nom,0x5B600000+i*0x1000,31200+i,c,(0,0,0,1),[a+b for a,b in zip(c,lo)],[a+b for a,b in zip(c,hi)])
    o+=P('<I',3)+P('<6f',*hi,*lo)+P('<3f',0,1,0)+P('<I',n)+b''.join(P('<3f',*t) for t in T)
    o+=MODELE[0]+P('<I',n-2)+b''.join(P('<3I3f',0,j,j+1,0,-1,0) for j in range(1,n-1))
    o+=MODELE[1]+P('<3H',n,n,n)
    t=0.; A=b''; B=b''
    for j in range(n):
        A+=P('<f',t)+bytes(20); d=[b-a for a,b in zip(T[j],T[(j+1)%n])]; t+=math.sqrt(sum(x*x for x in d))/20
        g=[b-a for a,b in zip(T[j-1],T[(j+1)%n])]; y=math.atan2(g[0],g[2])-math.pi/2; B+=P('<4f',0,math.sin(y/2),0,math.cos(y/2))+bytes(20)
    return o,A,B
MODELE=None
def modele(f='bloc11_RAIA.bin'):
    """constantes prises sur une patrouille officielle fermee (Path02), et controle : la meme, reecrite, redonne les memes octets hors rotations/triangles"""
    global MODELE
    b=open(f,'rb').read(); i=b.find(b'\x07\x00Path02')-9; r,p=raia.corps(b,i); n=len(r['pts']); z=b[p:p+58+60*n]
    av=p-24*len(r['tri'])-30; MODELE=[b[av:av+26],z[:18],z[24:26],z[26+24*n:26+24*n+8],z[26+24*n+8+36*n-0:]]
    return r,n,z
def un_chemin(i,nom,pts):
    o,A,B=chemin(i,nom,pts); n=len(pts)
    # z = 18 constantes | n,n,n | (reste 2) | n x (temps, 5 zeros) | 1.0, 0 | n x (rotation, 5 zeros) | queue
    return o+MODELE[2]+A+MODELE[3]+B+MODELE[4]
def main(e,s):
    r,n,z=modele(); print('constantes',[m.hex() for m in MODELE]); assert 26+24*n+8+36*n+len(MODELE[4])==len(z)
    d=open(e,'rb').read(); M={r['nom']:r for r in pnj_mot.mot(open('enty_mot.bin','rb').read())}
    O=pnj.officiels('enty_Level11.bin')+pnj.officiels('enty_Level02.bin'); un=lambda j:[r for r in O if r['job']==j][0]
    JP,JA,JC=un('AI_JOB_PATROL'),un('AI_JOB_ANCHORS_IDLE'),un('AI_JOB_CASCADE_ANIMATION')
    AN=[a for a in ancre_mot.ancres(open('ancres_mot.bin','rb').read())[0] if a['type'] in('CAIR','SCTI')]; tags={a['tag'].decode('latin1') for a in AN}; grp={g for a in AN for g in a['groupes']}
    CH=chemins(); print('chemins',[(a,len(b)) for a,b in CH]); noms={a for a,_ in CH}
    res=d[:8]; bil={}
    for t,p,m in blocs(d):
        c=d[p+8:p+8+m]
        assert t!=b'RAIA','deja des chemins'
        if t==b'YTNE':
            n=L.u(c,0); q=4; out=b''
            for _ in range(n):
                r,q=L.ent(c,q); assert pnj.fiche(r)==r['raw']; x=M.get(r['nom'])
                if x and x['job']:
                    J={a[3]:a[4] for a in x['jp']}; PM={a[3]:a[4] for a in x['props']}; g=PM.get('AI_IdleAnchorGroup',0); K=None; V={}
                    Q=[J[k] for k in sorted((k for k in J if k.startswith('AnchorQueue')),key=lambda k:int(k[11:])) if J[k]]
                    if x['job']=='AI_JOB_PATROL': K=JP; V={'Path':J['Path']}; assert J['Path'] in noms
                    elif x['job']=='AI_JOB_CASCADE_ANIMATION': K=JC; V={k:J[k] for k in J if k.startswith('Time')}; V.update({k:E[J[k].split(':')[0]][0] if J[k] else '' for k in J if k.startswith('Animation name')})
                    elif J.get('Can use anchors') and (Q or g in grp) and x['job']!='AI_JOB_IDLE':
                        assert all(a in tags for a in Q),(r['nom'],Q)
                        K=JA; V={k:J[k] for k in('Use anchor interval','Find anchor radius',"Don't repeat anchors",'Restore spawn direction','Return spawn place','Can idle animation','Dont leeve room') if k in J}; V.update({'AnchorQueue%d'%i:(Q[i] if i<len(Q) else '') for i in range(9)})
                    if K:
                        r['job']=K['job']; r['jh']=3; r['jph']=K['jph']; r['jp']=[(a[0],a[1],a[2],a[3],V.get(a[3],a[4])) for a in K['jp']]; r['props']=[(a[0],a[1],a[2],a[3],g if a[3]=='AI_IdleGroup' else a[4]) for a in r['props']]
                        r['pos']=x['pos']; r['q']=x['q']
                    bil.setdefault(r['job'] if K else 'pose fixe (inchange)',[]).append(r['nom'])
                out+=pnj.fiche(r)
            c=P('<I',n)+out
        if t==b'PGAT':
            A=[ancre(i,a) for i,a in enumerate(AN)]; c=P('<I',L.u(c,0)+len(A))+c[4:]+b''.join(a for a,_ in A); 
            for _,i in A: print('  ancre',i[0][8:],i[1],i[2],i[3],[round(v,1) for v in i[4]])
        if t==b'PGAT': print('avant/apres dans une zone libre :',HORS)
        if t==b'PYAW': k=P('<I',len(CH))+b''.join(un_chemin(i,a,b) for i,(a,b) in enumerate(CH)); res+=b'RAIA'+P('<I',len(k))+k
        res+=t+P('<I',len(c))+c
    res+=d[p+8+m:]; open(s,'wb').write(res); print({k:(len(v),v[:5]) for k,v in bil.items()},len(d),'->',len(res))
if __name__=='__main__': main(*sys.argv[1:3])
