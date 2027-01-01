"""lab_zerkalo02.SMF : la face solide du cadre (z local -0.226) depassait la glace de 0.07 a 0.17 u : la balle touchait le cadre avant le miroir. Reculee a -0.02. python3 miroir_cadre.py entree sortie"""
import sys,struct
d=bytearray(open(sys.argv[1],'rb').read()); a=d.index(b'COLS'); s=a+20; ln,=struct.unpack_from('<I',d,s); q=s+4+ln+36; n,=struct.unpack_from('<I',d,q); assert n==8; k=0
for i in range(n):
    o=q+4+12*i+8; z,=struct.unpack_from('<f',d,o)
    if abs(z+.226)<.001: struct.pack_into('<f',d,o,-.02); k+=1
assert k==4; open(sys.argv[2],'wb').write(d); print('sommets recules',k,len(d))
