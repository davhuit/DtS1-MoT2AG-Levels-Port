# desassemblage propre : masque les asserts ; python3 d2.py debut fin ...
import subprocess,sys,re
o=subprocess.run(['python3','/tmp/ed/dd.py']+sys.argv[1:],capture_output=True,text=True).stdout.split('\n')
r=[];i=0
for l in o:
    if 'call 0x874fe0' in l:
        for _ in range(4):
            if r and ' push 0x' in r[-1]: r.pop()
        r.append('   <assert>'); continue
    if 'int3' in l: continue
    r.append(l)
print('\n'.join(r))
