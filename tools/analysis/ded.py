# desassembleur de l'editeur : ded.py debut fin
import pefile,struct,re,sys
from capstone import *
pe=pefile.PE('/mnt/user-data/uploads/AG_Tools/Editor/SmershEditor.exe'); I=bytes(pe.get_memory_mapped_image()); B=pe.OPTIONAL_HEADER.ImageBase; md=Cs(CS_ARCH_X86,CS_MODE_32); md.skipdata=True
imp={i.address:(i.name or b'ord%d'%(i.ordinal or 0)).decode() for d in pe.DIRECTORY_ENTRY_IMPORT for i in d.imports}
def cs(v):
    o=v-B
    if 0<o<len(I):
        s=I[o:o+80].split(b'\0')[0]
        if len(s)>3 and all(31<c<127 for c in s): return s.decode()
def dis(a,b):
    for i in md.disasm(I[a-B:b-B],a):
        s=''
        for h in re.findall(r'0x([0-9a-f]{6,8})',i.op_str):
            v=int(h,16); s+=' ; '+(imp.get(v) or cs(v) or '') if (imp.get(v) or cs(v)) else ''
        print(hex(i.address)[2:],i.mnemonic,i.op_str,s)
if __name__=='__main__':
    for a,b in zip(sys.argv[1::2],sys.argv[2::2]): print('-----',a); dis(int(a,16),int(b,16))
