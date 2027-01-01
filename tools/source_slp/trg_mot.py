import os,struct,json
b=open(os.path.expanduser('~/mnt/Death to Spies Moment of Truth/Levels/ProjectY/ProjectY.SWD'),'rb').read()
p=0x3267797+4; n=21; p=p+4+4+4-4+4-4  # apres taille,nb,version
p=0x3267797+4+4-4+4+4-0
L=[]
p=0x3267797+12
def s():
    global p
    k=struct.unpack_from('<H',b,p)[0]; t=b[p+2:p+2+k-1].decode('cp1251') if k else ''; p+=2+k; return t
for i in range(n):
    ty=struct.unpack_from('<I',b,p)[0]; f=struct.unpack_from('<13f',b,p+4); p+=56
    r=dict(ty=ty,pos=f[:3],z=f[3],nor=f[4:7],mn=f[7:10],mx=f[10:13]); r['nom'],r['classe'],r['lua'],r['cmd']=s(),s(),s(),s(); r['uid']=b[p:p+4][::-1].decode('latin1'); p+=4; L.append(r)
    print(r['nom'],r['classe'],r['cmd'],repr(r['uid']),[round(x,1) for x in r['pos']],'n',[round(x,2) for x in r['nor']],'taille',[round(a-c,1) for a,c in zip(r['mx'],r['mn'])])
json.dump(L,open(os.path.expanduser('~/w/trg_mot.json'),'w')); print(hex(p),b[p:p+200])
