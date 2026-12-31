import sys; sys.path.insert(0,'/tmp/pers')
from costume import *
A='/tmp/pers/persos/ag/'; M='/tmp/pers/persos/mot/'
Y='Players\\ProjectY\\'
def mat(nom,dif,nrm,gloss,force):
    f=lambda x:P('<f',x); s=lambda x:(0,x.encode())
    a=[(b'shaderFX',[s('BumpSpec')]),(b'SpecularGloss',[(1,f(gloss))]),(b'SpecularStrength',[(1,f(force))]),(b'texture',[s('Diffuse'),s(Y+dif)])]
    if nrm: a.append((b'texture',[s('Normalmap'),s(Y+nrm)]))
    else: a[0]=(b'shaderFX',[s('DefaultSpecular')])
    return [b'material',nom.encode(),a,[]]
def corps_ag(src,sk,cible,noms_mat,peaux,accroche,caches,skl_ag,rapport=True):
    d=open(M+src,'rb').read(); a=open(A+skl_ag,'rb').read(); NM,WM,PM,JM,RM=conj(sk)
    nd=[lire_mesh(x) for t,x in noeuds(d) if t==b'MESH']; body=[m for m in nd if 'B' in m][0]; acc=[m for m in nd if 'B' not in m]
    V,N,T,B,w=deplace(body['V'],body['N'],body['T'],body['B'],body['w'],sk); T=np.concatenate([T,body['T'][:,3:]],1)
    dy=-0.02-V[:,1].min(); res=[]; info=dict(V=V,F=[],mat=[],uv=body['uv'],B=B,w=w)
    # tete : objets accroches (casque, casquette, calot)
    hm,ha=JM['bone Head'],JA['hgbip_Head']; Rm,Ra=RM['bone Head'],RA['hgbip_Head']; extra=[]
    for m in acc:
        nm=accroche; q=m['tr'][6:]; Rl=R(q); ml=m['V']*np.array(m['tr'][3:6])@Rl.T+np.array(m['tr'][:3]); Vw=ml@Rm.T+hm; dep=transfo(sk)[3]['bone Head'][3]; Vl=(Vw+dep-ha)@Ra; f=lambda x:x@Rl.T@Rm.T@Ra
        TT=np.concatenate([f(m['T'][:,:3]),m['T'][:,3:]],1); extra.append((nm,Vl,f(m['N']),TT,m,Vw+dep))
    out=b'SMF1\0\0\0\0'+P('<4I',203,len(noms_mat),0,0)[:12]+a[20:24]
    out=a[:24]; sh=b''.join(P('<I',len(n))+n.encode() for n in noms_mat); out+=bloc(b'SHDR',sh)
    allv=np.concatenate([V]+[e[5] for e in extra]); out+=bloc(b'BBOX',P('<6f',*allv.min(0),*allv.max(0)))
    ob=len(out); out+=b'BLOD\0\0\0\0'; nn=0
    for nm,Vl,Nl,Tl,m,_ in extra: out+=maillage(len(out),nm,'hgBody:hgbip_Head',Vl,Nl,Tl,m['uv'],m['F'],m['G']); nn+=1
    for nm in caches: # noms attendus par la fiche du personnage : triangle invisible dans la tete
        z=np.zeros((3,3)); z[1,0]=z[2,1]=1e-4; out+=maillage(len(out),nm,'hgBody:hgbip_Head',z,np.tile([0,1,0],(3,1)),np.tile([1,0,0,1],(3,1)),np.zeros((3,2)),np.array([[0,1,2]]),[(0,3,1,0,0,0)]); nn+=1
    for t,x in noeuds(a):
        if t==b'HLPR': out+=x; nn+=1
    G=[]; k=0
    for g in body['G']: c=V[k:k+g[1]].mean(0); G.append((*g[:3],*c)); k+=g[1]
    out+=maillage(len(out),'hgBody','',V,N,T,body['uv'],body['F'],G,b'players\\animation\\gsoldier.skl',B,w); nn+=1
    out=out[:ob+4]+P('<I',len(out)-ob-8)+out[ob+8:]
    # collision (membres touches par les balles) : celle du modele d'Alekhine
    i=a.index(b'BLOD'); i=i+8+u(a,i+4); out+=a[i:u(a,4)+8]
    fin=len(out); out=out[:4]+P('<I',fin-8)+P('<4I',203,len(noms_mat),nn,0)+out[24:]
    r=[b'root',b'',[],[[b'skin',str(i).encode(),[],[mat(n,*x) for n,x in zip(noms_mat,p)]] for i,p in enumerate(peaux)]]
    s=sdvs_ecrire(257,r); pad=(-(fin+12))&3; out+=b'SDVS'+P('<II',4+pad+len(s),pad)+b'\0'*pad+s
    open('/tmp/pers/sortie/'+cible,'wb').write(out); open('/tmp/pers/sortie/'+cible.rsplit('.',1)[0]+'.smf.skins','wb').write(b'SDVS'+s)
    print(cible,len(out),'noeuds',nn,'pieds',V[:,1].min().round(2),'haut',allv[:,1].max().round(2),'os',len(set(B[w>0].tolist())))
    return body,extra,V,B,w
import os; os.makedirs('/tmp/pers/sortie',exist_ok=True)
S=lambda b,h,nb,nh:0
C={}
C['soldat']=corps_ag('AmericanSoldier.SMF','mot','pySoldier.SMF',['american_helmet','body_american','head_american1'],
 [[('am_helmet_0%d.dds'%i,'am_helmet_0%d_ddn.tga'%i,40,.2),('american_body%s.dds'%('' if i==1 else '_02'),'american_body_ddn.tga',10,.01),('american_head_0%d.dds'%i,'american_head_0%d_ddn.tga'%i,20,.01)] for i in(1,2)],'hgRangerUS_cap',[],'hgRangerUS.SMF')
C['officier']=corps_ag('american_officer.smf','mot','pyOfficer.SMF',['americanofficer_body','americanofficer_hat','americanofficer_head'],
 [[('american_officer_body.dds','american_officer_body_ddn.bmp',10,.01),('american_officer_hat.dds','americanofficer_hat_ddn.bmp',20,.05),('american_officer_head.dds','american_officer_head_ddn.bmp',20,.01)]],'hgMajor_cap',[],'hgMajor.SMF')
cap=('doctor_cap.dds','doctor_cap_ddn.bmp',10,.01)
C['scientifique']=corps_ag('scientist.SMF','mot','pyScientist.SMF',['scientist_body','scientist_cap','scientist_head'],
 [[(b,n,10,.01),cap,(h,hn,20,.01)] for b,n,h,hn in (('scientist_body.dds','scientist_body_ddn.tga','scientist_head.dds','scientist_head_ddn.tga'),('doctor_body.dds','scientist_body_ddn.tga','doctor_head.dds','doctor_head_ddn.bmp'),('scientist_body.dds','scientist_body_ddn.tga','doctor2_head.dds','doctor2_head_ddn.bmp'),('doctor2_body.dds','scientist_body_ddn.tga','doctor3_head.dds','doctor3_head_ddn.bmp'),('doctor4_body_russian.dds','doctor4_body_russian_ddn.bmp','doctor4_head.dds','doctor4_head_ddn.bmp'))],'hgScientist_glasses',[],'hgScientist.SMF')
C['femme']=corps_ag('madam.SMF','motf','pyMadam.SMF',['madamY_body','madamY_head'],[[('madam_body.dds','madam_body_ddn.bmp',10,.01),('madam_head.dds','madam_head_ddn.bmp',20,.01)]],'',['hgLieutenantFemale_hair','hgLieutenantFemale_cap'],'hgLieutenantFemale.SMF')
