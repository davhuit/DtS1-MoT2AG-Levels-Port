from heap import *
import collections
A,F=0x666920,0x6669c0
ins={}
def corps(s,maxn=6000):
    # fonction : parcours lineaire jusqu'a un ret suivi de int3
    out=[];n=0
    for i in md.disasm(tx[s-B-0x1000:s-B-0x1000+40000],s):
        out.append(i); n+=1
        e=i.address+i.size
        if (i.mnemonic in('ret','jmp')) and IMG[e-B] in(0xcc,) : break
        if n>maxn: break
    return out
def appels(s,prof,vu,chemin):
    if s in vu or prof<0: return
    vu[s]=chemin
    for i in corps(s):
        if i.mnemonic in('call','jmp') and re.fullmatch(r'0x[0-9a-f]+',i.op_str):
            t=int(i.op_str,16)
            if i.mnemonic=='jmp' and t>s and t<s+40000 : continue
            if 0x401000<=t<0xac0000: appels(t,prof-1,vu,chemin+[s])
for nom,s in (('AI Service (calculs en arriere-plan)',0x576ca0),('fil principal : retour des calculs',0x575cc0)):
    vu={}; appels(s,4,vu,[])
    for t,n in ((A,'reserve'),(F,'libere')): print(nom,n,[hex(x) for x in vu[t]] if t in vu else None)
print('modifs compteur dans le service :')
for i in md.disasm(tx[0x575000-B-0x1000:0x577900-B-0x1000],0x575000):
    if re.search(r'\+ 4\]',i.op_str.split(',')[0]) and i.mnemonic in('add','sub','inc','dec') : print(hex(i.address),i.bytes.hex(),i.mnemonic,i.op_str)
    if i.mnemonic=='call' and i.op_str in(hex(A),hex(F)): print(hex(i.address),'AI pool',i.op_str)
