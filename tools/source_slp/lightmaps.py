"""Lightmaps MoT -> gris Alekhine. python3 lightmaps.py entree.slp sortie.slp dossier_tga motif_regex
gris = (2*lightmap MoT - lampes AG) projete sur la couleur d'ambiance de la zone (octets B,G,R,A), borne a [0,1]"""
from salle import *
from y2 import blocs
from scipy.ndimage import distance_transform_edt, gaussian_filter
import sys,json,visa
def charge(t):
    return {os.path.basename(f)[:-14]:np.asarray(Image.open(f).convert('RGB').resize((t,t),Image.BOX)).astype(float)/255 for f in sorted(glob.glob('/tmp/lm/*Lightmap_0.png'))}
def main(src,dst,out,motif,amb=None,T=512):
    AMB=json.load(open(amb)) if amb else {}   # zone -> facteur d'ambiance (ambiance.py)
    LM=charge(T); fs={os.path.basename(f)[:-4].lower():f for f in glob.glob('/tmp/smf/ProjectY/*')+glob.glob('/tmp/hall/[cl]*')}
    Z=motzones(open('/tmp/slp/visa.bin','rb').read()); d=bytearray(open(src,'rb').read()); os.makedirs(out,exist_ok=True)
    B={t:(p,n) for t,p,n in blocs(bytes(d))}; p,n=B[b'HSRB']; b=bytearray(d[p+8:p+8+n]); edits=[]; noms=[]; vus={}
    # lien exact pose -> lightmap, lu dans la carte de MoT (indice i32 en +57 apres le nom du modele, nombre d'images u32 en +53)
    c=bloc(F,b'HSRB'); sp=bloc(F,b'SPTL'); NL=[]; pp=16; LIEN=[]
    for _ in range(u(sp,4)):
        NL.append(re.search(rb'(laboratory_\w+?Lightmap(?:_sm)?|\w+)\0',sp[pp+8:pp+120]).group(1).decode()); pp+=8+u(sp,pp+4)
    for m in re.finditer(rb'models:([ -~]{3,100})\.smf\0',c,re.I):
        e=m.end()
        if u(c,e+53)>=1: LIEN.append((m.group(1).split(b'\\')[-1].decode().lower(),struct.unpack_from('<3f',c,e+13),NL[u(c,e+57)]))
    for m in re.finditer(rb'(?:[ -~]*\\)?([\w-]{3,60})\.smf\0',b,re.I):
        nom=m.group(1).decode(); 
        if nom.lower() not in fs or not re.fullmatch(motif,nom.lower()): continue
        e=m.end(); off=min((0,1),key=lambda o:abs(sum(x*x for x in struct.unpack_from('<4f',b,e+o+24))-1)); o=e+off
        pos=np.array(struct.unpack_from('<3f',b,o)); q=struct.unpack_from('<4f',b,o+24); fl,z,k=struct.unpack_from('<IBI',b,o+40); assert (z,k)==(0,0),(z,k)
        V,N,Tr,U,_=smf(fs[nom.lower()]); A=rot(q); w=V@A.T+pos; P,M,K=raster(w,N@A.T,Tr,U,T); L_=lampes(P,M); g0=np.minimum(L_[K].mean(-1)+.4,1)
        r=[]
        for l,L in LM.items():
            g=L.mean(-1); mm=g>.04; r.append(((mm&K).sum()/(mm|K).sum()+np.corrcoef(np.minimum(2*g[K],1),g0)[0,1],l))
        r.sort(reverse=True); vrai=[l for n_,p_,l in LIEN if n_==nom.lower() and max(abs(p_[i]-pos[i]) for i in range(3))<.5]; assert len(vrai)==1,(nom,vrai); r=[x for x in r if x[1]+'Lightmap'==vrai[0]]+[r[0]]; L=2*LM[r[0][1]]
        c=w.mean(0); zz=[a for a,*_ in Z if all(min(v[i] for v in a['bsp']['V'])-3<=c[i]<=max(v[i] for v in a['bsp']['V'])+3 for i in range(3))]
        a=np.array([x/255 for x in zz[0]['amb'][:3]][::-1]); a=np.minimum(a*AMB.get(zz[0]['name'].decode(),1),1); R=L-L_; g=np.clip((R*a).sum(-1)/(a*a).sum(),0,1)
        ok=K&(L.mean(-1)>.06); idx=distance_transform_edt(~ok,return_indices=True)[1]; g=g[idx[0],idx[1]]
        rendu=g[...,None]*a+L_; er=np.abs(np.minimum(rendu,1)-np.minimum(L,1))[ok]; av=np.abs(np.minimum(a+L_,1)-np.minimum(L,1))[ok]
        i=vus[nom]=vus.get(nom,0)+1; ln=nom+('' if i==1 else '_n%d'%i)+'Lightmap'
        print('%-28s <- %-28s %.2f (2e %.2f) zones %s amb %s gris moy %.2f sature %.0f%% ; ecart a MoT avant %.3f apres %.3f'%(nom,r[0][1],r[0][0],r[1][0],[x['name'].decode() for x in zz],np.round(a,2),g[ok].mean(),100*(g[ok]>=1).mean(),av.mean(),er.mean()))
        im=(g*255+.5).astype('u1'); h=struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,T,T,24,0x20); open(f'{out}/{ln}.tga','wb').write(h+np.repeat(im[...,None],3,2).tobytes())
        Image.fromarray(im).save(f'/tmp/prev_{ln}.png'); s=ln.encode()+b'\0'
        edits.append((o+40,struct.pack('<IBIH',fl|8,0,1,len(s))+s+struct.pack('<I',0))); noms.append(s)  # u32 final = indice de la Lightmap dans la liste
    for o,x in reversed(edits): b[o:o+9]=x
    pz,nz=B[b'ASIV']; vz=bytearray(d[pz+8:pz+8+nz]); faits=0
    for z_,*_ in Z:
        k=AMB.get(z_['name'].decode(),1)
        if k==1: continue
        nm=struct.pack('<IBH',0x804,0,len(z_['name'])+1)+z_['name']+b'\0'; at=[m.start() for m in re.finditer(re.escape(nm),vz)]; assert len(at)==1,(nm,at)
        x_,p2=visa.zone(vz,at[0]-4); assert x_['v']==0x118 and x_['fl']&4 and not x_['fl']&8; _,p2=visa.bsp(vz,p2); assert vz[p2:p2+4]==z_['amb'][:4],(vz[p2:p2+4],z_['amb'])
        for i in range(3): vz[p2+i]=min(255,round(vz[p2+i]*k))
        faits+=1
    print('zones eclaircies',faits)
    t=open('/tmp/slp/Level02_Mole.slp','rb').read(); q=t.find(b'hotel_indoor_nomer03Lightmap\0')+29; queue=bytearray(t[q:q+85]); struct.pack_into('<II',queue,0,T,T); struct.pack_into('<H',queue,77,0xffff)  # page ffff = pas encore rangee : force l'editeur a refaire les Lightmaps\\*.dds a l'export
    pm=struct.pack('<I',len(noms))+b''.join(struct.pack('<IH',0x107,len(s))+s+queue for s in noms)
    res=bytes(d[:8])
    for t_,p_,n_ in blocs(bytes(d)):
        x=bytes(d[p_+8:p_+8+n_])
        if t_==b'HSRB': x=bytes(b)
        if t_==b'ASIV': x=bytes(vz)
        if t_==b'PMTL': raise SystemExit('deja des lightmaps')
        if t_==b'FNIL': res+=b'PMTL'+struct.pack('<I',len(pm))+pm
        res+=t_+struct.pack('<I',len(x))+x
    fin=p_+8+n_; res+=bytes(d[fin:]); open(dst,'wb').write(res); print(len(noms),'lightmaps',len(d),'->',len(res),'queue fichier',len(d)-fin)
main(*sys.argv[1:])
