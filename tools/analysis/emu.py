exec(open('/tmp/ed/e.py').read())
from unicorn import *; from unicorn.x86_const import *
D=bytes(IMG); mu=Uc(UC_ARCH_X86,UC_MODE_32); sz=(len(D)+0xffff)&~0xfff
mu.mem_map(B,sz); mu.mem_write(B,D); mu.mem_map(0x100000,0x20000); mu.mem_map(0x50000,0x1000)
def euler(x,y,z):
    sp=0x110000; mu.mem_write(sp,struct.pack('<IfffI',0x50000,x,y,z,0x118000)); mu.reg_write(UC_X86_REG_ESP,sp); mu.reg_write(UC_X86_REG_EDX,0x118000); mu.reg_write(UC_X86_REG_ECX,0x118000)
    mu.emu_start(0x491240,0x50000,0,20000); return struct.unpack('<4f',mu.mem_read(0x118000,16))
