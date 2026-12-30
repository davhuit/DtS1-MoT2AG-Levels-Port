import numpy as np,struct
def dec5(b,w,h):
    n=(w//4)*(h//4); a=np.frombuffer(b,np.uint8,count=n*16).reshape(n,16); out=np.zeros((h,w,4),np.uint8)
    for i in range(n):
        q=a[i]; a0,a1=int(q[0]),int(q[1]); bits=int.from_bytes(q[2:8].tobytes(),'little')
        T=[a0,a1]+([((7-k)*a0+k*a1)//7 for k in range(1,7)] if a0>a1 else [((5-k)*a0+k*a1)//5 for k in range(1,5)]+[0,255])
        A=[T[(bits>>(3*k))&7] for k in range(16)]
        c0,c1,ci=struct.unpack('<HHI',q[8:].tobytes())
        f=lambda c:np.array([(c>>11)*255//31,((c>>5)&63)*255//63,(c&31)*255//31])
        C=[f(c0),f(c1)]; C+=[(2*C[0]+C[1])//3,(C[0]+2*C[1])//3]
        x,y=(i%(w//4))*4,(i//(w//4))*4
        for k in range(16): out[y+k//4,x+k%4,:3]=C[(ci>>(2*k))&3]; out[y+k//4,x+k%4,3]=A[k]
    return out
