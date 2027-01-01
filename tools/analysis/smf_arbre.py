import struct,re
u=lambda d,p:struct.unpack_from('<I',d,p)[0]
def voir(d,a,e,k,out):
    p=a
    while p+8<=e:
        t=d[p:p+4]; n=u(d,p+4)
        if not all(65<=c<=90 or 48<=c<=57 or c==95 for c in t) or p+8+n>e: out.append((k,'?',p,e-p)); return
        out.append((k,t.decode(),p,n))
        if t in(b'BLOD',b'SMF1'): voir(d,p+(8 if t==b'BLOD' else 24),p+8+n,k+1,out)
        if t==b'NODE': voir(d,p+12 if d[p+8:p+12]!=b'MESH' else p+8,p+8+n,k+1,out)
        p+=8+n
