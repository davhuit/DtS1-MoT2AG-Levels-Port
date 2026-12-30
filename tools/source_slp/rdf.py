exec(open('/tmp/ed/e.py').read()); D=bytes(IMG)
I={}
for e in pe.DIRECTORY_ENTRY_IMPORT:
    for i in e.imports: I[i.address]=(i.name or b'?').decode()[:28]
def cs(v):
    if v in I: return '<'+I[v]+'>'
    if not 0x803000<=v<0x98f000: return ''
    e=D.find(b'\0',v-B); s=D[v-B:e]
    return s.decode() if 1<len(s)<90 and all(32<=q<127 for q in s) else ''
def show(a,n,comp=True):
    k=0; line=[]
    while k<n:
        x=next(md.disasm(D[a-B:a-B+16],a),None)
        if not x: a+=1; continue
        if x.mnemonic=='int3' and k>5: break
        if x.mnemonic!='int3':
            c=' '.join(cs(int(q,16)) for q in re.findall('0x[0-9a-f]{6}',x.op_str)).strip(); t='%x %s %s %s'%(x.address,x.mnemonic,x.op_str.replace('dword ptr ',''),c)
            line.append(t.strip()); k+=1
            if x.mnemonic in('call','ret') or x.mnemonic[0]=='j': print(' | '.join(line)); line=[]
        a+=x.size
