import sys,re,struct,json,os
import numpy as np
H=os.path.expanduser('~/mnt/'); G=H+"Alekhine's Gun/Players/Animation/"; M=H+"Death to Spies - Moment of Truth/Players/GermanSoldier/"; V_=H+'AG_Tools/MoT_vers_AG/_vieux/'
def Rq(q):
    x,y,z,w=-q[0],-q[1],-q[2],q[3]; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def os_(f,js):
    d=open(f,'rb').read(); J=json.load(open(V_+'os_%s.json'%js)); B={}
    for i,(nom,v,w,p) in enumerate(J):
        q=p+len(nom)+1+28+4; a=struct.unpack_from('<I',d,q)[0]; q+=4; P=np.frombuffer(d,'<f4',a*4,q).reshape(-1,4); q+=a*16; r=struct.unpack_from('<I',d,q)[0]; q+=4
        fin=J[i+1][3] if i+1<len(J) else len(d)
        if i<3: print(nom,'cles pos',a,'cles rot',r,'octets restants',fin-q,'par cle',(fin-q)/max(r,1),P[:1],np.frombuffer(d,'<f4',6,q))
        B[nom]=(v,w[0],P,(d,q,r,fin),i)
    return B,[j[0] for j in J]
if __name__=='__main__':
    A,NA=os_(G+'gsoldier.skl','ag'); X,N=os_(M+'gsoldier.skl','mot')
    d,q,r,fin=A['hgbip_Spine'][3]; print(d[q:q+96].hex()); d,q,r,fin=X['ctrl Pivot'][3]; print(d[q:q+96].hex())
