"""Balai a main d'Alekhine (all_venik.smf) remis dans le bon sens : son grand axe etait sur Y, alors que l'etiquette hgbip_Pistol de l'animation l'attend sur Z
-> nouveau modele pty_venik.SMF (l'original n'est pas touche), boites physiques et nom du modele dans NOTRE copie des Scripts.
python3 balai_modele.py all_venik.SMF Physics.shadvs AI.shadvs dossier_sortie        (decalage T recale sur la video 2027-01-01_04-00-24)"""
import sys,struct
T=(-.2163,-.0761,1.2585-1.6)
P=struct.pack; U=struct.unpack_from
def tourne(v): return (v[2],v[0],v[1])
def place(v): return tuple(a+b for a,b in zip(tourne(v),T))
d=bytearray(open(sys.argv[1],'rb').read()); n0=len(d); o=bytes(d)
def bloc(t): p=d.index(t); return p+8,U('<I',d,p+4)[0]
def appl(p,n,pas,f):
    for i in range(n): P_=U('<3f',d,p+i*pas); struct.pack_into('<3f',d,p+i*pas,*f(P_))
p,l=bloc(b'VRTS'); nv=(l-4)//12; appl(p+4,nv,12,place); V=[U('<3f',d,p+4+12*i) for i in range(nv)]
p,l=bloc(b'NRML'); assert l==12*nv; appl(p,nv,12,tourne)
p,l=bloc(b'TANG'); assert l==16*nv; appl(p,nv,16,tourne)
p,l=bloc(b'BBOX'); assert l==24; struct.pack_into('<6f',d,p,*[min(v[k] for v in V) for k in range(3)],*[max(v[k] for v in V) for k in range(3)])
p,l=bloc(b'COLS'); s=p+12; ln,=U('<I',d,s); q=s+4+ln+36; n,=U('<I',d,q); assert n==8,n; appl(q+4,8,12,place)
p,l=bloc(b'CTRE'); k,=U('<I',d,p); assert l==4+33*k
for i in range(k): a=p+4+33*i; c,h=U('<3f',d,a),U('<3f',d,a+12); struct.pack_into('<6f',d,a,*place(c),*tourne(h))
pts=[U('<3f',d,q+4+12*i) for i in range(8)]; c,h=U('<3f',d,p+4),U('<3f',d,p+16)
assert all(abs(min(x[j] for x in pts)-(c[j]-h[j]))<.02 and abs(max(x[j] for x in pts)-(c[j]+h[j]))<.02 for j in range(3)); assert len(d)==n0
open(sys.argv[4]+'/pty_venik.SMF','wb').write(d); print('modele',[round(x,2) for x in U('<6f',d,bloc(b'BBOX')[0])])
# physique : 2 boites, memes axes
f=bytearray(open(sys.argv[2],'rb').read()); i=f.index(b'Models:All\\all_venik.smf\0'); assert f.count(b'all_venik')==1
def lire(nom):
    j=f.index(nom+b'\0',i); q=j+12; return q,[U('<If',f,q+8*a) for a in range(3)]
for nom in(b'vBox1',b'vBox2'):
    for suf,g in((b'Sides',tourne),(b'Offset',place)):
        q,v=lire(nom+suf); assert all(a==1 for a,_ in v),v; w=g([x for _,x in v]); print(nom+suf,[round(x,2) for _,x in v],'->',[round(x,2) for x in w])
        for a in range(3): struct.pack_into('<f',f,q+8*a+4,w[a])
f[i:i+24]=b'Models:All\\pty_venik.smf'; open(sys.argv[4]+'/Physics.shadvs','wb').write(f)
a=bytearray(open(sys.argv[3],'rb').read()); i=a.index(b'models:All\\all_venik.smf\0'); assert a.count(b'all_venik')==1; a[i:i+24]=b'models:All\\pty_venik.smf'; open(sys.argv[4]+'/AI.shadvs','wb').write(a)
