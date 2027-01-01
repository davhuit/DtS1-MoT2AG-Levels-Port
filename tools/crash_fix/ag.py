import pefile,struct,re,glob
from capstone import *
P=glob.glob("/mnt/user-data/uploads/Alekhine*/AlekhinesGun.exe")[0]
pe=pefile.PE(P,fast_load=True); IMG=pe.get_memory_mapped_image(); B=pe.OPTIONAL_HEADER.ImageBase
D=bytes(IMG); md=Cs(CS_ARCH_X86,CS_MODE_32)
def cs(v):
    if 0<=v-B<len(D):
        e=D.find(b'\0',v-B); s=D[v-B:e]
        if 2<len(s)<110 and all(32<=q<127 for q in s): return s.decode()
def xref(a):
    return [B+m.start() for m in re.finditer(re.escape(struct.pack('<I',a)),D)]
def show(a,n):
    for x in list(md.disasm(D[a-B:a-B+n*8],a))[:n]:
        c=''
        for m in re.findall(r'0x[0-9a-f]{6}',x.op_str):
            s=cs(int(m,16)); 
            if s: c=' ; '+s
        print('%x %s %s%s'%(x.address,x.mnemonic,x.op_str,c))
