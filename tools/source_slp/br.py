import sys; sys.path.insert(0,'/tmp/slp')
from c import *
def objs(c):
    # tete : type u32? ver u32, b0, nom, ptr, [calque], uid, chemin
    R=[]
    for m in re.finditer(rb'[ -~]{3,120}\.smf\0',c,re.I):
        if struct.unpack_from('<H',c,m.start()-2)[0]==len(m.group()): R.append((m.start(),m.group()[:-1]))
    return R
if __name__=='__main__':
    for fn in ('ProjectY.slp','Level02_Mole.slp','Level11_LivingTwice.slp'):
        c={t:c for t,_,c in chunks(open(fn,'rb').read())}[b'HSRB']; R=objs(c); print('=====',fn,len(R),c[:4].hex())
        D=[(i,a,n) for i,(a,n) in enumerate(R) if b'door' in n.lower()]; print(len(D),[n for _,_,n in D[:6]])
        k=0
        for i,a,n in D:
            e=R[i+1][0] if i+1<len(R) else len(c); L=e-a-len(n)
            if k<2 or (fn!='ProjectY.slp' and k<5): print('\n',n,'pos',a,'taille',L); dump(c,a-60,min(e-a+60,620)); k+=1
