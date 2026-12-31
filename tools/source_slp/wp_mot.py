from wp_base import *
def lit(x):
    p=0x408; R=[]
    while p+20<=len(x):
        un,seq,fl,soi,z=struct.unpack_from('<5I',x,p); assert un==1 and seq==len(R),(hex(p),un,seq,len(R),x[p-8:p+40].hex(' ',4)); p+=20
        r=dict(seq=seq,fl=fl,soi=soi,z=z,pos=struct.unpack_from('<3f',x,p),min=struct.unpack_from('<3f',x,p+12),max=struct.unpack_from('<3f',x,p+24)); p+=36
        r['a']=u(x,p); f=x[p+4]; p+=5; r['feu']=None
        if f: r['feu']=struct.unpack_from('<3fI',x,p); p+=16
        r['c']=x[p]; k=u(x,p+1); p+=5; r['l']=[u(x,p+4*j) for j in range(k)]; p+=4*k; R.append(r)
    return R,p
if __name__=='__main__':
    x=open('mot_PYAW.bin','rb').read(); R,p=lit(x); print(len(R),hex(p),hex(len(x))); C=collections.Counter
    print(C(hex(r['fl']) for r in R),C(r['z'] for r in R),C(r['a'] for r in R),C(r['c'] for r in R),C(r['soi']>>24 for r in R)); S={r['soi']:i for i,r in enumerate(R)}; print('soi uniques',len(S)); L=[l for r in R for l in r['l']]; print('liens',len(L),'inconnus',sum(l not in S for l in L)); E={(r['soi'],l) for r in R for l in r['l']}; print('sans retour',sum((b,a) not in E for a,b in E)); print(C(r['feu'][3] for r in R if r['feu']))
    for r in [r for r in R if r['fl'] not in(2,0x22)][:3]+[r for r in R if r['fl']==0x22][:2]: print(r)
