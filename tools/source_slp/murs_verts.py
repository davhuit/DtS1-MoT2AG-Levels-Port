"""Grande salle du cyclotron : la lumiere verte de MoT (lightmaps colorees) reportee sur les 3 textures de murs/plafond propres a la salle.
python3 murs_verts.py <Alekhine's Gun> <MoT>   (repart toujours des textures de MoT)"""
import sys,os,struct,numpy as np
from PIL import Image
G,M=sys.argv[1:3]; F=np.array([.92,1.01,1.0,1.0])      # rouge, vert, bleu, alpha ; mesure dans les videos : R/V 0,90 dans MoT, 0,98 chez nous
T={x.lower():x for x in os.listdir(M+'/Textures')}
for n in ('laboratory_reaktor_stena','laboratory_reaktor_stena2','laboratory_reaktor_potolok_beton'):
    a=np.asarray(Image.open(M+'/Textures/'+T[n+'.dds']).convert('RGBA')).astype(float); av=a.reshape(-1,4).mean(0); a=np.clip(a*F,0,255); h,w=a.shape[:2]; o=b''; k=0; x=a
    while 1:
        o+=(x+.5).clip(0,255).astype('u1')[...,[2,1,0,3]].tobytes(); k+=1
        H,W=x.shape[:2]
        if H==1 and W==1: break
        if H>1: x=(x[0::2]+x[1::2])/2
        if W>1: x=(x[:,0::2]+x[:,1::2])/2
    e=struct.pack('<4s7I',b'DDS ',124,0x2100F,h,w,w*4,0,k)+bytes(44)+struct.pack('<8I',32,0x41,0,32,0xFF0000,0xFF00,0xFF,0xFF000000)+struct.pack('<5I',0x401008,0,0,0,0)
    q=G+'/Textures/'+n+'.dds'; open(q,'wb').write(e+o); b=np.asarray(Image.open(q).convert('RGBA')).reshape(-1,4).mean(0); print(n,(w,h),k,'niveaux',av.round(),'->',b.round(),len(e+o)//1024,'Ko')
