import sys,os,struct,capstone
B=open(os.path.expanduser("~/mnt/Alekhine's Gun/AlekhinesGun.exe"),'rb').read(); base=0x400000
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
def st(v):
    o=v-base
    if 0x6c9000<o<len(B):
        t=B[o:o+60].split(b'\0')[0]
        if len(t)>3 and all(31<c<127 for c in t): return repr(t.decode())
    return ''
def dd(a,b):
    for i in md.disasm(B[a-base:b-base],a):
        x=''
        for w in i.op_str.replace('[',' ').replace(']',' ').replace(',',' ').split():
            if w.startswith('0x') and len(w)>=8: x=st(int(w,16)) or x
        print(hex(i.address),i.mnemonic,i.op_str,x)
def refs(t):
    o=B.find(t); R=[]
    while o>=0:
        if B[o-1]==0:
            k=struct.pack('<I',o+base); j=B.find(k)
            while j>=0: R.append((hex(o+base),hex(j+base))); j=B.find(k,j+1)
        o=B.find(t,o+1)
    return R
