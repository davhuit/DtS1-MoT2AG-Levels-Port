import struct
def h(b,base=0):
    for i in range(0,len(b),32): print('%05x'%(base+i),b[i:i+32].hex(' ',4),''.join(chr(c) if 31<c<127 else '.' for c in b[i:i+32]))
