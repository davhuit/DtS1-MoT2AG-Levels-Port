"""Personnages de MoT (bloc YTNE du .SWD) -> bloc ENTY du .slp, SANS routine : places et tournes comme dans MoT, chacun tient sa pose.
python3 pnj.py entree.slp sortie.slp   (modeles de fiches : Level11_LivingTwice.slp)"""
import struct,sys
from y2 import blocs
import pnj_lire as L, pnj_mot
P=struct.pack; S=lambda s:P('<H',len(s.encode('latin1'))+1)+s.encode('latin1')+b'\0'
def ecr(h,R):
    o=b'PTf\0'+P('<II',h,len(R))
    for t,g,fl,nom,v in R:
        o+=P('<III',t,g,fl)+S(nom)
        o+=P('<f',v) if t==1 else P('<i',v) if t in(0,2,3,8) else S(v[0])+P('<I',v[1]) if t==11 else P('<3f',*v) if t in(5,6) else S(v)
    return o
def fiche(r):
    o=P('<IIB',r['typ'],r['v'],r['b0'])+S(r['nom'])+P('<I',r['ptr'])
    if r['v']&0x4000: o+=S(r['calque'])
    o+=P('<I',r['uid'])+r['x']+P('<3f3f4f',*r['pos'],*r['scl'],*r['q'])+P('<I',r['z'])+r['tag'][::-1]+S(r['mod'])+S(r['cls'])+ecr(r['h'],r['props'])
    if r['typ']: o+=P('<I',r['jh'])+S(r['job'])
    if r['jp'] is not None: o+=ecr(r['jph'],r['jp'])
    return o
def officiels(f):
    b=open(f,'rb').read(); p=4; R=[]
    for _ in range(L.u(b,0)):
        try: r,p=L.ent(b,p)
        except Exception: break
        R.append(r)
    return R
# packs d'armes de MoT ; Alekhine n'a ni Garand ni carabine M1 : Thompson a la place
PACKS=[('Machingunner','ThompsonM1',45,'',0),('Rifle','ThompsonM1',45,'',0),('M1Carbine','ThompsonM1',45,'',0),('Officer','',0,'Colt',16)]
def packs(L_): return P('<III',0x102,len(L_),16)+b''.join(S(n)+S(a)+P('<I',x)+S(b)+P('<I',y)+S('')*18 for n,a,x,b,y in L_)
DEBOUT={'Soldier':['Custom_HandsBack','Custom_Guard2','Custom_HandSide'],'Scientis':['Custom_HandSide','Custom_CrossedHands','Custom_HandsBack'],'Officer':['Custom_HandsBack','Custom_HandSide'],'Madam':['Custom_HandSide','Custom_HandsBack']}
POSE={'Relaxed_Idle_Guard':'Custom_Guard2','Relaxed_Idle_GuardLook':'Custom_HandsBack','Relaxed_Act1':'Custom_HandSide'}
def main(e,s):
    O=officiels('enty_Level11.bin')+officiels('enty_Level02.bin')
    ok=sum(fiche(r)==r['raw'] for r in O); print('fiches officielles reecrites a l identique :',ok,'/',len(O)); assert all(fiche(r)==r['raw'] for r in O if r['cls']!='Actor\\Player')
    un=lambda c,m=None:[r for r in O if r['cls']=='Actor\\'+c and (m is None or r['job']==m)][0]
    job=un('Ranger','AI_JOB_CUSTOM_ANIMATION')
    MOD={'Actor\\AmericanSoldier':un('Ranger'),'Actor\\Scientis1':un('Scientist'),'Actor\\AmericanOfficer':un('MajorUS'),'Actor\\MadamProjectY':un(FEMME)}
    out=[]; n={}; tags=set()
    for r in pnj_mot.mot(open('enty_mot.bin','rb').read()):
        if r['cls'] not in MOD: continue
        t=dict(MOD[r['cls']]); PM={x[3]:x[4] for x in r['props']}; J={x[3]:x[4] for x in r['jp']}
        t['nom']=r['nom']; t['pos']=r['pos']; t['q']=r['q']; t['v']=4; t['x']=bytes.fromhex('0201000007000000'+'00'*12)
        t['ptr']=0x27000000+len(out)*0x300; t['uid']=8000+len(out); t['z']=0
        tg=bytes.fromhex(r['mid'])[16:20]; tg=tg[::-1] ; tg=b'\0\0\0\0' if tg in tags else tg; tags.add(tg); t['tag']=tg
        pr=[]
        for a in t['props']:
            a=list(a)
            if a[3]=='AI_IdleGroup': a[4]=0
            if a[3]=='BlockTakedown': a[4]=0
            # couvre-chefs comme dans MoT (casque, casquette, calot+masque)
            if a[3] in('Hat','Glasses','Cap','Hair'): a[4]=(a[4][0],max([PM[c][1] for c in('Caska','Kepka','Furajka') if PM.get(c)]+[0]) if a[3] in('Hat','Glasses') else 0)
            if a[3]=='EquipmentPack': a[4]=PM['EquipmentPack']; assert a[4]=='' or a[4] in [k[0] for k in PACKS],a[4]
            pr.append(tuple(a))
        t['props']=pr
        k=[k for k in DEBOUT if k in r['cls']][0]; i=n.get(k,0); n[k]=i+1
        an=POSE.get(J.get('Animation name')) or DEBOUT[k][i%len(DEBOUT[k])]
        if J.get('Animation name') in ASSIS:
            z=ASSIS[J['Animation name']]; an=z[0]
            if len(z)>1: asseoir(t,z); print(t['nom'],[round(x,1) for x in r['pos']],'->',[round(x,1) for x in t['pos']],an)
        t['job']=job['job']; t['jh']=job['jh']; t['jph']=job['jph']
        t['jp']=[(a[0],a[1],a[2],a[3],an if a[3]=='Animation name' else a[4]) for a in job['jp']]
        out.append(t); 
    corps=P('<I',len(out))+b''.join(map(fiche,out))
    d=open(e,'rb').read(); res=d[:8]
    of=open('Level11_LivingTwice.slp','rb').read(); of=[of[p+8:p+8+m] for t,p,m in blocs(of) if t==b'KPQE'][0]
    assert packs([('pist','',0,'PM',16),('colt','',0,'Colt',16),('hg','ThompsonM1',45,'',0)])==of; print('packs : ecriture identique a l officiel')
    for t,p,m in blocs(d):
        assert t!=b'KPQE'
        if t==b'LIFP': k=packs(PACKS); res+=b'KPQE'+P('<I',len(k))+k
        assert t!=b'YTNE','deja des personnages'
        if t==b'PGAT': res+=b'YTNE'+P('<I',len(corps))+corps
        res+=d[p:p+8+m]
    res+=d[p+8+m:]
    open(s,'wb').write(res); print(len(out),'personnages',n,len(d),'->',len(res))
    # relecture
    b=corps;q=4
    for x in out: y,q=L.ent(b,q); assert y['nom']==x['nom'] and y['raw']==fiche(x)
    assert q==len(b); print('relecture ok',[r['job'] and [(x[3],x[4]) for x in r['jp']] for r in [job]])
FEMME='LieutenantFemale' # l'infirmiere d'Alekhine peut sortir avec un brassard nazi
# pose MoT -> (pose Alekhine, bassin MoT (x,y,z), lacet MoT, bassin Alekhine, lacet Alekhine) ; mesures lues dans les animations des deux jeux
ASSIS={'Relaxed_Act_Sitting_Idle':('Custom_Sit_Table_Idle : can_fiber=false',(.16,6.16,5.56),-2.5,(-6.0,6.21,-1.91),.5),
 'Act_Sit_ChairElbow':('Custom_Sit_Sofa_Armrest : can_fiber=false',(.29,6.59,-.04),1.5,(-.1,5.96,7.31),-1.4),
 'Act_Ludoed_SitPood':('Custom_Sit_Chair2 : can_fiber=false',(-.18,6.07,3.88),17.6,(.04,5.97,7.16),-2.1),
 'Act_Rasplata_Reading':('Custom_Sit_Table_Read:can_fiber=false',(-.02,7.1,1.64),3.5,(-6.0,6.21,-1.91),-1.9),
 'Act_Hotel_Gillet':('Custom_Bathe_Hands',(-.29,9.63,-.89),-7.3,(-.79,10.01,-3.99),20.5),
 'Act_ProjectY_TuningDevice1':('Custom_AdjustDevice',(-.7,9.45,-.29),5.7,(.21,9.91,-.42),-1.5),'Relaxed_Talk_3':('Custom_Talk_Board1',)}
SOL={'Scientist15':26.0}
def tourne(q,v): # rotation autour de la verticale
    x,y,z,w=q; a=1-2*(y*y+z*z); b=2*(x*z+y*w); return (a*v[0]+b*v[2],v[1],-b*v[0]+a*v[2])
def asseoir(t,A):
    import math
    an,bm,lm,ba,la=A; q=t['q']; P=t['pos']; h=tourne(q,bm); bassin=[P[i]+h[i] for i in range(3)]
    d=math.radians(la-lm)/2; y,w=q[1],q[3]; q2=(0.,y*math.cos(d)+w*math.sin(d),0.,w*math.cos(d)-y*math.sin(d)) # meme face
    g=tourne(q2,ba); sol=SOL.get(t['nom'],P[1]); t['pos']=(bassin[0]-g[0],min(max(bassin[1]-g[1],sol-.2),sol+.2),bassin[2]-g[2]); t['q']=q2
if __name__=='__main__': main(sys.argv[1],sys.argv[2])
