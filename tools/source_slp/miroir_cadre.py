"""Miroirs cassables : la glace n'est qu'a 0,02-0,06 u devant la boite solide du cadre, la balle touchait parfois le cadre en premier.
La face avant du cadre (zone de collision seulement) est reculee a +0.1. python3 miroir_cadre.py entree sortie"""
import sys,struct
d=bytearray(open(sys.argv[1],'rb').read()); a=d.index(b'COLS'); s=a+20; ln,=struct.unpack_from('<I',d,s); q=s+4+ln+36; n,=struct.unpack_from('<I',d,q); assert n==8; k=0
Z=[struct.unpack_from('<f',d,q+12+12*i)[0] for i in range(n)]; av=min(Z)
for i,z in enumerate(Z):
    if abs(z-av)<1e-4: struct.pack_into('<f',d,q+12+12*i,.1); k+=1
assert k==4; open(sys.argv[2],'wb').write(d); print('face avant %.3f -> 0.1'%av,len(d))
