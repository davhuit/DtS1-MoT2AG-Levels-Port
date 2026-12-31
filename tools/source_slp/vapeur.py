"""Jets de vapeur (.sef) : bloc LCTP de MoT -> objets de type 1 du bloc TFFE du .slp. python3 vapeur.py entree.slp sortie.slp"""
import sys
from salle import *
from y2 import blocs
P=struct.pack
SEF={}   # boites locales lues dans les .sef (min, max a partir de l'octet 0x10+4)
def jets(c):
    p=4+4; R=[]      # nombre, drapeaux
    n=u(c,0)
    for _ in range(n):
        f=struct.unpack_from('<7f',c,p); tag=c[p+28:p+32]; l=struct.unpack_from('<H',c,p+32)[0]; R.append((f[:3],f[3:],tag,c[p+34:p+33+l])); p+=34+l
    return R,len(c)-p
def ecrire(nom,ptr,uid,pos,q,tag,path,lo,hi,fl=6,ver=0x804,col=b'\0\xff\0\xff',scl=(1,1,1)):
    A=rot(q); m=[]
    for k in range(3): m+=[*A[:,k],0]
    m+=[*pos,1]; C=np.array([[ (lo,hi)[i>>k&1][k] for k in range(3)] for i in range(8)])@A.T+np.array(pos)
    return P('<IIBH',1,ver,0,len(nom)+1)+nom+b'\0'+P('<II',ptr,uid)+P('<3f3f4f',*pos,*scl,*q)+col+tag+P('<16f',*m)+P('<6f',*C.min(0),*C.max(0))+P('<IH',fl,len(path)+1)+path+b'\0'
if __name__=='__main__':
    # controle sur l'exemplaire officiel
    d=open('Level02_Mole.slp','rb').read(); b=[d[p+8:p+8+n] for t,p,n in blocs(d) if t==b'TFFE'][0]; i=b.find(b'ParticleSystem_01')-11; j=b.find(b'smokesml.sef')+13; o=b[i:j]; k=11+18
    ptr,uid=struct.unpack_from('<II',o,k); f=struct.unpack_from('<10f',o,k+8); bb=np.array(struct.unpack_from('<6f',o,k+8+40+8+64)); print('officiel : boite relative',bb-np.array([*f[:3]]*2))
    w=ecrire(b'ParticleSystem_01',ptr,uid,f[:3],f[6:],b'\0'*4,b'game:Levels\\Hotel\\smokesml.sef',(-1.5,-.2,-1.5),(1.5,4,1.5)); print('longueurs',len(w),len(o),'octets differents',[z for z in range(len(o)) if w[z]!=o[z]])
    R,reste=jets(bloc(F,b'LCTP')); print(len(R),'jets, reste',reste)
    for r in R: print('  ',np.round(r[0],1),np.round(r[1],2),r[2][::-1],r[3][-15:])
    if len(sys.argv)>2:
        d=open(sys.argv[1],'rb').read(); res=d[:8]; BOITE={b'01':((-10,-5,-10),(10,30,40)),b'02':((-8,0,-8),(8,40,8)),b'03':((-6,0,-6),(6,25,6))}   # lues dans l'en-tete des .sef
        for t,p,n in blocs(d):
            x=d[p+8:p+8+n]
            if t==b'TFFE':
                x=P('<I',u(x,0)+len(R))+x[4:]+b''.join(ecrire(b'Vapeur_%02d'%(i+1),0x25000000+i*0x300,7600+i,r[0],r[1],r[2],r[3],*BOITE[r[3][-6:-4]]) for i,r in enumerate(R))
            res+=t+P('<I',len(x))+x
        open(sys.argv[2],'wb').write(res); print(len(d),'->',len(res))
