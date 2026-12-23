"""BVH reader. Motion: CMU Graphics Lab Motion Capture Database (mocap.cs.cmu.edu), BVH conversion by B. Hahne, free to use."""
import numpy as np
def load(path):
    t=open(path).read().split('MOTION'); N=[];O=[];P=[];st=[];C=[];cur=-9
    for l in t[0].splitlines():
        w=l.split()
        if not w: continue
        if w[0] in('ROOT','JOINT'): N.append(w[1]);P.append(st[-1] if st else -1);O.append(None);C.append(None);cur=len(N)-1
        elif w[0]=='End': cur=-9
        elif w[0]=='{': st.append(cur)
        elif w[0]=='}': st.pop()
        elif w[0]=='OFFSET' and cur!=-9: O[cur]=[float(a) for a in w[1:]]
        elif w[0]=='CHANNELS': C[cur]=w[2:]
    L=t[1].strip().splitlines(); M=np.array([l.split() for l in L[2:] if l.strip()],float); return N,np.array(P),np.array(O),C,M,float(L[1].split()[-1])
def R1(ax,a):
    c,s=np.cos(a),np.sin(a); R=np.zeros((len(a),3,3)); i='XYZ'.index(ax); j,k=(i+1)%3,(i+2)%3; R[:,i,i]=1;R[:,j,j]=c;R[:,k,k]=c;R[:,j,k]=-s;R[:,k,j]=s; return R
def fk(N,P,O,C,M):
    n=len(M); G=np.empty((n,len(N),3,3)); X=np.empty((n,len(N),3)); c=0
    for j in range(len(N)):
        R=np.tile(np.eye(3),(n,1,1)); T=np.tile(O[j],(n,1)).astype(float)
        for ch in C[j]:
            v=M[:,c]; c+=1
            if ch.endswith('position'): T[:,'XYZ'.index(ch[0])]=v if P[j]<0 else T[:,'XYZ'.index(ch[0])]+v
            else: R=R@R1(ch[0],np.radians(v))
        if P[j]<0: G[:,j]=R; X[:,j]=T
        else: G[:,j]=G[:,P[j]]@R; X[:,j]=X[:,P[j]]+np.einsum('nij,nj->ni',G[:,P[j]],T)
    return G,X
