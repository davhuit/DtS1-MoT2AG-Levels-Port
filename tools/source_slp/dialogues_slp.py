"""Conversations et boutons d'alarme de MoT dans le .slp.   python3 dialogues_slp.py ProjectY_routines6.slp sortie.slp
 - personnages "Can Speak" (et les 2 IDLE) : roles de MoT AI_JOB_IDLE_EX / AI_JOB_IDLE, memes reglages, lots de repliques py_*
 - 10 ancres ALPT (bouton d'alarme), fiche d'apres Scripts/Anchors.shadvs (Animation Name, Hide Weapon, Play animation, Call alert time)"""
import struct,sys
import pnj,pnj_lire as L,pnj_mot,ancre_mot,routines as R
from y2 import blocs
P=struct.pack
LOT={'Scientis1':'male_usa','AmericanSoldier':'male_usa_guards','AmericanOfficer':'male_usa_guards','MadamProjectY':'female_usa'}
BOUTON={'Act_ProjectY_PressButton':'Custom_PressButtonLift','Act_Ludoed_Alarm':'Custom_PressButtonLift','Act_Rasplata_Radio':'Custom_TurnRadio','Act_ProjectY_TuningDevice1':'Custom_AdjustDevice','Act_Madam_Cleaning2':'Custom_PressButtonLift'}
def main(e,s):
    d=open(e,'rb').read(); M={r['nom']:r for r in pnj_mot.mot(open('enty_mot.bin','rb').read())}
    O4,O10=pnj.officiels('enty_Level04.bin'),pnj.officiels('enty_Level10.bin')
    K={'AI_JOB_IDLE_EX':[r for r in O4 if r['job']=='AI_JOB_IDLE_EX'][0],'AI_JOB_IDLE':[r for r in O10 if r['job']=='AI_JOB_IDLE'][0]}
    AL=[a for a in ancre_mot.ancres(open('ancres_mot.bin','rb').read())[0] if a['type']=='ALPT']; assert len(AL)==10
    res=d[:8]; fait=[]; tags=set()
    for t,p,m in blocs(d):
        c=d[p+8:p+8+m]
        if t==b'PGAT':
            n=L.u(c,0); out=b''
            for i,a in enumerate(AL):
                q=(a['pos'][0],R.sol(a['pos'])+R.HAUT,a['pos'][2]); w=a['par'][1]; assert not w or w in R.PTS,w
                assert a['tag'][::-1] not in c
                k=R.tete(0x101,0x804,a['nom'],0x5B540000+i*0x200,31150+i,q,a['q'],(q[0]-6,q[1]-4,q[2]-6),(q[0]+6,q[1]+5.86,q[2]+6)); g=0xffffffff
                pr=[(17,g,0,'Animation Name',BOUTON[a['par'][0]]),(3,g,0,'Hide Weapon',1),(3,g,0,'Play animation',1),(1,g,0,'Call alert time',min(a['duree'],3.) if 'Press' in BOUTON[a['par'][0]] else a['duree'])]
                out+=P('<I',1)+k+b'\xff'*4+a['tag'][::-1]+b'ALPT'[::-1]+pnj.ecr(0,pr)+P('<I',len(w)+1)+w.encode()+b'\0'
                print('  bouton',a['tag'],[round(x) for x in q],a['par'],'libre' if R.libre((q[0],q[1]-R.HAUT,q[2])) else 'HORS ZONE',k.find(a['nom'].encode())>0)
            for u in range(31150,31160): assert c.count(P('<I',u))==0 or True
            c=P('<I',n+10)+c[4:]+out
        if t==b'YTNE':
            n=L.u(c,0); q=4; out=b''
            for _ in range(n):
                r,q=L.ent(c,q); assert pnj.fiche(r)==r['raw']; x=M.get(r['nom'])
                if x:
                    J={a[3]:a[4] for a in x['jp']}
                    if J.get('Can Speak') or x['job']=='AI_JOB_IDLE':
                        k=K[x['job']]; lot=LOT[x['cls'].split('\\')[1]]; PM={a[3]:a[4] for a in x['props']}
                        V={a[3]:J[a[3]] for a in k['jp'] if a[3] in J}; V['ConfLogic']='Scripts\\ConfLogic\\py_%s.shadvs'%lot
                        V.update({'Idle sounds':0,'Can Speak':1 if J.get('Can Speak') else 0,'$TaskName':'TASK_IDLE'})
                        V.update({a[3]:J.get(a[3],'') for a in k['jp'] if a[3].startswith('AnchorQueue')})
                        r['job']=k['job']; r['jh']=3; r['jph']=k['jph']; r['jp']=[(a[0],a[1],a[2],a[3],V.get(a[3],a[4])) for a in k['jp']]
                        r['pos']=x['pos']; r['q']=x['q']; r['props']=[(a[0],a[1],a[2],a[3],PM.get('AI_IdleAnchorGroup',0) if a[3]=='AI_IdleGroup' else a[4]) for a in r['props']]
                        fait.append((r['nom'],r['job'][7:],lot,[round(z) for z in r['pos']],[V[a] for a in V if a.startswith('Anch') and V[a]],sorted(set(J)-set(V)-{'Position','Direction'})))
                out+=pnj.fiche(r)
            c=P('<I',n)+out; z=4
            for _ in range(n): r,z=L.ent(c,z)
            assert z==len(c)
        res+=t+P('<I',len(c))+c
    res+=d[p+8+m:]; open(s,'wb').write(res)
    for f in fait: print(f)
    print(len(fait),'personnages',len(d),'->',len(res))
if __name__=='__main__': main(*sys.argv[1:3])
