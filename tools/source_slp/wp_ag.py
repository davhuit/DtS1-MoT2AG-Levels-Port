from wp_base import *
def lit(x):
    p=4; R=[]
    for i in range(u(x,0)):
        assert u(x,p)==0x804,(i,hex(p),x[p-60:p+8].hex(' ',4)); r=dict(b=x[p+4],s=p); k=struct.unpack_from('<H',x,p+5)[0]; o=p+7+k; r['nom']=x[p+7:o-1].decode('latin1'); r['id'],r['n']=struct.unpack_from('<II',x,o); o+=8
        r['pos']=struct.unpack_from('<3f',x,o); r['scl']=struct.unpack_from('<3f',x,o+12); r['q']=struct.unpack_from('<4f',x,o+24); r['m']=struct.unpack_from('<16f',x,o+40); r['bb']=struct.unpack_from('<6f',x,o+104); r['col']=x[o+128:o+132].hex(); q=o+132
        r['v'],r['fl'],r['z']=struct.unpack_from('<III',x,q); r['c']=x[q+12]; r['min']=struct.unpack_from('<3f',x,q+13); r['max']=struct.unpack_from('<3f',x,q+25); q+=37
        r['sig']=x[q:q+4].hex(); r['f2']=u(x,q+4); nf=u(x,q+8); q+=12; r['feu']=[x[q+40*j:q+40*j+40].hex(' ',4) for j in range(nf)]; q+=40*nf
        r['b2']=x[q]; r['k3']=struct.unpack_from('<3f',x,q+1); nl=u(x,q+13); q+=17; assert nl<80,(i,nl,r); r['l']=[struct.unpack_from('<II',x,q+8*j) for j in range(nl)]; q+=8*nl; r['fin']=u(x,q); p=q+4; r['e']=p; R.append(r)
    return R,p
if __name__=='__main__':
    C=collections.Counter
    for f in('Level02_PYAW.bin','Level11_PYAW.bin'):
        x=open(f,'rb').read(); R,p=lit(x); print(f,len(R),p==len(x)); I={r['id']:r for r in R}
        for k in('b','col','v','fl','z','c','sig','f2','b2','k3','fin','q','scl'): print('  ',k,C(r[k] if not isinstance(r[k],tuple) else tuple(round(v,2) for v in r[k]) for r in R).most_common(7))
        print('  liens',C(b for r in R for _,b in r['l']),'inconnus',sum(a not in I for r in R for a,_ in r['l'])); E={(r['id'],a) for r in R for a,_ in r['l']}; print('  sans retour',sum((b,a) not in E for a,b in E),len(E)); print('  min',C(round(r['min'][1]-r['pos'][1],1) for r in R).most_common(3),C(round(r['max'][1]-r['pos'][1],1) for r in R).most_common(3),'feux',C(len(r['feu']) for r in R)); print('  bb',C(tuple(round(r['bb'][j]-r['pos'][j%3],1) for j in range(6)) for r in R).most_common(4))
        print('  ids n uniques',len(I),len({r['n'] for r in R}),'noms',len({r['nom'] for r in R}),[r['nom'] for r in R if not r['nom'].lower().startswith('way')][:10])
        for r in [r for r in R if r['fl']!=7 or r['z']][:4]: print('  ',{k:v for k,v in r.items() if k not in('m',)})
