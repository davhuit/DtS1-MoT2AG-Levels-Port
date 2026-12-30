import pefile,struct,re
from capstone import *
P='/mnt/user-data/uploads/AG_Tools/Editor/SmershEditor.exe'
pe=pefile.PE(P); IMG=pe.get_memory_mapped_image(); B=pe.OPTIONAL_HEADER.ImageBase
md=Cs(CS_ARCH_X86,CS_MODE_32)
t=pe.sections[0]; TS=B+t.VirtualAddress; TE=TS+t.Misc_VirtualSize
