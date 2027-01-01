import struct,re,sys
f=open('/mnt/user-data/uploads/Death to Spies Moment of Truth/Levels/Rolik_Kabinet/Rolik_Kabinet.SWD','rb').read()
def brushes(f):
    out=[]
    for h in re.finditer(rb'HSRB',f):
        o=h.start(); sz,n,ver=struct.unpack_from('<III',f,o+4)
        if not(0<n<20000 and sz<len(f)): continue
        p=o+16
        for m in re.finditer(rb'(....)(..)(models:[ -~]+?)\0',f[p:o+8+sz],re.S):
            q=p+m.end(); i,=struct.unpack('<I',m.group(1)); 
            out.append((i,m.group(3).decode(),q))
        return n,ver,sz,out
