from construire_projecty import *
from PIL import Image
def lightmaps_mot(c):
    p=16; R=[]
    while c[p:p+4]==b'PMTL':
        n=u(c,p+4); q=p+8; fl=c[q:q+3]; col=c[q+3:q+7]; ln=struct.unpack_from('<H',c,q+7)[0]; nom=c[q+9:q+8+ln]; q+=9+ln; fin=p+8+n; im=[]
        while q+4<fin:
            s=u(c,q); t=c[q+4:q+4+s]; im.append(t); q+=4+s
        R.append((nom,fl.hex(),col.hex(),im,fin-q)); p=fin
    return R,p
if __name__=='__main__':
    import io,collections,os
    f=open("/mnt/user-data/uploads/Death to Spies Moment of Truth/Levels/ProjectY/ProjectY.SWD",'rb').read(); c=bloc(f,b'SPTL'); R,p=lightmaps_mot(c); print(len(R),p,len(c)); os.makedirs('/tmp/lm',exist_ok=True)
    print(collections.Counter((r[1],r[2],len(r[3]),r[4]) for r in R))
    for n,fl,col,im,_ in R:
        o=[]
        for k,t in enumerate(im):
            try: I=Image.open(io.BytesIO(t)); I.load(); I.save('/tmp/lm/%s_%d.png'%(n.decode(),k)); a=I.convert('RGBA').resize((1,1),Image.BOX).getpixel((0,0)); o.append((I.size,I.mode,a))
            except Exception as e: o.append((len(t),t[:20].hex(),repr(e)[:40]))
        print(n.decode(),fl,o)
