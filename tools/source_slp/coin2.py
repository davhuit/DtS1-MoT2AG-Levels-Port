from coin import *
import io
def lms():
    sp=bloc(F,b'SPTL'); p=16; D={}
    for k in range(105):
        n=u(sp,p+4); q=p+8+7; l=struct.unpack_from('<H',sp,q)[0]; nom=sp[q+2:q+1+l]; q+=2+l
        if nom.endswith(b'Lightmap'): s=u(sp,q); D[nom.decode()]=Image.open(io.BytesIO(sp[q+4:q+4+s])).convert('RGB')
        p+=8+n
    return D
def nl():
    sp=bloc(F,b'SPTL'); NL=[]; pp=16
    for _ in range(u(sp,4)): NL.append(re.search(rb'(laboratory_\w+?Lightmap(?:_sm)?|\w+)\0',sp[pp+8:pp+120]).group(1).decode()); pp+=8+u(sp,pp+4)
    return NL
