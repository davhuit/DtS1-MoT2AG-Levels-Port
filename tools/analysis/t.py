exec(open('/tmp/ed/emu.py').read())
import math
r=math.radians
for a in ((0,0,0),(30,0,0),(0,30,0),(0,0,30),(20,30,0),(20,0,40),(0,30,40),(20,30,40)): print(a,[round(v,4) for v in euler(*map(r,a))])
