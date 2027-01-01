"""Mouchard des conversations, pour NOTRE COPIE d'AlekhinesGun.exe (pose au lancement par Surveiller_AG.ps1).
Le moteur appelle 0x57e7c0(nom du son) quand un personnage dit une replique de conversation (0x4398f5 et 0x45412d, esi = l'acteur).
On passe avant par 0xac8cd0 : si le nom commence par "py_", on ecrit "Project Y : voix [nom] acteur" dans dts3.log (0x874e20 = ecriture du journal), puis on continue normalement.
python3 mouchard.py AlekhinesGun.exe  -> lignes @(adresse, avant, apres)"""
import sys,struct
B=open(sys.argv[1],'rb').read(); b=0x400000; A=0xac8cd0; rel=lambda d,c:struct.pack('<i',c-d-5)
fmt=b'Project Y : voix [%s] %s\0'
corps=bytes.fromhex('608b7c24248b0725ffffff003d70795f00'); suite=bytes.fromhex('8d4e0c8b118b4204ffd05057'); q=A+len(corps)+2+len(suite)
taille=len(suite)+5+5+3; fin=A+len(corps)+2+taille; F=fin+1+5
code=corps+b'\x75'+bytes([taille])+suite+b'\x68'+struct.pack('<I',F)+b'\xe8'+rel(q+5,0x874e20)+b'\x83\xc4\x0c'+b'\x61'+b'\xe9'+rel(fin+1,0x57e7c0)+fmt
assert A+len(code)<0xac9000 and B[A-b:A-b+len(code)]==bytes(len(code))
P=[(A,bytes(len(code)),code)]
for s in(0x4398f5,0x45412d):
    v=b'\xe8'+rel(s,0x57e7c0); assert B[s-b:s-b+5]==v,hex(s); P.append((s,v,b'\xe8'+rel(s,A)))
if __name__=='__main__':
    print(',\n'.join("    @(0x%x, '%s', '%s')"%(a-b,v.hex(),n.hex()) for a,v,n in P))
    try:
        import capstone
        for i in capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32).disasm(code[:-len(fmt)],A): print('#',hex(i.address),i.mnemonic,i.op_str)
        print('# fmt',hex(F),code[F-A:][:12])
    except ImportError: pass
