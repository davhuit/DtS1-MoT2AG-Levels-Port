"""baisse un .wav PCM 16 bits : python3 mixage.py original.wav sortie.wav facteur   (toujours partir de l'original : _vieux/avant_mixage)"""
import sys,struct,numpy as np
d=bytearray(open(sys.argv[1],'rb').read()); g=float(sys.argv[3]); assert d[:4]==b'RIFF'; p=12
while p+8<=len(d):
    t=bytes(d[p:p+4]); n=struct.unpack_from('<I',d,p+4)[0]
    if t==b'fmt ': f=struct.unpack_from('<HHIIHH',d,p+8); print(f); assert f[0]==1 and f[5]==16
    if t==b'data':
        n=min(n,len(d)-p-8)//2*2; x=np.frombuffer(bytes(d[p+8:p+8+n]),'<i2'); y=np.round(x*g).astype('<i2'); d[p+8:p+8+n]=y.tobytes(); print('crete',abs(x.astype(int)).max(),'->',abs(y.astype(int)).max())
    p+=8+n+(n&1)
open(sys.argv[2],'wb').write(d)
