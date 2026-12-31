"""Tenues du JOUEUR : vetements de MoT sous la tete d'Alekhine (corps de costume_faire.py, os renommes pour semen.skl)."""
import sys,io,contextlib; sys.path.insert(0,'/tmp/pers')
with contextlib.redirect_stdout(io.StringIO()): from faire import *
NS_,WS,PS,JS,RS=conj('joueur'); IS={n:i for i,n in enumerate(NS_)}
def mesh203(x):
    """comme lire_mesh, avec le remplissage de VRTS"""
    p=12; q=x.index(b'\0',p); nom=x[p:q].decode(); p=q+5; n=u(x,p); par=x[p+4:p+3+n].decode(); p+=4+n; tr=struct.unpack_from('<10f',x,p); p+=56; c={}
    while p<len(x): t=x[p:p+4]; n=u(x,p+4); c.setdefault(t,[]).append(x[p+8:p+8+n]); p+=8+n
    f=lambda b,k:np.frombuffer(b,'<f4').reshape(-1,k).astype(float); g=c[b'MGRP'][0]; v=c[b'VRTS'][0]; v=v[4+u(v,0):]
    r=dict(nom=nom,par=par,tr=tr,V=f(v,3),N=f(c[b'NRML'][0],3),T=f(c[b'TANG'][0],4),uv=np.frombuffer(c[b'TCNL'][0][4:],'<f4').reshape(-1,2),F=np.frombuffer(c[b'FACE'][0],'<u2').reshape(-1,3),G=[struct.unpack_from('<HII3f',g,4+22*i) for i in range(u(g,0))],c=c)
    if b'VSKN' in c: _,r['B'],r['w']=skin(c[b'VSKN'][0])
    return r
def semen(f): d=open('/tmp/pers/persos/joueur/hgSemen%s.SMF'%f,'rb').read(); return d,[(t,mesh203(x) if t==b'MESH' else None,x) for t,x in noeuds(d)]
Yj=b'Players\\ProjectY\\'
def ch(s): s+=b'\0'; s+=b'\0'*(-len(s)%4); return P('<I',len(s))+s
def fiche(b,rempl):
    """fiche materiaux 0x200 d'Alekhine : change textures et shader des materiaux de vetement. rempl={nom:(diffuse,relief)}"""
    pos=[m.start() for m in re.finditer(rb'material\0\0\0\0',b)]; out=b[:pos[0]]; pos.append(len(b))
    for a,e in zip(pos,pos[1:]):
        x=b[a:e]; nm=x[16:x.index(b'\0',16)]
        if nm in rempl:
            T=[m for m in re.finditer(rb'(....)([Pp]layers\\[ -~]+)\0+',x,re.S)]
            for m,t in list(zip(T,rempl[nm]))[::-1]: n=u(m.group(1),0); x=x[:m.start()]+ch(Yj+t.encode())+x[m.start()+4+n:]
            i=x.index(b'ShaderFX')+12; assert u(x,i)==0,x[i:i+12]; n=u(x,i+4); x=x[:i+4]+ch(b'BumpSpec')+x[i+8+n:]
            i=x.index(b'SpecularStrength\0')+20; assert u(x,i)==1; x=x[:i+4]+P('<f',.02)+x[i+8:]
        out+=x
    return out
def tenue(ag,py,corps_mat,chapeau,mats,rempl,echelle=1.0,dech=(0,0,0)):
    """mats : numeros de materiau dans la fiche AG (corps, chapeau, [(groupe AG, materiau, filtre)])"""
    d,L=semen(ag); hb=[m for t,m,x in L if m and m['nom']=='hgBody'][0]; ny=open('/tmp/pers/sortie/%s.SMF'%py,'rb').read(); Y=[mesh203(x) for t,x in noeuds(ny) if t==b'MESH']; cb=[m for m in Y if m['nom']=='hgBody'][0]
    V=[];N=[];T=[];U=[];B=[];W_=[];F=[];G=[]
    def ajoute(mat,m,s,f,garde,bb):
        f=f[np.all(garde[f],1)]; k=np.unique(f); r=np.full(len(garde),-1); r[k]=np.arange(len(k)); v=m['V'][s][k]
        V.append(v);N.append(m['N'][s][k]);T.append(m['T'][s][k]);U.append(m['uv'][s][k]);B.append(bb[s][k]);W_.append(m['w'][s][k]);F.append(r[f]);G.append((mat,len(k),len(f),*v.mean(0)))
    def dec(m,i): a=sum(g[1] for g in m['G'][:i]); b=sum(g[2] for g in m['G'][:i]); g=m['G'][i]; return slice(a,a+g[1]),m['F'][b:b+g[2]].astype(int)
    conv=np.array([IS.get(n,-1) for n in NA]); bb=conv[cb['B']]; assert (bb[cb['w']>0]>=0).all(); bb[bb<0]=0
    for i,g in enumerate(cb['G']):
        if g[0]==corps_mat: s,f=dec(cb,i); ajoute(mats[0],cb,s,f,np.ones(g[1],bool),bb)
    for i,mat,filtre in mats[2]: s,f=dec(hb,i); ajoute(mat,hb,s,f,filtre(hb['V'][s]),hb['B'])
    out=d[:24]; i=d.index(b'SHDR'); j=d.index(b'BLOD'); 
    V=np.concatenate(V); tete=JS['hgbip_Head']; out+=d[24:j]; ob=len(out); out+=b'BLOD\0\0\0\0'; nn=0; hv=None
    for t,m,x in L:
        if t==b'HLPR': out+=x
        elif m['nom']!='hgBody':
            if chapeau:
                h=[q for q in Y if q['nom']!='hgBody'][0]; c=h['V'].mean(0); hv=(h['V']-c)*echelle+c+np.array(dech); gg=[(mats[1],len(hv),len(h['F']),*hv.mean(0))]; out+=maillage(len(out),m['nom'],m['par'],hv,h['N'],h['T'],h['uv'],h['F'],gg); huv=(h['F'],h['uv'])
            else: z=np.zeros((3,3)); z[1,0]=z[2,1]=1e-4; out+=maillage(len(out),m['nom'],m['par'],z,np.tile([0,1,0],(3,1)),np.tile([1,0,0,1],(3,1)),np.zeros((3,2)),np.array([[0,1,2]]),[(mats[1],3,1,0,0,0)])
        else: out+=maillage(len(out),'hgBody','',V,np.concatenate(N),np.concatenate(T),np.concatenate(U),np.concatenate(F),G,b'players\\animation\\semen.skl',np.concatenate(B),np.concatenate(W_))
        nn+=1
    out=out[:ob+4]+P('<I',len(out)-ob-8)+out[ob+8:]; k=j+8+u(d,j+4); out+=d[k:u(d,4)+8]; fin=len(out); out=out[:4]+P('<I',fin-8)+out[8:]
    s=fiche(mat_de(d),rempl); pad=(-(fin+12))&3; out+=b'SDVS'+P('<II',4+pad+len(s),pad)+b'\0'*pad+s
    q='/tmp/pers/sortie/pySemen%s'%ag; open(q+'.SMF','wb').write(out); sk=open('/tmp/pers/persos/joueur/hgSemen%s.smf.skins'%ag,'rb').read(); open(q+'.smf.skins','wb').write(sk[:4]+fiche(sk[4:],rempl))
    print(ag,len(d),'->',len(out),'sommets',len(V),'groupes',[g[:3] for g in G],'fiche',len(sk),len(fiche(sk[4:],rempl)),re.findall(rb'ProjectY\\([ -~]+)',s))
    return dict(V=V,B=np.concatenate(B),w=np.concatenate(W_),F=F,G=G,uv=U,chap=None if hv is None else (hv,)+huv)
cou=lambda V:(V[:,1]>15)&(abs(V[:,0])<1.5)
tout=lambda V:np.ones(len(V),bool)
J={}
J['soldat']=tenue('RangerUS','pySoldier',1,True,(0,1,[(1,2,cou),(2,3,tout),(3,4,tout)]),{b'RangerUS_body':('american_body.dds','american_body_ddn.tga'),b'RangerUS_cap':('am_helmet_01.dds','am_helmet_01_ddn.tga')})
J['officier']=tenue('Major','pyOfficer',0,True,(0,1,[(1,2,tout),(2,3,cou)]),{b'major_body':('american_officer_body.dds','american_officer_body_ddn.bmp'),b'major_cap':('american_officer_hat.dds','americanofficer_hat_ddn.bmp')},1.07,(-.04,0,0))
J['scientifique']=tenue('Scientist','pyScientist',0,False,(1,2,[(1,3,tout),(2,4,cou)]),{b'scientist_body':('scientist_body.dds','scientist_body_ddn.tga')})
