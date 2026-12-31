from pnj_lire import *
def mot(b):
    p=8; n=u(b,p); p+=4; R=[]
    for i in range(n):
        r={'typ':struct.unpack_from('<I',b,p)[0]}
        R.append(r); break
    # l'entete varie : on ancre sur chaque YTNE, la classe est la chaine juste avant
    i=8; R=[]
    while True:
        a=b.find(b'YTNE',i)
        if a<0: break
        L=u(b,a+4); r={}
        for k in range(4,80):
            if a-k-2>=0 and struct.unpack_from('<H',b,a-k-2)[0]==k and b[a-1]==0 and b[a-k:a-1].find(b'\0')<0: r['cls']=b[a-k:a-1].decode(); break
        p=a+8; r['nom'],p=st(b,p); r['fl']=u(b,p); p+=4
        r['pos']=struct.unpack_from('<3f',b,p); r['scl']=struct.unpack_from('<3f',b,p+12); r['q']=struct.unpack_from('<4f',b,p+24); p+=40
        r['tete']=b[p:p+28].hex()
        q=b.find(b'PTd\0',p,a+8+L); r['props']=[];r['job']='';r['jp']=[]
        if q>0:
            r['mid']=b[p:q].hex(); h=u(b,q+4); m=u(b,q+8); q0=q
            _,r['props'],q=pr(b,q); r['job'],q=st(b,q); r['reste']=b[q:q+12]
            if b[q:q+4]==b'PTd\0': _,r['jp'],q=pr(b,q)
            r['fin']=b[q:a+8+L]
        R.append(r); i=a+8+L
    return R
def pr(b,p):
    h=u(b,p+4); n=u(b,p+8); return props(b[:p]+b'PTf\0'+b[p+4:],p,False)
if __name__=='__main__':
    R=mot(open('enty_mot.bin','rb').read()); print(len(R),Counter(r['cls'] for r in R)); print({len(r.get('mid','')) for r in R},{r.get('mid') for r in R}); print({r.get('fin') for r in R})
    for r in R:
        P={x[3]:x[4] for x in r['props']}; J={x[3]:x[4] for x in r['jp']}
        print(r['nom'],[round(x,1) for x in r['pos']],[round(x,2) for x in r['q']],P.get('AI_Form'),P.get('EquipmentPack'),{k:P.get(k) for k in('Caska','Kepka','Furajka')} ,r['job'],'|',J.get('Animation name'),J.get('Is sleeping'),J.get('Connected actor'),[J.get('AnchorQueue%d'%i) for i in range(9) if J.get('AnchorQueue%d'%i)],{k:v for k,v in J.items() if k.startswith('Animation name ')})
