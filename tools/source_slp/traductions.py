"""Met dans Traductions\\ProjectY_textes.txt les repliques des fichiers transcription*_7langues.txt (US, FR, DE, IT, ES, PO, RU), retrouvees par leur texte US.   python3 traductions.py"""
import re
T='../../Traductions/'; O=('FR','DE','IT','ES','PO','RU'); D={}
for f in('transcription_7langues.txt','transcription_2_7langues.txt'):
    c={}
    for l in open(T+f,encoding='utf-8-sig').read().splitlines()+['99_H_x.wav']:
        if re.match(r'\d\d_[HF]_\S+\.wav',l):
            if c: assert D.setdefault(c['US'],c)==c,c; c={}
        m=re.match(r'\s*(US|FR|DE|IT|ES|PO|RU)\s*:\s*(.*\S)',l)
        if m: c[m[1]]=m[2]
    print(f,len(D))
B=open(T+'ProjectY_textes.txt',encoding='utf-8-sig').read().split('=== REPLIQUES ==='); o=''; vus=set()
for k,us in re.findall(r'\[(S\d{3})\]\nUS: (.*)\n',B[1]):
    d=D[us]; vus.add(us); o+='[%s]\nUS: %s\n'%(k,us)+''.join('%s: %s\n'%(x,d[x]) for x in O)+'\n'
print('repliques',len(vus),'non utilisees',[u for u in D if u not in vus])
open(T+'ProjectY_textes.txt','w',encoding='utf-8-sig',newline='').write((B[0]+'=== REPLIQUES ===\n\n'+o).replace('\n','\r\n'))
