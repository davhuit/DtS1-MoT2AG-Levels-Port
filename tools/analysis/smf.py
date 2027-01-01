import struct,re,sys
def hx(d,a,n):
    for i in range(a,a+n,16): print('   %06x '%i,d[i:i+16].hex(' '),''.join(chr(c) if 32<=c<127 else '.' for c in d[i:i+16]))
