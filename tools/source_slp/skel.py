import struct,json,os,sys
G=os.path.expanduser("~/mnt/Alekhine's Gun/Players/Animation/"); V=os.path.expanduser('~/mnt/AG_Tools/MoT_vers_AG/_vieux/')
def lire(f):
    F=open(f,'rb'); h=F.read(13); n=struct.unpack_from('<I',h,8)[0]; R=[]
    for i in range(n):
        p=F.tell(); s=b''
        while True:
            c=F.read(1)
            if c in(b'\0',b''): break
            s+=c
        v=struct.unpack('<7f',F.read(28)); w=struct.unpack('<i',F.read(4))[0]; a=struct.unpack('<I',F.read(4))[0]; F.seek(16*a,1); r=struct.unpack('<I',F.read(4))[0]; F.seek(20*r,1); R.append([s.decode('latin1'),list(v),[w,a,r],p])
    return R,F.tell()
a,e=lire(G+'gsoldier.skl'); J=json.load(open(V+'os_ag.json')); print(len(a),e,[x[:3]==y[:3] for x,y in zip(a,J)].count(True),J[1],a[1])
s,e=lire(G+'semen.skl'); print(len(s),e,os.path.getsize(G+'semen.skl')); json.dump(s,open(V+'os_joueur.json','w'))
na=[x[0] for x in a]; ns=[x[0] for x in s]; print('absents chez le joueur',[x for x in na if x not in ns]); print('en plus',[x for x in ns if x not in na])
