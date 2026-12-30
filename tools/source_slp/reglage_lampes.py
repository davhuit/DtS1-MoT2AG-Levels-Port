from PIL import Image
import numpy as np, itertools
U='/mnt/user-data/uploads/'
# image, facteur, xc, x coin fond G, y ligne fond, x coude G, y ligne coude, y lampe
I={'mot':('0321d644-image.png',748,463,428,78,497,197,577),
   'fort':('ff418901-image.jpg',985,645,505,82,532,224,696),
   'doux':('d74e8f4c-image.jpg',1030,660,581,17,487,288,742)}
D=38.
def pts(k):
    f,xc,xb,yb,xk,yk,yl,W=I[k]; im=np.asarray(Image.open(U+f).convert('RGB').resize({'mot':(1456,819)}.get(k,(1920,1080)))).astype(float)
    a=(xc-xb)/(xc-xk)          # zk/zb
    yh=(yb-a*yk)/(1-a); pu=W/37; hl=(yb-yl)/pu
    zb=D/(1-a); R={}
    for d in range(3,37,3):
        for h in (3,7,11):
            z=zb-d; x=xc-(xc-xb)*zb/z; y=yh+(yb-h*pu-yh)*zb/z
            if 8<x<im.shape[1]-8 and 8<y<im.shape[0]-8: R[('c',d,h)]=im[int(y)-6:int(y)+7,int(x)-6:int(x)+7,0].mean()
    for u in range(2,36,3):
        for h in (3,7,11):
            x=xb+u*pu; y=yb-h*pu
            if abs(u-18.5)<9 and h>5: continue
            if abs(u-18.5)<8 : continue
            R[('f',u,h)]=im[int(y)-6:int(y)+7,int(x)-6:int(x)+7,0].mean()
    return R,hl
P={k:pts(k) for k in I}; print({k:round(v[1],1) for k,v in P.items()})
def geo(p,H=14.):
    t,a,h=p
    if t=='c': v=(18.2,h-H,a-10.6); n=18.2
    else: v=(a-18.2,h-H,10.6); n=10.6
    d=np.sqrt(sum(x*x for x in v)); return d/40,n/d
def L(p,s,k): r,n=geo(p); return k*n*max(0,1-(r/s)**2)**2
K=[p for p in P['mot'][0] if p in P['fort'][0] and p in P['doux'][0]]
# calage de T et A sur les deux images Alekhine
b=min((sum((min(255,T*(A+L(p,1.2,2.1)))-P['fort'][0][p])**2+(min(255,T*(A+L(p,1.4,.6)))-P['doux'][0][p])**2 for p in K),T,A) for T in range(150,260,5) for A in np.arange(.3,.9,.03)); T,A=b[1:]
print('calage T,A',b[1:],'erreur',round((b[0]/2/len(K))**.5,1))
F=sorted((sum((min(255,T*(A+L(p,s,k)))-P['mot'][0][p])**2 for p in K),round(s,2),round(k,2)) for s in np.arange(1,1.61,.05) for k in np.arange(.5,2.6,.1))
print('meilleurs',[(round((e/len(K))**.5,1),s,k) for e,s,k in F[:6]])
s,k=F[0][1:]
for p in K: print(p,'MoT',round(P['mot'][0][p]),'fort',round(P['fort'][0][p]),'mod',round(min(255,T*(A+L(p,1.2,2.1)))),'doux',round(P['doux'][0][p]),'=> nouveau',round(min(255,T*(A+L(p,s,k)))))
