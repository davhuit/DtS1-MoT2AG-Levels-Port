import struct,re,collections
u=lambda d,o:struct.unpack_from('<I',d,o)[0]
def chunks(d):
    o=8;R=[]
    while o<len(d): R.append((d[o:o+4],o,d[o+8:o+8+u(d,o+4)])); o+=8+u(d,o+4)
    return R
def dump(d,a,n):
    for i in range(a,min(a+n,len(d)),16): print('%6x'%i,d[i:i+16].hex(' ').ljust(48),''.join(chr(c) if 32<=c<127 else '.' for c in d[i:i+16]))
