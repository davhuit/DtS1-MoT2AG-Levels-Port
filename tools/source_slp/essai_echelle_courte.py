import struct
from unicorn import *; from unicorn.x86_const import *
from echelle_courte import *
def lance(h,court,verbeux=True):
    d=bytearray(open("/mnt/user-data/uploads/Alekhine's Gun/AlekhinesGun.exe",'rb').read())
    d[0x2da1d0:0x2da1d6]=bytes.fromhex('d9ee90909090')
    for a,o,n in patchs():
        assert d[a-BASE:a-BASE+len(o)]==o,hex(a); d[a-BASE:a-BASE+len(n)]=n
    u=Uc(UC_ARCH_X86,UC_MODE_32); u.mem_map(BASE,0x900000); u.mem_write(BASE,bytes(d)); u.mem_map(0x10000000,0x100000)
    F=lambda a:round(struct.unpack('<f',u.mem_read(a,4))[0],4); W=lambda a,*v:u.mem_write(a,struct.pack('<%df'%len(v),*v)); D=lambda a,v:u.mem_write(a,struct.pack('<I',v))
    u.mem_write(0xbdea20,b'\0'*8)
    esi=0x10001000; lad=0x10002000; mat=0x10003000; ch=0x10004000; esp=0x10080000
    R=u.reg_write; G=u.reg_read
    R(UC_X86_REG_ESI,esi); R(UC_X86_REG_EAX,83); R(UC_X86_REG_EBP,0x10005000); W(0x1000502c,30.)
    sol=10.06; haut=9.55+h; D(lad+0x104,mat); W(lad+4,h); W(mat+0x34,9.55+h/2)
    W(esi+0x4b4,5.,sol+10.4,7.); W(esi+0x4c0,4.,sol,6.)
    R(UC_X86_REG_XMM0,struct.unpack('<Q',struct.pack('<d',1.))[0])
    R(UC_X86_REG_ESP,esp); D(esp+0x74,lad)
    u.emu_start(0x6dd52a,0x6dd574)
    r=dict(h=h,y=[F(esi+0x4b4+4*i) for i in range(3)],seuil=round(haut-18.5,2),v=F(esi+0x4d4),n=struct.unpack('<I',u.mem_read(esi+0x4d8,4))[0]); assert G(UC_X86_REG_ESP)==esp
    drap=struct.unpack('<I',u.mem_read(0xbdea20,4))[0]; assert (drap==esi)==court,(h,hex(drap))
    # boucle
    vus=[]; u.hook_add(UC_HOOK_CODE,lambda u,a,s,_:(vus.append(a),u.emu_stop()) if a==0x70eaa0 else None)
    R(UC_X86_REG_ESP,esp-0x20); R(UC_X86_REG_EAX,0); u.emu_start(0x6e08f2,0x6e08fc,count=50)
    if court: assert not vus and G(UC_X86_REG_ESP)==esp and G(UC_X86_REG_EAX)&255==0
    else: assert vus
    # limite
    R(UC_X86_REG_ESP,esp); D(esi+0x1a8,ch); D(ch+0x34,0x10006000); D(esi+0x510,lad); W(0x1000600c,r['y'][1]); W(esp+0x34,0.1)
    R(UC_X86_REG_XMM4,struct.unpack('<Q',struct.pack('<d',.5))[0])
    u.emu_start(0x6d968d,0x6d96e8); u.emu_start(0x6d96e8,0,count=1); r['arrive']=G(UC_X86_REG_EIP)==0x6d96ee
    # choix
    for ph in(.1,.578,.95):
        R(UC_X86_REG_XMM0,struct.unpack('<I',struct.pack('<f',ph))[0]); R(UC_X86_REG_ESP,esp); D(esp+0x2c,0)
        u.emu_start(0x6d9aab,0x6d9ad0); r['anim%.2f'%ph]=hex(G(UC_X86_REG_EAX)); assert G(UC_X86_REG_ESP)==esp
    # fondu
    R(UC_X86_REG_EAX,77); u.emu_start(0x6da1d0,0x6da1d6); R(UC_X86_REG_ESP,esp)
    u.mem_write(0x10070000,bytes.fromhex('d91d00000710')); u.emu_start(0x10070000,0x10070006); r['fondu']=F(0x10070000); assert G(UC_X86_REG_EAX)==77 and G(UC_X86_REG_ESP)==esp
    assert u.mem_read(0xbdea20,8)==(b'\0'*8 if court else u.mem_read(0xbdea20,8)); print(r)
lance(23.9,True); lance(28.72,False); lance(45,False)
