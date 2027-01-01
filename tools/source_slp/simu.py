"""Deux fils simules (Unicorn) executent le VRAI code du jeu, entrelaces au hasard."""
import sys,random,struct
sys.argv=['x']; sys.path.insert(0,'/tmp/ed')
from heap import IMG,B,md
import verrou
from unicorn import *; from unicorn.x86_const import *
base=bytes(IMG); patch=verrou.construire(base)
HEAP,ST,OBJ,FIN=0x10000000,0x20000000,0x30000000,0x40000000
REGS=[UC_X86_REG_EAX,UC_X86_REG_EBX,UC_X86_REG_ECX,UC_X86_REG_EDX,UC_X86_REG_ESI,UC_X86_REG_EDI,UC_X86_REG_EBP,UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EFLAGS]
class Mort(Exception): pass
class M:
    def __init__(s,corr,rng):
        s.u=Uc(UC_ARCH_X86,UC_MODE_32); u=s.u; s.r=rng
        u.mem_map(B,(len(base)+0xfff)&~0xfff); u.mem_write(B,base)
        if corr:
            for v,b in patch: u.mem_write(v,b)
        u.mem_map(HEAP,0x200000); u.mem_map(ST,0x100000); u.mem_map(OBJ,0x1000); u.mem_map(FIN,0x1000)
        for k,n in enumerate((0xac9020,0xac9024)): u.mem_write(n,struct.pack('<I',FIN+0x100+0x10*k))
        s.prop=None; s.prof=0; s.ctx=[None,None]; s.t=0; s.attend=False
    def g(s,r): return s.u.reg_read(r)
    def rd(s,a): return struct.unpack('<I',s.u.mem_read(a,4))[0]
    def pas(s,t):
        """une instruction du fil t ; rend eax quand l'appel est fini"""
        u=s.u; eip=s.g(UC_X86_REG_EIP)
        if eip in(FIN+0x100,FIN+0x110):
            esp=s.g(UC_X86_REG_ESP)
            if eip==FIN+0x100:
                if s.prof and s.prop!=t: return None      # attend
                s.prop=t; s.prof+=1
            else:
                assert s.prop==t; s.prof-=1
            u.reg_write(UC_X86_REG_EIP,s.rd(esp)); u.reg_write(UC_X86_REG_ESP,esp+8); return None
        if eip==0x874fe0: raise Mort('assert du jeu')
        if eip==0xa5a4f6: raise Mort('abort : chaine de blocs corrompue')
        if eip==FIN: return s.g(UC_X86_REG_EAX)
        try: u.emu_start(eip,0xffffffff,count=1)
        except UcError as e: raise Mort('%s en %x'%(e,s.g(UC_X86_REG_EIP)))
        return None
    def prepare(s,t,f,ecx,args,edx=0):
        esp=ST+0x40000*(t+1)
        d=struct.pack('<%dI'%(1+len(args)),FIN,*args); esp-=len(d)+64; s.u.mem_write(esp,d)
        for r in REGS[:7]: s.u.reg_write(r,0)
        s.u.reg_write(UC_X86_REG_ECX,ecx); s.u.reg_write(UC_X86_REG_EDX,edx); s.u.reg_write(UC_X86_REG_ESP,esp); s.u.reg_write(UC_X86_REG_EIP,f); s.u.reg_write(UC_X86_REG_EFLAGS,2)
    def seul(s,f,ecx,args,edx=0):
        s.prepare(0,f,ecx,args,edx)
        for _ in range(200000):
            r=s.pas(0)
            if r is not None: return r
        raise Mort('boucle sans fin')
    def sauve(s): return [s.g(r) for r in REGS]
    def remet(s,c):
        for r,v in zip(REGS,c): s.u.reg_write(r,v)
    def deux(s,prog0,prog1,maxi=400000):
        """prog : generateurs qui donnent (f,ecx,args) et recoivent eax"""
        G=[prog0,prog1]; C=[None,None]
        for t in(0,1): s.prepare(t,*next(G[t])); C[t]=s.sauve()
        vivant=[1,1]; t=0; s.remet(C[0])
        for _ in range(maxi):
            if not any(vivant): return
            if s.r.random()<.08 or not vivant[t]:
                C[t]=s.sauve(); t=1-t if vivant[1-t] else t; s.remet(C[t])
            r=s.pas(t)
            if r is not None:
                try: s.prepare(t,*G[t].send(r))
                except StopIteration: vivant[t]=0
        raise Mort('boucle sans fin')
