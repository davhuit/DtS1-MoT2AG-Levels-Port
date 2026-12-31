from salle import *
import pickle
S={}
c=bloc(F,b'HSRB'); Z=motzones(open('visa.bin','rb').read()); import json; L=json.load(open('liens.json')); fs={os.path.basename(f)[:-4].lower():f for f in glob.glob('/tmp/smf/ProjectY/*')}
ms=list(re.finditer(rb'models:([ -~]{3,100})\.smf\0',c,re.I)); R=[]
for i,(n,l,_) in L.items():
    if n not in fs: continue
    e=ms[int(i)].end(); pos=np.array(struct.unpack_from('<3f',c,e+13)); A=rot(struct.unpack_from('<4f',c,e+37)); V,N,T,U,_=smf(fs[n]); w=V@A.T+pos; P,M,K=raster(w,N@A.T,T,U,192)
    G=2*np.asarray(Image.open('/tmp/lm/%s_0.png'%l).convert('RGB').resize((192,192),Image.BOX)).astype(float)/255; B=lampes(P,M); cc=w.mean(0)
    z=[a for a,*_ in Z if all(min(v[k] for v in a['bsp']['V'])-3<=cc[k]<=max(v[k] for v in a['bsp']['V'])+3 for k in range(3))][0]; a=np.array([x/255 for x in z['amb'][:3]][::-1]); ok=K&(G.mean(-1)>.06); R.append((n,z['name'].decode(),a,G[ok],B[ok]))
pickle.dump(R,open('/tmp/R.pkl','wb')); 
for n,z,a,G,B in R:
    o=[]
    for s in (1,1.2,1.4,1.6,1.8,2,2.4):
        b=np.minimum(a*s,1); g=np.clip(((G-B)*b).sum(-1)/(b*b).sum(),0,1); o.append(np.abs(np.minimum(g[:,None]*b+B,1)-np.minimum(G,1)).mean())
    print('%-24s %-10s amb %s med MoT %.2f  err '%(n[11:],z,a.round(2),np.median(G)),np.round(o,3))
