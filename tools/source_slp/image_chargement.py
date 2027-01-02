"""Image de chargement : loader.dds de MoT (dessin 1600 x 1024 dans 2048 x 1024) -> loader_frame_01, 02 et 03.dds (il faut les trois) d'Alekhine, 570 x 374 (taille lue dans l'exe, 0x7d1c0d), 32 bits
python3 image_chargement.py <Alekhine's Gun> <MoT> <niveau MoT> <niveau AG>"""
import sys,struct,numpy as np
from PIL import Image
A,M,n,m=sys.argv[1:5]; q=Image.open(M+'/Levels/'+n+'/loader.dds').convert('RGB'); a=np.asarray(q.convert('L')); W=int(np.where(a.max(0)>40)[0].max())+1; H=q.size[1]
l=round(H*570/374); g=max(0,(W-l)//2); q=q.crop((g,0,min(W,g+l),H)).resize((570,374),Image.LANCZOS)
h=bytearray(128); struct.pack_into('<4sII',h,0,b'DDS ',124,0x100f); struct.pack_into('<II',h,76,32,0x41); struct.pack_into('<5I',h,88,32,0xff0000,0xff00,0xff,0xff000000); struct.pack_into('<I',h,108,0x1000)   # A8R8G8B8
struct.pack_into('<III',h,12,374,570,570*4); struct.pack_into('<I',h,28,0); r,v,b=q.split(); bgra=np.dstack([np.asarray(b),np.asarray(v),np.asarray(r),np.full((374,570),255,'u1')])
[open(A+'/Levels/'+m+'/loader_frame_0%d.dds'%i,'wb').write(bytes(h)+bgra.tobytes()) for i in(1,2,3)]; print('dessin',W,'x',H,'-> 570 x 374')
