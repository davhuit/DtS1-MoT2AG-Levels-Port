import sys; sys.path.insert(0,'/tmp/ed')
import re
s=open('/tmp/ed/xr.py').read().replace('from e import *','from ag import *'); exec(s)
pe.parse_data_directories()
for d in pe.DIRECTORY_ENTRY_IMPORT:
    if b'XINPUT' in d.dll.upper():
        for i in d.imports:
            c=[B+m.start() for m in re.finditer(re.escape(b'\xff\x25'+struct.pack('<I',i.address)),IMG)]
            dd=[B+m.start() for m in re.finditer(re.escape(b'\xff\x15'+struct.pack('<I',i.address)),IMG)]
            cl=[]
            for t0 in c:
                for m in re.finditer(b'\xe8',IMG):
                    a=B+m.start()
                    if a+5+struct.unpack_from('<i',IMG,m.start()+1)[0]==t0 if m.start()+5<len(IMG) else False: cl.append(hex(a))
            print(i.ordinal,i.name,hex(i.address),[hex(x) for x in c],cl,[hex(x) for x in dd])
