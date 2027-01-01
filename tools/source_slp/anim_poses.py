exec(open(__import__('os').path.expanduser('~/anim.py')).read().split("if __name__")[0].replace("if i<3: print","if 0: print"))
def charge(f,js):
    B,N=os_(f,js); o={}
    for n in N: v,pa,P,(d,q,r,fin),i=B[n]; o[n]=(v,pa,P,np.frombuffer(d,'<f4',r*5,q).reshape(-1,5))
    return o,N
def pose(B,N,f):
    W=[]
    for n in N:
        v,pa,P,Q=B[n]; k=lambda A,dft:np.array(A[max(0,np.searchsorted(A[:,0],f+.01,'right')-1),1:],float) if len(A) else np.array(dft)
        r,t=Rq(k(Q,v[3:])),k(P,v[:3])
        if pa>=0: R,T=W[pa]; r,t=R@r,R@t+T
        W.append((r,t))
    return W
def debut(f,nom):
    d=open(f,'rb').read(); n=nom.encode(); v2=d[4:6]==b'\0\2'; pat=(b'\x0c\0\0\0animation\0\0\0' if v2 else b'\x09\0\0\0animation')
    for m in re.finditer(re.escape(pat),d):
        L=struct.unpack_from('<I',d,m.end())[0]; s=d[m.end()+4:m.end()+4+L].split(b'\0')[0]
        if s==n:
            j=d.find(b'startFrame',m.end()); a=j+(12 if v2 else 10); return struct.unpack_from('<f',d,a+(4 if v2 else 8))[0]
A,NA=charge(G+'gsoldier.skl','ag'); AG=G+'gsoldier_animation.shadvs'
def bassin(W,N,l,r,av,noms):
    i=N.index; a,b=W[i(l)][1],W[i(r)][1]; m=(a+b)/2; c=a-b; return dict(b=m.round(2).tolist(),lacet=round(float(np.degrees(np.arctan2(c[2],c[0]))),1),**{n.split('_')[-1]+n[6:8]:W[i(n)][1].round(1).tolist() for n in noms})
out={}
L='Custom_HandsBack Custom_Guard2 Custom_HandSide Custom_CrossedHands Custom_Talk_Board1 Custom_Sit_Chair1 Custom_Sit_Chair2 Custom_Sit_Sofa_Armrest Custom_Sit_Sofa_Relax Custom_Sit_Sofa_Relax2 Custom_Sit_Sofa_Relax3 Custom_Sit_Sofa_Read Custom_Sit_Table_Read Custom_Sit_Table_Idle Custom_Sit_Table_Relax Custom_Sit_Boss Custom_Sit_L_Table_Idle'.split()
for n in L:
    f=debut(AG,n)
    if f is None: print(n,'absent'); continue
    W=pose(A,NA,f+1); out[n]=[[r.tolist(),t.tolist()] for r,t in W]; print(n,f,bassin(W,NA,'hgbip_L_Thigh_Help','hgbip_R_Thigh_Help',0,['hgbip_L_Foot','hgbip_R_Foot','hgbip_L_Hand','hgbip_R_Hand','hgbip_Head']))
f0=debut(G+'female_animation.shadvs','Custom_HandSide'); print('femme HandSide',f0); out['F_HandSide']=[[r.tolist(),t.tolist()] for r,t in pose(A,NA,(f0 or 0)+1)]
json.dump(out,open(V_+'poses.json','w'))
for s,js,an in (('gsoldier.skl','mot','animation.shadvs'),('gsoldie1.skl','motf','animatio1.shadvs')):
    X,N=charge(M+s,js)
    for n in ('Relaxed_Idle_Guard','Act_Sit_ChairElbow','Act_Ludoed_SitPood','Relaxed_Act_Sitting_Idle','Act_Rasplata_Reading','Act_Hotel_Gillet','Relaxed_Talk_3'):
        f=debut(M+an,n)
        if f is None: continue
        W=pose(X,N,f+1); print(js,n,f,bassin(W,N,'bone Hip L','bone Hip R',0,['bone Foot L','bone Foot R','bone Hand L','bone Hand R','bone Head']))
