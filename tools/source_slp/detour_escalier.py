"""Le couple American_Officer01 + Scientist_24 reste a sa place de MoT ; ce sont les passants qui le contournent pour prendre l'escalier.
Points de passage (bloc PYAW) : le point devant l'escalier (WayPoint_1240) et ses voisins passent a gauche du scientifique, et les liens qui traversent le couple sont enleves.
Tolerance de 2,5 m pour qu'un petit choc ne les renvoie pas a leur place au lieu de parler (aussi AmericanOfficer03).
python3 detour_escalier.py ProjectY_serrures1.slp sortie.slp"""
import struct,sys,math,heapq
import pnj,pnj_lire as L,wp_ag
from y2 import blocs
P=struct.pack; TOL=25.; QUI=('American_Officer01','Scientist_24','AmericanOfficer03')
DEPLACE={'WayPoint_1240':(-166.,207.5),'WayPoint_1769':(-172.,228.),'WayPoint_1768':(-166.5,237.5)}
COUPLE=(-1.,0.,1.9)   # 20 cm : juste de quoi laisser passer quelqu'un au pied de l'escalier
COUPE=[(1240,1769),(1240,1292),(1292,1769),(1292,1768),(1292,1771)]; AJOUTE=[(1240,1272)]
def wayp(c):
    R,fin=wp_ag.lit(c); N={r['nom']:r for r in R}; w=lambda k:N['WayPoint_%d'%k]; out=b''
    moins={(w(a)['id'],w(b)['id']) for a,b in COUPE}; moins|={(b,a) for a,b in moins}; plus={(w(a)['id'],w(b)['id']) for a,b in AJOUTE}; plus|={(b,a) for a,b in plus}; n=0
    for r in R:
        x=c[r['s']:r['e']]
        if r['nom'] in DEPLACE:
            X,Z=DEPLACE[r['nom']]; y=r['pos'][1]; o=7+len(r['nom'])+1+8; dx,dz=X-r['pos'][0],Z-r['pos'][2]; x=bytearray(x)
            assert struct.unpack_from('<3f',x,o)==r['pos']; struct.pack_into('<3f',x,o,X,y,Z); struct.pack_into('<3f',x,o+40+48,X,y,Z)
            b=r['bb']; struct.pack_into('<6f',x,o+104,b[0]+dx,b[1],b[2]+dz,b[3]+dx,b[4],b[5]+dz)
            q=o+132+13; mi,ma=list(r['min']),list(r['max']); mi[0],ma[0]=X-4,X+4; mi[2],ma[2]=Z-4,Z+4; struct.pack_into('<3f3f',x,q,*mi,*ma); x=bytes(x)
        li=[l for l in r['l'] if (r['id'],l[0]) not in moins]; n+=len(r['l'])-len(li); li+=[(b,9) for a,b in sorted(plus) if a==r['id']]
        if li!=r['l']: x=x[:len(x)-4-8*len(r['l'])-4]+P('<I',len(li))+b''.join(P('<II',*l) for l in li)+x[-4:]
        out+=x
    assert n==2*len(COUPE),n; out=c[:4]+out+c[fin:]; R2,_=wp_ag.lit(out); assert len(R2)==len(R); return out,R2
def main(e,s):
    d=open(e,'rb').read(); res=d[:8]; f=8; k=0
    for t,p,m in blocs(d):
        c=d[p+8:p+8+m]
        if t==b'PYAW': c,R=wayp(c)
        if t==b'YTNE':
            n=L.u(c,0); q=4; out=b''
            for _ in range(n):
                r,q=L.ent(c,q)
                if r['nom'] in QUI[:2]: r['pos']=tuple(a+b for a,b in zip(r['pos'],COUPLE))
                if r['nom'] in QUI: r['jp']=[(a[0],a[1],a[2],a[3],TOL if a[3]=='Spawn place return limit' else a[4]) for a in r['jp']]; k+=1
                out+=pnj.fiche(r)
            c=P('<I',n)+out+c[q:]
        res+=d[p:p+4]+P('<I',len(c))+c; f=p+8+m
    res+=d[f:]; assert k==3; open(s,'wb').write(res); print('ok',len(d),len(res)); return R
if __name__=='__main__':
    R=main(*sys.argv[1:3]); I={r['id']:r for r in R}; O,S=(-156,228.3),(-162.5,221.6)
    def seg(a,b,c):
        l=(b[0]-a[0])**2+(b[2]-a[2])**2 or 1; t=max(0,min(1,((c[0]-a[0])*(b[0]-a[0])+(c[1]-a[2])*(b[2]-a[2]))/l)); return math.hypot(a[0]+t*(b[0]-a[0])-c[0],a[2]+t*(b[2]-a[2])-c[1])
    E={tuple(sorted((r['id'],a))) for r in R for a,_ in r['l'] if a in I}
    print('liens a moins de 9 u du couple :',sorted((round(min(seg(I[a]['pos'],I[b]['pos'],O),seg(I[a]['pos'],I[b]['pos'],S)),1),I[a]['nom'][9:],I[b]['nom'][9:],[round(v) for v in I[a]['pos']],[round(v) for v in I[b]['pos']]) for a,b in E if abs(I[a]['pos'][1]+22)<5 and abs(I[b]['pos'][1]+22)<5 and min(seg(I[a]['pos'],I[b]['pos'],O),seg(I[a]['pos'],I[b]['pos'],S))<9))
    N={r['nom'][9:]:r['id'] for r in R}
    def path(s,t):
        D={s:0}; V={}; H=[(0,s)]
        while H:
            c,u=heapq.heappop(H)
            if u==t: break
            if c>D[u]: continue
            for v,_ in I[u]['l']:
                n=c+math.dist(I[u]['pos'],I[v]['pos']) if v in I else 9e9
                if n<D.get(v,9e9): D[v]=n; V[v]=u; heapq.heappush(H,(n,v))
        o=[t]
        while o[-1]!=s: o.append(V[o[-1]])
        return o[::-1]
    for a,b in(('1804','1628'),('1209','1628'),('1208','1628'),('1275','1628'),('1804','1209')):
        p=path(N[a],N[b]); print(a,'->',b,[I[x]['nom'][9:] for x in p],'passe a',round(min(min(seg(I[x]['pos'],I[y]['pos'],O),seg(I[x]['pos'],I[y]['pos'],S)) for x,y in zip(p,p[1:])),1))
