import sys; sys.path.insert(0,'/tmp/ed')
from e import *
def refs(s):
    out=[]
    for m in re.finditer(re.escape(s),IMG):
        a=B+m.start()
        for r in re.finditer(re.escape(struct.pack('<I',a)),IMG): out.append(B+r.start())
    return out
def dis(a,n=60):
    for i in md.disasm(bytes(IMG[a-B:a-B+n*8]),a):
        n-=1
        if n<0: break
        s=''
        for v in re.findall(r'0x([0-9a-f]{6,8})',i.op_str):
            o=int(v,16)-B
            if 0<=o<len(IMG) and int(v,16)>TE:
                x=bytes(IMG[o:o+70]).split(b'\0')[0]
                if len(x)>3 and all(31<c<127 for c in x): s=' ; '+x.decode()
        print(hex(i.address),i.mnemonic,i.op_str,s)
def start(a):
    while not (IMG[a-B-1] in (0xcc,0x90,0xc3) and IMG[a-B] in (0x55,0x53,0x56,0x57,0x51,0x83,0x81,0x6a,0x64,0x8b,0xa1)and IMG[a-B-2] in(0xcc,0x90,0,0x5b,0x5e,0x5f)): a-=1
    return a
