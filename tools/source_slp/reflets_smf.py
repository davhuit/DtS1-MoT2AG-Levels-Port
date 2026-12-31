"""Reflets dans les modeles deja convertis (v203) : dose l'EnvBump (MatConstant 0) et passe les miroirs en EnvBump (+ tangentes).
python3 reflets_smf.py <dossier Alekhine's Gun> <dossier MoT> <dossier de sauvegarde>   (sdvs.py a cote)"""
import sys,os,json,struct,shutil,re
I=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[I,os.path.dirname(I)]
import sdvs, smf202to203 as cv
G,M,SV=sys.argv[1:4]; D=json.load(open(I+'/decor_mot.json')); u=lambda b,p:struct.unpack_from('<I',b,p)[0]
SOL,MUR,MIR=.35,.12,2.2   # sols, reste (murs, plafonds, machines), miroirs ; les images de MoT sont sombres (30 a 60 sur 255)
def dose(at,mir):
    if mir: return MIR
    return SOL if re.search(rb'_pol(?![a-z])|h_floor|_plitka',b' '.join(v for x in at for t,v in x if t==0).lower()) else MUR
def index(r0):
    R={}
    for r,_,fs in os.walk(r0):
        for f in fs: R[os.path.relpath(os.path.join(r,f),r0).lower().replace('/','\\')]=os.path.join(r,f)
    return R
A,B=index(G+'/Models'),index(M+'/Models')
def const(k): return (b'MatConstant',[(3,struct.pack('<I',0))]+[(1,struct.pack('<f',v)) for v in(k,k,k,0)])
def tangentes(d):
    """miroirs : un seul maillage, 4 sommets, pas de TANG -> on l'ajoute apres TCNL"""
    v=d.index(b'VRTS'); n=d.index(b'NRML'); t=d.index(b'TCNL'); nv=u(d,n+4)//12; pad=u(d,v+8)
    P=[struct.unpack_from('<3f',d,v+12+pad+12*i) for i in range(nv)]; N=[struct.unpack_from('<3f',d,n+8+12*i) for i in range(nv)]; T=[struct.unpack_from('<2f',d,t+12+8*i) for i in range(nv)]
    assert u(d,v+4)==4+pad+12*nv and u(d,t+4)==4+8*nv
    f=d.index(b'FACE'); a,b,c=struct.unpack_from('<3H',d,f+8); e1=[P[b][i]-P[a][i] for i in range(3)]; e2=[P[c][i]-P[a][i] for i in range(3)]
    du1,dv1,du2,dv2=T[b][0]-T[a][0],T[b][1]-T[a][1],T[c][0]-T[a][0],T[c][1]-T[a][1]; r=1/(du1*dv2-du2*dv1)
    tg=[(e1[i]*dv2-e2[i]*dv1)*r for i in range(3)]; bt=[(e2[i]*du1-e1[i]*du2)*r for i in range(3)]; l=sum(x*x for x in tg)**.5; tg=[x/l for x in tg]
    n0=N[0]; cr=(n0[1]*tg[2]-n0[2]*tg[1],n0[2]*tg[0]-n0[0]*tg[2],n0[0]*tg[1]-n0[1]*tg[0]); w=1. if sum(x*y for x,y in zip(cr,bt))>0 else -1.
    q=t+8+u(d,t+4); bl=b'TANG'+struct.pack('<I',16*nv)+struct.pack('<4f',*tg,w)*nv; o=bytearray(d[:q]+bl+d[q:])
    for p in (4,d.index(b'BLOD')+4,d.index(b'NODE')+4): struct.pack_into('<I',o,p,u(d,p)+len(bl))
    return bytes(o)
def sauver(p):
    q=os.path.join(SV,os.path.relpath(p,G)); os.makedirs(os.path.dirname(q),exist_ok=True)
    if not os.path.exists(q): shutil.copyfile(p,q)
nb=0
# fond presque noir des miroirs : la texture grise de MoT cachait le reflet
open(G+'/Textures/projecty_miroir.dds','wb').write(b'DDS '+struct.pack('<7I',124,0x1007,8,8,0,0,0)+bytes(44)+struct.pack('<2I4s5I',32,4,b'DXT1',0,0,0,0,0)+struct.pack('<5I',0x1000,0,0,0,0)+struct.pack('<2HI',0x10A2,0x0861,0)*4)
for n in sorted({o['n'] for o in D['O'] if o['env'] or o['wat']}):
    p=A[n]; d=open(p,'rb').read(); mir='zerkalo' in n
    if mir and b'TANG' not in d: d2=tangentes(d)
    else: d2=d
    e,t=sdvs.smf(d2); h,r,_=sdvs.lire(t); assert h[0]==0x100
    for s in r[3]:
        for m in s[3]:
            at={a.lower():v for a,v in m[2]}
            if mir and b'shaderfx' not in at: m[2]+=[(b'texture',[(0,b'Normalmap'),(0,b'textures:defaultnormalmap.bmp')]),(b'shaderFX',[(0,b'EnvBump')])]; at[b'shaderfx']=[(0,b'EnvBump')]
            if mir: m[2]=[(a,[(0,b'Diffuse'),(0,b'textures:projecty_miroir.dds')]) if a.lower()==b'texture' and v[0][1].lower()==b'diffuse' else (a,v) for a,v in m[2]]
            if at.get(b'shaderfx',[(0,b'')])[0][1].lower()==b'envbump': m[2]=[x for x in m[2] if x[0]!=b'MatConstant']+[const(dose([v for a,v in m[2] if a.lower()==b'texture'],mir))]; nb+=1
    d3=sdvs.remettre(d2,sdvs.ecrire(h[0],r)); e2,t2=sdvs.smf(d3); assert sdvs.lire(t2)[1]==r and sdvs.lire(t2)[2]==len(t2) and d3[:e]==d2[:e]
    sauver(p); open(p,'wb').write(d3)
print('materiaux doses',nb)
for i in range(1,26):
    f='EnvSample%02d.dds'%i; s=next(x for x in os.listdir(M+'/Levels/ProjectY') if x.lower()==f.lower()); q=G+'/Levels/ProjectY/'+f
    if not os.path.exists(q): shutil.copyfile(M+'/Levels/ProjectY/'+s,q)
TX=index(M+'/Textures'); GT=index(G+'/Textures')
for n in ('stakan','servize03'):
    k='indoor\\misc\\servize\\%s.smf'%n; q=G+'/Models/Indoor/Misc/servize/'+n+'.SMF'
    if k in A: print('deja la',n); continue
    if k not in B: print('ABSENT de MoT',k); continue
    d=open(B[k],'rb').read(); open(q,'wb').write(cv.convert(d) or d)
    for x in {y.decode().lower() for y in re.findall(rb'textures:([ -~]+?\.(?:dds|bmp|tga))',d,re.I)}:
        if x in GT: print(n,x,'existe')
        elif x in TX: shutil.copyfile(TX[x],G+'/Textures/'+x.replace('\\','/')); print(n,x,'copiee')
        else: print(n,x,'INTROUVABLE')
