"""cherche les voix (py_* et voix d'AG) dans la bande-son d'une video : correlation normalisee"""
import sys,os,glob,numpy as np,wave
from scipy.signal import fftconvolve,resample_poly,butter,sosfilt
def lit(f):
    w=wave.open(f); x=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float); r=w.getframerate()
    if w.getnchannels()==2: x=x[::2]
    return resample_poly(x,80,441) if r==44100 else resample_poly(x,1,2) if r==16000 else resample_poly(x,8000,r)
sos=butter(4,[300,3400],'band',fs=8000,output='sos'); F=lambda x:sosfilt(sos,x)
v=F(lit(sys.argv[1])); E=np.concatenate([[0],np.cumsum(v*v)]); R=[]
for f in sys.argv[2:]:
    try: a=F(lit(f))
    except Exception: continue
    if len(a)<2400 or len(a)>len(v): continue
    a=a/np.sqrt((a*a).sum()); c=fftconvolve(v,a[::-1],'valid'); n=np.sqrt(np.maximum(E[len(a):]-E[:-len(a)],1e-3)); q=np.abs(c)/(n+np.sqrt(E[-1]/len(v)*len(a))*.05)
    for _ in range(4):
        i=int(q.argmax()); R.append((q[i],i/8000,f)); q[max(0,i-4000):i+4000]=0
for s,t,f in sorted(R,reverse=True)[:40]: print('%.2f  %d:%05.2f  %s'%(s,t//60,t%60,'/'.join(f.split('/')[-5:])))
