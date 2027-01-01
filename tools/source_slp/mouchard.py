"""Repliques de conversation -> journal + script du niveau, pour NOTRE COPIE d'AlekhinesGun.exe (pose au lancement par Surveiller_AG.ps1).
Le moteur appelle 0x57e7c0(nom du son) quand un personnage dit une replique (0x4398f5 et 0x45412d, esi = l'acteur, ai::Actor).
On passe avant par 0xac8cd0 : si le nom commence par "py_" : "Project Y : voix [nom] acteur" dans dts3.log (0x874e20), puis (acteur, nom) dans une file de 16 (0xbdea80 ; lu = 0xbdea60, ecrit = 0xbdea64).
AI.GetDebugPoint (jamais utilisee par les scripts) est remplacee par AI_Lire : rend (npc, nom) ou rien. python3 mouchard.py AlekhinesGun.exe  -> lignes @(adresse, avant, apres)"""
import sys,struct
B=open(sys.argv[1],'rb').read(); b=0x400000; A=0xac8cd0; P4=lambda v:struct.pack('<I',v); H=bytes.fromhex
LU,ECR,FILE=0xbdea60,0xbdea64,0xbdea80; FMT=b'Project Y : voix [%s] %s\0'
class Asm:
    def __init__(s,a): s.a=a; s.c=b''; s.L={}; s.R=[]
    def o(s,x): s.c+=H(x) if isinstance(x,str) else x
    def e(s,n): s.L[n]=len(s.c)
    def j(s,op,n): s.c+=H(op)+b'\0'; s.R.append((len(s.c)-1,n))
    def appel(s,op,cible): s.c+=H(op)+struct.pack('<i',cible-(s.a+len(s.c)+5))
    def fin(s):
        c=bytearray(s.c)
        for p,n in s.R: d=s.L[n]-p-1; assert -128<=d<128; c[p]=d&255
        return bytes(c)
def crochet(fmt):
    m=Asm(A); m.o('60 8b7c2424 8b07 25ffffff00 3d70795f00'); m.j('75','fin')
    m.o('8d4e0c 8b11 8b4204 ffd0 50 57'); m.o(b'\x68'+P4(fmt)); m.appel('e8',0x874e20); m.o('83c40c')
    m.o(b'\xa1'+P4(ECR)); m.o('89c1'); m.o(b'\x2b\x0d'+P4(LU)); m.o('83f910'); m.j('73','fin')
    m.o('83e00f'); m.o(b'\x89\x34\xc5'+P4(FILE)); m.o(b'\x89\x3c\xc5'+P4(FILE+4)); m.o(b'\xff\x05'+P4(ECR))
    m.e('fin'); m.o('61'); m.appel('e9',0x57e7c0); return m.fin()
def lire(a):
    m=Asm(a); m.o('56 89ce'); m.o(b'\xa1'+P4(LU)); m.o(b'\x3b\x05'+P4(ECR)); m.j('75','ok'); m.o('31c0 5e c3')
    m.e('ok'); m.o('83e00f'); m.o(b'\x8d\x04\xc5'+P4(FILE)); m.o('ff7004 8b10 83c204'); m.o(b'\xff\x05'+P4(LU))
    m.o('89f1'); m.appel('e8',0x8990b0); m.o('5a 89f1'); m.appel('e8',0x898f50); m.o('b802000000 5e c3'); return m.fin()
n=len(crochet(0)); AL=A+n; l=lire(AL); F=AL+len(l); code=crochet(F)+l+FMT
assert A+len(code)<0xac9000 and B[A-b:A-b+len(code)]==bytes(len(code))
P=[(A,bytes(len(code)),code)]
for s in(0x4398f5,0x45412d):
    v=b'\xe8'+struct.pack('<i',0x57e7c0-s-5); assert B[s-b:s-b+5]==v; P.append((s,v,b'\xe8'+struct.pack('<i',A-s-5)))
T=0xbac8d8; assert B[struct.unpack_from('<I',B,T-b)[0]-b:][:14]==b'GetDebugPoint\0' and B[T+4-b:T+8-b]==P4(0x423b60); P.append((T+4,P4(0x423b60),P4(AL)))
if __name__=='__main__':
    print(',\n'.join("    @(0x%x, '%s', '%s')"%(a-b,v.hex(),x.hex()) for a,v,x in P)); print('# fin',hex(A+len(code)),'AI_Lire',hex(AL))
    try:
        import capstone
        for i in capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32).disasm(code[:-len(FMT)],A): print('#',hex(i.address),i.mnemonic,i.op_str)
    except ImportError: pass
