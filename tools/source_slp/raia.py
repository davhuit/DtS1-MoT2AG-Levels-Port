import struct,re,sys
from pnj_lire import st,u
from ancre_ag import tete
F=lambda b,p,n:struct.unpack_from('<%df'%n,b,p)
def corps(b,p):
    """forme commune (AIArea, VectorMap, Path)"""
    r,p=tete(b,p); r['fl']=u(b,p); r['lmax'],r['lmin']=F(b,p+4,3),F(b,p+16,3); r['k']=b[p+28:p+40]; n=u(b,p+40); p+=44
    r['pts']=[F(b,p+12*i,3) for i in range(n)]; p+=12*n
    r['reg']=F(b,p,5); r['o']=b[p+20:p+22]; r['reg2']=F(b,p+22,1)[0]; t=u(b,p+26); p+=30
    r['tri']=[(struct.unpack_from('<3I',b,p+24*i),F(b,p+24*i+12,3)) for i in range(t)]; p+=24*t
    return r,p
if __name__=='__main__':
    b=open(sys.argv[1],'rb').read(); L=[m.start()-9 for m in re.finditer(rb'\x07\x00Path\d\d\x00',b)]
    A=[m.start()-11 for m in re.finditer(rb'(VectorMap|AIArea|Path)\d+\x00',b)]
    print(u(b,0),len(A),b[4:8].hex())
    for i in L:
        r,p=corps(b,i); s=min([x for x in A if x>i]+[len(b)]); z=b[p:s]
        print(r['nom'],hex(r['typ']),hex(r['v']),hex(r['fl']),r['k'].hex(),len(r['pts']),[tuple(round(c,2) for c in q) for q in r['pts']][:9],[round(x,3) for x in r['reg']],r['o'].hex(),r['reg2'],len(r['tri']),'reste',len(z))
        print('   ',z[:33].hex(' ',1)); w=z[33:]
        print('   ',[round(x,3) if abs(x)<1e5 and (abs(x)>1e-5 or x==0) else 'X' for x in F(w,0,len(w)//4)][:150], w[len(w)//4*4:].hex())
