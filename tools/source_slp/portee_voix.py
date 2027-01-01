"""Portee et volume des voix de Moment of Truth (groupe py de pysoundsfx.shadvs).
python3 portee_voix.py <pysoundsfx.shadvs> <maxDistance> <volume>      (10 = 1 m ; AG : 100/3 a 350/20 ; MoT : 335/67)"""
import sys,shv2
f,m,v=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); r=shv2.lire(f); n=0
def w(b,py=0):
    global n
    for x in b['s']:
        if x['n']=='effect' and py:
            x['p']=[(k,[(1,m)] if k=='maxDistance' else [(1,v)] if k=='volume' else V) for k,V in x['p']]; n+=1
        else: w(x,x['t']=='py')
w(r); o=shv2.octets(r); q,_=shv2.bloc(o,8); assert shv2.octets(q)==o and n==88,n
open(f,'wb').write(o); print(n,'voix :',m,v)
