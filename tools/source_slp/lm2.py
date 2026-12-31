"""extrait les lightmaps couleur (et direction) de toutes les entrees PMTL"""
from salle import *
import io
sp=bloc(F,b'SPTL'); p=16; ok=0
for k in range(105):
    n=u(sp,p+4); q=p+8+7; l=struct.unpack_from('<H',sp,q)[0]; nom=sp[q+2:q+1+l]; q+=2+l
    if nom.endswith(b'Lightmap'):
        for i in (0,1):
            s=u(sp,q); Image.open(io.BytesIO(sp[q+4:q+4+s])).save('/tmp/lm/%s_%d.png'%(nom.decode(),i)); q+=4+s
        ok+=1
    p+=8+n
print(ok)
