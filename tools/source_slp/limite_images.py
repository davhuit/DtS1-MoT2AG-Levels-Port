"""Limite d'images par seconde, dans notre copie. Windows garde l'ecran a sa frequence (120) meme quand le jeu demande 60 ("optimisations du plein ecran"),
et la synchro verticale suit alors 120. Les images partent donc a intervalles reguliers de 1/F s (en retard de plus d'une image : on repart de maintenant)."""
from echelle_courte import asm,BASE
import struct
CAVE=0xac8c30; V=0xbdea40; APPEL=0x7f59d6; AFF=0x8ff1f0
def code():
    return asm(f'''
 pushfd
 pushad
 cmp dword ptr [{V+4}],0
 jne attente
 push {V+8}
 call dword ptr [0xac90b4]
 mov eax,[{V+8}]
 xor edx,edx
 div dword ptr [{CAVE}]
 mov [{V+4}],eax
attente:
 push {V+8}
 call dword ptr [0xac90b0]
 mov eax,[{V+8}]
 sub eax,[{V}]
 cmp eax,[{V+4}]
 jae fin
 push 0
 call dword ptr [0xac9150]
 jmp attente
fin:
 mov ecx,[{V}]
 add ecx,[{V+4}]
 sub eax,[{V+4}]
 cmp eax,[{V+4}]
 jb aheure
 mov ecx,[{V+8}]
aheure:
 mov [{V}],ecx
 popad
 popfd
 jmp {AFF}''',CAVE+16)
def patchs(F=60):
    z=struct.pack('<I12x',F)+code()   # periode = frequence du compteur / F; z+=b'\0'*(-len(z)%16)
    return [(CAVE,b'\0'*len(z),z),(APPEL,b'\xe8'+struct.pack('<i',AFF-APPEL-5),b'\xe8'+struct.pack('<i',CAVE+16-APPEL-5))]
if __name__=='__main__':
    from unicorn import *; from unicorn.x86_const import *
    for F,ecran,rendu in((60,120,.004),(60,60,.004),(60,120,.02),(75,120,.004)):
        d=bytearray(open("/mnt/user-data/uploads/Alekhine's Gun/AlekhinesGun.exe",'rb').read())
        for a,o,n in patchs(F): assert d[a-BASE:a-BASE+len(o)]==o,hex(a); d[a-BASE:a-BASE+len(n)]=n
        u=Uc(UC_ARCH_X86,UC_MODE_32); u.mem_map(BASE,0x900000); u.mem_write(BASE,bytes(d)); u.mem_map(0x10000000,0x100000); u.mem_write(V,b'\0'*16); T=[1000.]; img=[]; fr=10_000_000
        for i,imp in enumerate((0xac90b0,0xac90b4,0xac9150)): u.mem_write(imp,struct.pack('<I',0x10000000+16*i)); u.mem_write(0x10000000+16*i,b'\xc2\x04\0')
        def h(u,a,s,_):
            arg=lambda:struct.unpack('<I',u.mem_read(u.reg_read(UC_X86_REG_ESP)+4,4))[0]
            if a==0x10000000: T[0]+=1e-5; u.mem_write(arg(),struct.pack('<Q',int(T[0]*fr)))
            elif a==0x10000010: u.mem_write(arg(),struct.pack('<Q',fr))
            elif a==0x10000020: T[0]+=2e-4
            elif a==AFF: u.emu_stop()
        u.hook_add(UC_HOOK_CODE,h)
        for k in range(60):
            T[0]+=rendu; R=(0x11,0x22,0x33,0x44,0x55,0x66,0x77); regs=(UC_X86_REG_EAX,UC_X86_REG_EBX,UC_X86_REG_ECX,UC_X86_REG_EDX,UC_X86_REG_ESI,UC_X86_REG_EDI,UC_X86_REG_EBP)
            for r,v in zip(regs,R): u.reg_write(r,v)
            u.reg_write(UC_X86_REG_ESP,0x10080000); u.emu_start(APPEL,0)
            assert u.reg_read(UC_X86_REG_ESP)==0x1007fffc and tuple(u.reg_read(r) for r in regs)==R
            import math; T[0]=(math.floor(T[0]*ecran+1e-6)+1)/ecran; img.append(T[0])
        print('demande',F,'ecran',ecran,'rendu %d ms'%(rendu*1000),'->  %.2f images/s'%((len(img)-20)/(img[-1]-img[19])), 'ecarts',sorted({round((b-a)*1000,2) for a,b in zip(img[20:],img[21:])}))
    for a,o,n in patchs(): print(hex(a-BASE),o.hex()[:20],n.hex())
