import sys; sys.path.insert(0,'/mnt/user-data/uploads/AG_Tools/MoT_vers_AG/source_slp'); sys.path.insert(1,'/tmp/slp'); sys.argv=['x']
import numpy as np, passerelle as K
def charge(f='/mnt/user-data/uploads/AG_Tools/MoT_vers_AG/_vieux/avant_mur_echelle/cyclotron2.SMF'):
    d=open(f,'rb').read(); _,_,_,V,T,_,_,_=K.lire(d); return (np.array(V)+np.array((-159.72,10.08,163.28)))[np.array(T)]
