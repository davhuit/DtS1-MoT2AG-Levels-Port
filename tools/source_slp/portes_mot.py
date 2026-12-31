from c import *
def portes_mot(f):
    c={t:c for t,_,c in chunks(f)}[b'HSRB']; R=[(m.start(),m.group()[:-1]) for m in re.finditer(rb'models:[ -~]{3,100}\.smf\0',c,re.I)]; O=[]
    for i,(a,n) in enumerate(R):
        e=R[i+1][0]-6 if i+1<len(R) else len(c); x=c[a+len(n)+1:e]; fl=u(x,8)
        if fl&0x400000 or b'ROOD' in x: O.append(dict(i=i,nom=n[7:],fl=fl,pos=struct.unpack_from('<3f',x,13),scl=struct.unpack_from('<3f',x,25),q=struct.unpack_from('<4f',x,37),x=x))
    return O
if __name__=='__main__':
    f=open("/mnt/user-data/uploads/Death to Spies Moment of Truth/Levels/ProjectY/ProjectY.SWD",'rb').read(); O=portes_mot(f); print(len(O),collections.Counter(o['nom'] for o in O))
    for o in O:
        x=o['x']; j=x.find(b'\x00\x00\x80\x3f',150); print(o['i'],o['nom'][-26:].decode(),hex(o['fl']),[round(v,1) for v in o['pos']],[round(v,2) for v in o['q']],len(x),x[177:].hex(' '))
