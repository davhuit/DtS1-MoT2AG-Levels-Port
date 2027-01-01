import sys; sys.argv=['x']; sys.path.insert(0,'/tmp/ed')
from xa import *
import bisect
tx=bytes(IMG[0x1000:0x6c9000]); C={}
for m in re.finditer(rb'(?=[\xe8\xe9])',tx):
    o=m.start()
    if o+5<=len(tx):
        t=(o+0x1000+5+struct.unpack_from('<i',tx,o+1)[0])&0xffffffff
        C.setdefault(t+B,[]).append(o+0x1000+B)
def st(p):
    o=p-B
    if 0<o<len(IMG): return bytes(IMG[o:o+110]).split(b'\0')[0].decode('latin1')
def xr(v): return [m.start()+B for m in re.finditer(re.escape(struct.pack('<I',v)),bytes(IMG))]
if __name__=='__main__':
    for t in (0x666920,0x6669c0,0x666a00,0x87f960,0x87f9d0,0x87fb00,0x87fba0,0x87fcf0,0x874340,0x8745b0,0x874b40,0x874cc0,0x874ce0,0x87f710):
        c=C.get(t,[]); print(hex(t),len(c),[hex(x) for x in c[:14]])
    for v in (0xbc8500,0xbc8504,0xbcee44): x=xr(v); print(hex(v),len(x),[hex(a) for a in x[:40]])
    for v in (0xafbcc4,0xafbca8,0xafbce0,0xacb890,0xacad34): print(hex(v),st(v))
    pe=struct.unpack_from('<I',IMG,0x3c)[0]; print('DllChar',hex(struct.unpack_from('<H',IMG,pe+24+70)[0]),'relocs',struct.unpack_from('<II',IMG,pe+24+96+5*8))
    n=struct.unpack_from('<H',IMG,pe+6)[0]; s=pe+24+struct.unpack_from('<H',IMG,pe+20)[0]
    for i in range(n):
        q=s+40*i; print(IMG[q:q+8],[hex(x) for x in struct.unpack_from('<4I',IMG,q+8)],hex(struct.unpack_from('<I',IMG,q+36)[0]))
