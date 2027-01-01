"""Verre deformant : MoT prend la force de la refraction dans SpecularStrength, Alekhine dans MatConstant 0 (absent = 0 = vitre invisible). On recopie la valeur.
python3 verre.py <dossier Alekhine's Gun> <dossier de sauvegarde>"""
import sys,os,json,struct,shutil
I=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[I]
import sdvs
G,SV=sys.argv[1:3]; n=0
ours={o['n'] for o in json.load(open(I+'/decor_mot.json'))['O']}
for d_ in ('Indoor/Glass/lab','Indoor/Doors/lab','Indoor/Details/lab','Indoor/Devices/lab'):
    for f in sorted(os.listdir(G+'/Models/'+d_)):
        if not f.lower().endswith('.smf'): continue
        p=G+'/Models/'+d_+'/'+f; d=open(p,'rb').read()
        if b'Refract' not in d: continue
        e,t=sdvs.smf(d); h,r,_=sdvs.lire(t); fait=[]
        for s in r[3]:
            for m in s[3]:
                at={a.lower():v for a,v in m[2]}
                if at.get(b'shaderfx',[(0,b'')])[0][1].lower()==b'refract' and b'matconstant' not in at:
                    k=struct.unpack('<f',at[b'specularstrength'][0][1])[0] if b'specularstrength' in at else .09; m[2].append((b'MatConstant',[(3,struct.pack('<I',0))]+[(1,struct.pack('<f',v)) for v in(k,0,0,0)])); fait.append(round(k,3))
        if not fait: print('deja fait ou rien',d_,f); continue
        d3=sdvs.remettre(d,sdvs.ecrire(h[0],r)); e2,t2=sdvs.smf(d3); assert sdvs.lire(t2)[1]==r and sdvs.lire(t2)[2]==len(t2) and d3[:e]==d[:e]
        q=os.path.join(SV,d_,f); os.makedirs(os.path.dirname(q),exist_ok=True)
        if not os.path.exists(q): shutil.copyfile(p,q)
        open(p,'wb').write(d3); n+=1; print(d_,f,fait,'dans le niveau' if (d_.replace('/','\\')+'\\'+f).lower() in ours else '-')
print(n,'modeles')
