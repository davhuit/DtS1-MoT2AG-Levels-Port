"""Effets .sef de MoT (version 0x100) -> Alekhine (0x101). python3 sef_mot2ag.py entree.sef sortie.sef
Textes : u8 longueur + texte -> u32 longueur alignee sur 4 + texte complete par des 0 ; l'octet juste apres la couleur devient un u32."""
import struct,sys
u=lambda d,o:struct.unpack_from('<I',d,o)[0]
def systeme(b):
    o=bytearray(); p=0
    o+=b[:8]; p=8                       # nb de particules, drapeaux
    def texte():
        nonlocal p
        n=b[p]; s=b[p+1:p+1+n]; assert s[-1:]==b'\0' and s[:-1].isascii() and b'\0' not in s[:-1],s; p+=1+n; s+=bytes(-n%4); return struct.pack('<I',len(s))+s
    o+=texte()                          # nom
    q=b.index(b'.dds\0',p); k=q
    while b[k-1]>31: k-=1
    k-=1; assert b[k]==q+5-k-1,(b[k],q-k); o+=b[p:k]; p=k
    o+=texte(); o+=texte()              # texture, dossier
    o+=b[p:p+4]; assert b[p+4] in (0,1,0x10); o+=struct.pack('<I',b[p+4]); p+=5
    return bytes(o+b[p:])
def convertit(d):
    assert d[:8]==b'SEFFV001'
    if u(d,0x10)==0x101: return d
    assert u(d,0x10)==0x100 and u(d,8)==1
    i=d.index(b'SYSP'); assert i+4+u(d,i+4)==len(d);   # les tailles se comptent elles-memes
    n=u(d,i+8); p=i+12; r=b''
    for _ in range(n):
        assert d[p+4:p+8]==b'TDSP'; s=u(d,p+8); r+=d[p:p+8]; x=systeme(d[p+12:p+8+s]); r+=struct.pack('<I',4+len(x))+x; p+=8+s
    assert p==len(d); return d[:0x10]+struct.pack('<I',0x101)+d[0x14:i]+b'SYSP'+struct.pack('<II',8+len(r),n)+r
if __name__=='__main__':
    d=convertit(open(sys.argv[1],'rb').read()); open(sys.argv[2],'wb').write(d); print(sys.argv[2],len(d))
