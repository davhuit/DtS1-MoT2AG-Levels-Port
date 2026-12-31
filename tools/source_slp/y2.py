import struct,re,sys
def blocs(d):
    p=8;r=[]
    while p<len(d)-8:
        t=d[p:p+4]; n=struct.unpack_from('<I',d,p+4)[0]; r.append((t,p,n)); p+=8+n
    return r
