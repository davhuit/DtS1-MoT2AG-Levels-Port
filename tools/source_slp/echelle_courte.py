# Petites echelles : l'animation de depart (Ladder_Bottom) finit deja au-dessus du point d'arrivee.
# On la coupe K images apres le debut de la montee, puis on enchaine l'arrivee gauche avec un fondu.
from keystone import Ks,KS_ARCH_X86,KS_MODE_32
import struct
BASE=0x400000; CAVE=0xac8ac0; DRAP=0xbdea20; DRAP2=0xbdea24   # zone inscriptible libre
K=6.0; MARGE=16.0; FONDU=0.4
ks=Ks(KS_ARCH_X86,KS_MODE_32)
def asm(s,a): return bytes(ks.asm(s,a)[0])
CONST=struct.pack('<fff4xdd',K,MARGE,FONDU,-1e9,0.0)          # CAVE+0 K, +4 marge, +8 fondu, +16 limite
k,mg,fo,bas=CAVE,CAVE+4,CAVE+8,CAVE+16
P={}
adr=CAVE+32
def bloc(nom,s):
    global adr
    c=asm(s,adr); P[nom]=(adr,c); adr=(adr+len(c)+15)&~15
# 1) fin du reglage du depart de montee ; eax = images de montee (41) ; echelle = [esp+0x78]
bloc('depart',f'''
 mov dword ptr [esi+0x4d8],3
 mov dword ptr [{DRAP}],0
 mov dword ptr [{DRAP2}],0
 mov ecx,[esp+0x78]
 mov edx,[ecx+0x104]
 fld dword ptr [ecx+4]
 fmul dword ptr [{0xacb0f0 if 0 else 'DEMI'}]
 fadd dword ptr [edx+0x34]
 fsub dword ptr [{mg}]
 fld dword ptr [esi+0x4b8]
 fcomip st(0),st(1)
 fstp st(0)
 jbe fin
 push eax
 fld dword ptr [{k}]
 fidiv dword ptr [esp]
 fld dword ptr [esi+0x4b4]
 fsub dword ptr [esi+0x4c0]
 fmul st(0),st(1)
 fadd dword ptr [esi+0x4c0]
 fstp dword ptr [esi+0x4b4]
 fld dword ptr [esi+0x4b8]
 fsub dword ptr [esi+0x4c4]
 fmul st(0),st(1)
 fadd dword ptr [esi+0x4c4]
 fstp dword ptr [esi+0x4b8]
 fld dword ptr [esi+0x4bc]
 fsub dword ptr [esi+0x4c8]
 fmul st(0),st(1)
 fadd dword ptr [esi+0x4c8]
 fstp dword ptr [esi+0x4bc]
 fdivr dword ptr [esi+0x4d4]
 fstp dword ptr [esi+0x4d4]
 pop eax
 mov [{DRAP}],esi
fin:
 ret'''.replace('DEMI',hex(CAVE+24)))
CONST=CONST[:24]+struct.pack('<f4x',0.5)
# 2) fin du depart : ne pas lancer la boucle si on enchaine l'arrivee
bloc('boucle',f'''
 cmp [{DRAP}],esi
 jne normal
 mov al,1
 ret 0x20
normal:
 jmp 0x70eaa0''')
# 3) test d'arrivee : reussi d'office
bloc('limite',f'''
 cmp [{DRAP}],esi
 jne normal
 mov dword ptr [{DRAP}],0
 mov [{DRAP2}],esi
 movsd xmm1,qword ptr [{bas}]
 ret
normal:
 subsd xmm1,qword ptr [0xb06b80]
 ret''')
# 4) choix de l'arrivee : toujours la gauche (drapeaux du processeur gardes)
bloc('choix',f'''
 pushfd
 mov eax,0x26
 cmp [{DRAP2}],esi
 jne fin
 mov eax,0x2a
fin:
 popfd
 ret''')
# 5) fondu de l'arrivee : 0 partout (deja en place), FONDU sur les petites
bloc('fondu',f'''
 cmp [{DRAP2}],esi
 jne normal
 mov dword ptr [{DRAP2}],0
 fld dword ptr [{fo}]
 ret
normal:
 fldz
 ret''')
def patchs():
    z=bytearray(adr-CAVE); z[:32]=CONST
    for a,c in P.values(): z[a-CAVE:a-CAVE+len(c)]=c
    L=[(CAVE,b'\0'*len(z),bytes(z))]
    for a,avant,nom in((0x6dd560,'c786d804000003000000','depart'),(0x6e08f2,'e8a9e10200','boucle'),(0x6d96d4,'f20f5c0d806bb000','limite'),(0x6d9ac4,'b826000000','choix'),(0x6da1d0,'d9ee90909090','fondu')):
        av=bytes.fromhex(avant); L.append((a,av,b'\xe8'+struct.pack('<i',P[nom][0]-a-5)+b'\x90'*(len(av)-5)))
    return L
if __name__=='__main__':
    for a,o,n in patchs(): print("    @(0x%x, '%s', '%s'),"%(a-BASE,o.hex(),n.hex()))
