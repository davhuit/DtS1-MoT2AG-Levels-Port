import collections,statistics as st,sys
import wp_ag,verif_tagp,y2
from pnj_lire import u
def W(n): return wp_ag.lit(open(f'Level{n}_PYAW.bin','rb').read())[0]
D=collections.defaultdict(list)
for n in('02','11'):
    w0=W(n); b=open(f'bloc{n}_PGAT.bin','rb').read()
    R=[]; import re,struct
    from ancre_ag import tete
    from pnj_lire import props
    for m in re.finditer(b'RIAC|CAIR|TRLA|ITCS',b):
        pass
    for m in re.finditer(re.escape(struct.pack('<II',1,0x101)),b):
        q=m.start()
        try:
            r,p=tete(b,q+4); r['typ']=1; p+=4; r['type']=b[p+4:p+8][::-1]; _,r['pr'],p=props(b,p+8); k=u(b,p); r['w']=b[p+4:p+3+k].decode('latin1') if k<20 else '?'
        except Exception as e: continue
        R.append(r)
    print(n,len(R),collections.Counter(r['type'] for r in R))
    for r in R:
        if r['typ']!=1: continue
        pr={x[3]:x[4] for x in r['pr']}; p=r['pos']
        z=[w for w in w0 if w['min'][0]<=p[0]<=w['max'][0] and w['min'][2]<=p[2]<=w['max'][2] and w['min'][1]-8<=p[1]<=w['max'][1]]
        pp=min((w for w in w0 if abs(w['pos'][1]-p[1])<8),key=lambda w:(w['pos'][0]-p[0])**2+(w['pos'][2]-p[2])**2)
        D[pr.get('Animation Name','?'+str(r['type']))].append((n,round(p[1]-pp['pos'][1],2),'dans' if z else 'HORS',r['w'],pr.get('Use time')))
for k,v in sorted(D.items()): print(k,len(v),v[:7])
a=[x[1] for v in D.values() for x in v]; print(len(a),collections.Counter(round(x,1) for x in a).most_common(20))
