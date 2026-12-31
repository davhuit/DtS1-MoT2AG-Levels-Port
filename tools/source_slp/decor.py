"""Decor vivant de MoT -> .slp : reflets (EnvSample), vitres cassables (etiquette GLAS), miroirs, echelles (GeomHelper), verres et assiettes.
python3 decor.py entree.slp sortie.slp   (decor_mot.json = objets lus dans le .SWD de MoT)"""
import struct,re,sys,json
from y2 import blocs
P=struct.pack; S=lambda s:P('<H',len(s)+1)+s+b'\0'; u=lambda b,p:struct.unpack_from('<I',b,p)[0]
D=json.load(open('decor_mot.json')); PTR=lambda i:0x28000000+i*0x400
IDENT=(1,0,0,0,0,1,0,0,0,0,1,0)
def objets(b):
    R=[]
    for m in re.finditer(rb'(?=(\x04[\0-\xff]\0\0\0(..)([ -~]{1,60})\0(........)(..)([ -~]{3,100}\.smf)\0))',b,re.S|re.I):
        n,nom,q,path=m.group(2),m.group(3),m.group(5),m.group(6)
        if struct.unpack('<H',n)[0]==len(nom)+1 and struct.unpack('<H',q)[0]==len(path)+1: e=m.start()+len(m.group(1)); R.append(dict(s=m.start(),e=e,nom=nom.decode(),n=path.decode().lower(),pos=struct.unpack_from('<3f',b,e)))
    for i,r in enumerate(R): r['fin']=R[i+1]['s'] if i+1<len(R) else len(b)
    return R
def sol(x,y,z): return 0
# echelles : centre, hauteur, lacet (degres) ; barreaux a z local=+5 comme dans les 14 echelles officielles
ECH=[((-216.9,21.5,197.0),23.2,180.),((-216.9,21.5,141.0),23.2,0.),((-270.0,-7.0,119.8),34.2,-43.86)]
VERRES=[('Indoor\\Misc\\servize\\stakan.smf',(-126.5,35.5,-359.9),(0,0,0,1)),('Indoor\\Misc\\servize\\stakan.smf',(-125.3,35.5,-360.0),(0,0,0,1)),('Indoor\\Misc\\servize\\servize03.smf',(-183.8,35.0,-382.1),(0,0,0,1)),('Indoor\\Misc\\servize\\servize03.smf',(-185.4,35.0,-376.2),(0,-.7071,0,.7071))]
def matrice(q,p):
    x,y,z,w=q; return (1-2*(y*y+z*z),2*(x*y+z*w),2*(x*z-y*w),0,2*(x*y-z*w),1-2*(x*x+z*z),2*(y*z+x*w),0,2*(x*z+y*w),2*(y*z-x*w),1-2*(x*x+y*y),0,*p,1)
def echelle(i,c,h,l):
    import math
    a=math.radians(l)/2; q=(0,math.sin(a),0,math.cos(a)); r=7.1
    return P('<IIB',3,0x804,0)+S(b'Echelle%02d'%(i+1))+P('<II',0x29000000+i*0x400,8200+i)+P('<3f3f4f',*c,1,1,1,*q)+P('<16f',*matrice(q,c))+P('<6f',c[0]-r,c[1]-h/2,c[2]-r,c[0]+r,c[1]+h/2,c[2]+r)+bytes.fromhex('80e25064')+P('<I3fIIII',4,10.,h,10.,2,0,0,0)
def main(e,s):
    d=open(e,'rb').read(); of=open('Level02_Mole.slp','rb').read(); lo=[of[p+8:p+8+n] for t,p,n in blocs(of) if t==b'STIL'][0]
    i=lo.find(b'EnvSample05\0')-11; assert u(lo,i)==5 and u(lo,i+4)==0x804; j=lo.find(b'PointLight',i)-11; modele=lo[i:j]; assert u(lo,j)==1; h=11+12
    def echant(k):
        nom=b'EnvSample%02d'%k; c=D['E'][k-1][1]; suite=modele[h+8+128:]; z=5.
        return P('<IIB',5,0x804,0)+S(nom)+P('<II',PTR(k),8100+k)+P('<3f3f4f',*c,1,1,1,0,0,0,1)+P('<16f',*IDENT,*c,1)+P('<6f',*[v-z for v in c],*[v+z for v in c])+suite
    res=d[:8]; bilan={}
    for t,p,n in blocs(d):
        x=d[p+8:p+8+n]
        if t==b'HSRB':
            O=objets(x); nb=u(x,4); print('objets',len(O),'annonces',nb); assert len(O)==nb
            L={}
            for o in D['O']: L.setdefault(o['n'].split('\\')[-1],[]).append(o)
            y=x[:O[0]['s']]; ref=None
            for r in O:
                k=x[r['s']:r['fin']]; assert k[-4:]==b'\0\0\x80\x3f',(r['nom'],k[-20:].hex())
                m=[o for o in L.get(r['n'].split('\\')[-1],[]) if max(abs(a-b) for a,b in zip(o['pos'],r['pos']))<.7]
                o=next((o for o in m if not o.get('pris')),None)
                if o:
                    o['pris']=1; env=o['env']
                    if 'zerkalo' in r['n'] and o['wat']: env=5 if '01_plane' in r['n'] else (7 if r['pos'][1]>0 else 6); bilan['miroirs']=bilan.get('miroirs',0)+1
                    if o['glas']: assert k[-8:-4]==b'\0\0\0\0'; k=k[:-12]+P('<I',0x2106)+b'SALG'+k[-4:]; bilan['vitres']=bilan.get('vitres',0)+1
                    if env:
                        assert k[-20:-16]==b'\0\0\0\0',(r['nom'],k[-24:].hex()); k=k[:-20]+P('<I',1)+S(b'EnvSample')+b'TSUC'+P('<IIII',12,0x100,PTR(env),13)+k[-16:]; bilan['reflets']=bilan.get('reflets',0)+1
                if r['n'].endswith('stol03.smf') or (ref is None and k[-20:]==b'\0'*4+b'\0'*4+b'\0\x20\0\0'+b'\0'*4+b'\0\0\x80\x3f' and 'misc' in r['n'] and max(abs(a) for a in r['pos'])<900): ref=(r,x[r['s']:r['fin']])
                y+=k
            # verres et assiettes : meme fiche qu'un petit objet existant
            r,k=ref; q0=k.index(b'.smf\0')+5; fin=k[q0+40:]
            for i,(mod,c,q) in enumerate(VERRES): y+=P('<IB',4,0)+S(b'verre%02d'%(i+1))+P('<II',0x2a000000+i*0x400,8300+i)+S(mod.encode())+P('<3f3f4f',*c,1,1,1,*q)+fin
            print('fiche modele des verres :',r['n'],fin[:8].hex()); x=y[:4]+P('<I',nb+len(VERRES))+y[8:]
        if t==b'PGAT': x=P('<I',u(x,0)+len(ECH))+x[4:]+b''.join(echelle(i,*a) for i,a in enumerate(ECH)); bilan['echelles']=len(ECH)
        if t==b'STIL':
            m=re.search(rb'\x01\0\0\0..\0\0\0..[ -~]{4}',x,re.S); i=m.start(); print('LITS entete',x[:i].hex(),'nombre',u(x,0)); x=P('<I',u(x,0)+25)+x[4:i]+b''.join(echant(k) for k in range(1,26))+x[i:]
        res+=t+P('<I',len(x))+x
    res+=d[p+8+n:]; open(s,'wb').write(res); print(bilan,len(d),'->',len(res))
if __name__=='__main__': main(sys.argv[1],sys.argv[2])
