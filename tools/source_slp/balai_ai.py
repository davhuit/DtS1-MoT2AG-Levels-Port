"""Balai : Alekhine a tout ce qu'il faut pour Custom_Besom (petit balai all_venik.smf dans la main droite), mais ses auteurs l'ont coupe
(UseBrush = 0, CreateBrush = 0, bloc renomme _BrushInfo). On le rallume dans NOTRE copie des Scripts. python3 balai_ai.py entree sortie"""
import sys
d=bytearray(open(sys.argv[1],'rb').read()); n=len(d); i=d.index(b'Custom_Besom\0'); f=d.index(b'AnimationState\0',i); assert d.count(b'Custom_Besom\0')==1
for k in(b'UseBrush',b'CreateBrush'):
    j=d.index(k+b'\0',i,f); L=int.from_bytes(d[j-4:j],'little'); v=j+L; assert d[v:v+12]==b'\4\0\0\0'+bytes(8),(k,d[v:v+12]); d[v+4]=1
j=d.index(b'_BrushInfo\0',i,f); d[j:j+11]=b'BrushInfo\0\0'
assert len(d)==n; open(sys.argv[2],'wb').write(d)
def voir(nom):
    a=d.index(nom+b'\0'); b=d.index(b'AnimationState\0',a); return bytes(d[a+len(nom):b])
print(voir(b'Custom_Besom')[:470]==voir(b'Custom_PlaySaxophon')[:470])
