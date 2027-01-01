import sys; sys.path.insert(0,'/tmp/ed'); A=[int(x,16) for x in sys.argv[1:]]; sys.argv=['x']
from xa import *
def f(v):
    o=v-B; return struct.unpack_from('<f',IMG,o)[0],struct.unpack_from('<d',IMG,o)[0]
for a,stop in zip(A[::2],A[1::2]):
    print('-----',hex(a))
    for i in md.disasm(bytes(IMG[a-B:stop-B+16]),a):
        if i.address>=stop: break
        if i.mnemonic.startswith(('cvt','movaps','unpck')): continue
        s=''; m=re.search(r'ptr \[(0x[0-9a-f]{6})\]',i.op_str)
        if m and (i.mnemonic[-2:] in('ss','sd','ld') or i.mnemonic[0]=='f'): v=f(int(m.group(1),16)); s=' ; %.4g'%(v[1] if 'qword' in i.op_str else v[0])
        print(hex(i.address)[2:],i.mnemonic,i.op_str.replace('dword ptr ','').replace('qword ptr ','q').replace('xmmword ptr','x'),s)
