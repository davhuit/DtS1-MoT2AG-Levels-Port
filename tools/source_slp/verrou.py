"""Plantages aleatoires d'Alekhine's Gun : verrou autour de la reserve memoire de l'IA (MSpace) et compteurs de references atomiques.
Produit la liste (adresse fichier, octets avant, octets apres) pour Surveiller_AG.ps1. Fichier = VA - 0x400000. Ne modifie aucun fichier."""
import struct,sys
from keystone import *
ks=Ks(KS_ARCH_X86,KS_MODE_32)
def a(s,v): return bytes(ks.asm(s,v)[0])
CAVE=0xac8910; CS=0xbdea00; ENTRER,SORTIR,INIT=0xac9020,0xac9024,0xac9028; EP=0xa5f591
P=[]   # (va, apres)
c=CAVE; code=b''
def ajoute(s):
    global code
    v=CAVE+len(code); code+=a(s,v); code+=b'\xcc'*(-len(code)%16); return v
X='sub esp,0x80;'+''.join('movups [esp+%d],xmm%d;'%(16*i,i) for i in range(8)); Y=''.join('movups xmm%d,[esp+%d];'%(i,16*i) for i in range(8))+'add esp,0x80;'
def appel(f): return 'pushad;pushfd;'+X+'push 0x%x;call dword ptr [0x%x];'%(CS,f)+Y+'popfd;popad;'
ENT=ajoute(appel(ENTRER)+'ret'); SOR=ajoute(appel(SORTIR)+'ret')
def crochet(f,vole,narg):
    """f : fonction __thiscall a narg arguments empiles ; vole : longueur d'instructions entieres deplacees"""
    o=orig(f,vole); v=CAVE+len(code)
    return_=f+vole
    t=ajoute_brut(o,return_)
    args=''.join('push dword ptr [esp+%d];'%(4*narg) for _ in range(narg))
    w=ajoute('call 0x%x;'%ENT+args+'call 0x%x;'%t+'call 0x%x;'%SOR+'ret %d'%(4*narg))
    P.append((f,a('jmp 0x%x'%w,f)+b'\x90'*(vole-5)))
def ajoute_brut(o,ret):
    global code
    v=CAVE+len(code); code+=o; code+=a('jmp 0x%x'%ret,CAVE+len(code)); code+=b'\xcc'*(-len(code)%16); return v
IMG=None
def orig(v,n): return bytes(IMG[v-0x400000:v-0x400000+n])
def construire(img):
    global IMG,code,P
    IMG=img
    crochet(0x87f960,5,1)   # reserver
    crochet(0x87f9d0,6,2)   # agrandir
    crochet(0x87fb00,7,1)   # liberer
    # compteurs : relacher / prendre, en une seule operation indivisible
    r=a('or eax,-1; lock xadd [ecx+4],eax; test eax,eax; jle k; dec eax; ret; k: inc dword ptr [ecx+4]; mov eax,[ecx]; call dword ptr [eax+8]; or eax,-1; ret',0x406060)
    assert len(r)<=32,len(r); P.append((0x406060,r+b'\xcc'*(32-len(r))))
    for v,reg in ((0x5758fc,'edi'),(0x576355,'eax'),(0x576ed7,'eax')):
        b=a('lock inc dword ptr [%s+4]'%reg,v); assert len(b)==4; P.append((v,b))
    b=a('lock inc dword ptr [esi+4]; cmp word ptr [esi+0x10],1',0x57684a); assert len(b)<=10; P.append((0x57684a,b+b'\x90'*(10-len(b))))
    # verrou cree au demarrage
    i=CAVE+len(code); ajoute('push 0x%x; call dword ptr [0x%x]; jmp 0x%x'%(CS,INIT,EP))
    pe=struct.unpack_from('<I',img,0x3c)[0]; P.append((0x400000+pe+0x28,struct.pack('<I',i-0x400000)))
    assert not any(orig(CAVE,len(code))) and CAVE+len(code)<0xac9000
    P.append((CAVE,code)); return sorted(P)
def liste(img):
    """(offset fichier, avant, apres), sections agrandies comprises"""
    L=[(v-0x400000,bytes(img[v-0x400000:v-0x400000+len(b)]),b) for v,b in construire(img)]
    pe=struct.unpack_from('<I',img,0x3c)[0]; n=struct.unpack_from('<H',img,pe+6)[0]; s=pe+24+struct.unpack_from('<H',img,pe+20)[0]
    for i in range(n):
        q=s+40*i; nom=bytes(img[q:q+8]).rstrip(b'\0')
        if nom in(b'.text',b'.data'):
            vs=struct.unpack_from('<I',img,q+8)[0]; L.append((q+8,struct.pack('<I',vs),struct.pack('<I',(vs+0xfff)&~0xfff)))
    return sorted(L)
if __name__=='__main__':
    img=open(sys.argv[1],'rb').read(); print(',\n'.join("    @(0x%x, '%s', '%s')"%(o,a_.hex(),b.hex()) for o,a_,b in liste(img)))
