"""Eclaircit, desature et lisse les images de reflet des pieces a miroirs (5 toilettes, 6 et 7 douches).
python3 miroirs_images.py <Alekhine's Gun> <MoT>   : repart toujours des images de MoT"""
import sys,os,io,struct
import numpy as np
from PIL import Image,ImageFilter
G,M=sys.argv[1:3]; N=256
for k in (5,6,7):
    p=M+'/Levels/ProjectY/'; f=next(x for x in os.listdir(p) if x.lower()=='envsample%02d.dds'%k); d=open(p+f,'rb').read(); s=struct.unpack_from('<I',d,12)[0]; n=s*s//2; o=b''
    for i in range(6):
        h=bytearray(d[:128]); struct.pack_into('<II',h,108,0x1000,0)
        im=Image.open(io.BytesIO(bytes(h)+d[128+i*n:128+(i+1)*n])).convert('RGB').filter(ImageFilter.GaussianBlur(.6)).resize((N,N),Image.BICUBIC)
        a=np.asarray(im).astype(float)/255; g=a.mean(2,keepdims=True); a=np.clip(g+(a-g)*.6,0,1)**.55
        b=(a*255).round().astype('u1')[...,::-1]; o+=np.dstack([b,np.full((N,N),255,'u1')]).tobytes()
    e=struct.pack('<4s7I',b'DDS ',124,0x100F,N,N,N*4,0,0)+bytes(44)+struct.pack('<8I',32,0x41,0,32,0xFF0000,0xFF00,0xFF,0xFF000000)+struct.pack('<5I',0x1008,0xFE00,0,0,0)
    assert len(e)==128; open(G+'/Levels/ProjectY/EnvSample%02d.dds'%k,'wb').write(e+o)
    if k==7: Image.frombytes('RGBA',(N,N*6),o,'raw','BGRA').convert('RGB').save(os.path.expanduser('~/m7.png'))
print('ok')
