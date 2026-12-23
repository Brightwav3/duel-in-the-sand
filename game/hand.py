"""Low-poly closed fist: palm, four fingers in three segments, thumb across them. Replaces the bent open hand."""
import numpy as np, math, bpy, bmesh
from lib import *
GRIP=(.088,.020)                       # handle axis in the (along hand, palm side) plane
CUT=.489+.007-norm(El-S)-norm(W-El)     # the sleeve ends here, measured from the wrist (paint and base put the cuff at .500 along the arm)
def frame(side):
    s=1 if side=='L' else -1; h=(W-El)/norm(W-El); f=np.array([0,-1,0.]); fw=f-h*(f@h); fw/=norm(fw); pn=np.cross(fw,h); pn*=np.sign(pn@np.array([-1,0,0])); m=np.array([s,1,1.]); return W*m,h*m,fw*m,pn*m
PALM=[(CUT-.045,.0290,.0270,.000,.000),(CUT-.010,.0275,.0250,.000,.000),(min(CUT+.022,.004),.0262,.0225,.000,.000),(.020,.0285,.0200,.000,.000),(.048,.0385,.0175,.001,.000),(.070,.0420,.0150,.001,-.002),(.086,.0400,.0105,.001,-.003)]   # u, half width, half thickness, centre v, centre n
def section(u):
    a=np.array(PALM); return [np.interp(u,a[:,0],a[:,k]) for k in range(1,5)]
def geometry(tight=1.):
    V=[];Fc=[];sh=[]
    def rings(R_,shade):
        n0=len(V); k=len(R_[0])
        for r,s_ in zip(R_,shade): V.extend(r); sh.extend([s_]*k)
        for i in range(len(R_)-1):
            for j in range(k): Fc.append((n0+i*k+j,n0+i*k+(j+1)%k,n0+(i+1)*k+(j+1)%k,n0+(i+1)*k+j))
        Fc.append(tuple(n0+j for j in range(k))[::-1]); Fc.append(tuple(n0+(len(R_)-1)*k+j for j in range(k)))
    N=10; R_=[]
    for u,a,b,cv,cn in PALM:
        r=[]
        for j in range(N): t=2*math.pi*j/N; c,s=math.cos(t),math.sin(t); r.append((u,cv+a*np.sign(c)*abs(c)**.8,cn+b*np.sign(s)*abs(s)**.8))
        R_.append(r)
    rings(R_,[.9,.9,1,1,1,1,.97])
    def tube(pts,rad,wid,shade,side_axis,k=8):
        """pts: joints; a bend gets a mitred ring, a segment gets a slimmer ring in its middle, the tip is rounded"""
        P=[np.array(p,float) for p in pts]; C=[];D=[];r=[];w=[];s=[]
        for i in range(len(P)):
            d0=(P[i]-P[i-1])/norm(P[i]-P[i-1]) if i else (P[1]-P[0])/norm(P[1]-P[0]); d1=(P[i+1]-P[i])/norm(P[i+1]-P[i]) if i<len(P)-1 else d0; d=d0+d1; d/=norm(d)
            if i==len(P)-1:
                C+= [P[i]-d0*.006,P[i]+d0*.001,P[i]+d0*.005]; D+=[d0]*3; r+=[rad[i],rad[i]*.86,rad[i]*.48]; w+=[wid[i],wid[i]*.86,wid[i]*.48]; s+=[shade[i]]*3
            else:
                C.append(P[i]); D.append(d); r.append(rad[i]); w.append(wid[i]); s.append(shade[i]*1.05)
                C.append((P[i]+P[i+1])/2); D.append(d1); r.append((rad[i]+rad[i+1])/2*.93); w.append((wid[i]+wid[i+1])/2*.95); s.append(shade[i]*.94)
        R_=[]
        for c,d,a,b in zip(C,D,r,w):
            x=np.array(side_axis,float); x-=d*(x@d); x/=norm(x); y=np.cross(d,x); R_.append([tuple(c+x*b*math.cos(2*math.pi*(j+.5)/k)*1.06+y*a*math.sin(2*math.pi*(j+.5)/k)*1.06) for j in range(k)])
        rings(R_,s)
    G=np.array(GRIP); base=np.array([(.076,-.003),(.1125,.003),(.1105,.035),(.085,.0425)])
    for v,f,du,wd in ((.0310,.98,-.001,.0102),(.0104,1.03,.002,.0104),(-.0102,1.0,.000,.0100),(-.0296,.92,-.006,.0090)):
        q=G+(base-G)*f*np.array([1,1]); q[0,0]+=du
        if tight<1: q[1:]=G+(q[1:]-G)*np.array([1.,tight])-[.004*(1-tight)*4,0]
        tube([(a,v*(1-.02*i),b) for i,(a,b) in enumerate(q)],[.0098,.0094,.0086,.0078],[wd,wd,wd*.97,wd*.90],[1,.98,.95,.92],(0,1,0))
    z=.0585 if tight==1 else .0585-(1-tight)*.040
    tube([(.026,.016,.006),(.056,.0400,.024),(.084,.0420,z-.006),(.1030,.0200,z)],[.0165,.0135,.0110,.0092],[.0165,.0140,.0118,.0100],[1,1,.98,.98],(.6,.8,0))
    return np.array(V),Fc,np.array(sh)
def tone(o,png):
    """average colour the body texture has on the hand"""
    me=o.data; co=coords(me); uvl=np.empty(len(me.loops)*2,np.float32); me.uv_layers.active.data.foreach_get('uv',uvl); uvl=uvl.reshape(-1,2); lv=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',lv)
    O,h,fw,pn=frame('L'); u=(co*np.array([1,1,1])-O)@h; k=(co[:,0]>.25)&(u>.035)&(co[:,2]>.55); im=bpy.data.images.load(png); a=np.empty(im.size[0]*im.size[1]*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(im.size[1],im.size[0],4); q=uvl[k[lv]]; p=a[np.clip((q[:,1]*im.size[1]).astype(int),0,im.size[1]-1),np.clip((q[:,0]*im.size[0]).astype(int),0,im.size[0]-1),:3]; p=np.median(p,0); bpy.data.images.remove(im); return np.where(p<.04045,p/12.92,((p+.055)/1.055)**2.4)
def strip(o,w):
    """cut the old hands off with a clean plane at the end of the sleeve; returns the weights for the new vertex list"""
    co=coords(o.data).astype(float); n0=len(co); bm=bmesh.new(); bm.from_mesh(o.data)
    for side in 'LR':
        O,h,fw,pn=frame(side); s=1 if side=='L' else -1; O=np.array(O,float)
        def arm(f):
            c=np.array(f.calc_center_median()); q=c-O; return c[0]*s>.22 and abs(q@fw)<.14 and abs(q@pn)<.14 and q@h>-.22
        F=[f for f in bm.faces if arm(f)]; g=list({v for f in F for v in f.verts})+list({e for f in F for e in f.edges})+F
        bmesh.ops.bisect_plane(bm,geom=g,dist=1e-6,plane_co=tuple(O+h*CUT),plane_no=tuple(h))
        dead=[f for f in bm.faces if arm(f) and (np.array(f.calc_center_median())-O)@h>CUT]; bmesh.ops.delete(bm,geom=dead,context='FACES_ONLY')
        rim={v for e in bm.edges if e.is_boundary for v in e.verts if abs((np.array(v.co)-O)@h-CUT)<2e-4 and abs((np.array(v.co)-O)@fw)<.14 and v.co[0]*s>.22}; print('RIM',side,round(CUT,4),len(rim))
        for v in rim:                                                    # the opening sits closely around the new wrist
            q=np.array(v.co)-O; a,b=q@fw,q@pn; r=max(math.hypot(a,b),1e-6); k=min(max(r,.0325),.0385)/r; v.co=tuple(O+h*CUT+fw*a*k+pn*b*k)
    bm.verts.index_update(); bm.to_mesh(o.data); bm.free(); c=coords(o.data).astype(float); W2=np.empty((len(c),w.shape[1])); W2[:n0]=w
    for i_ in range(n0,len(c)):
        d=np.linalg.norm(co-c[i_],axis=1); k=np.argsort(d)[:3]; q=1/(d[k]+1e-4); W2[i_]=(w[k]*q[:,None]).sum(0)/q.sum()
    return W2
def fist_mesh(side,tint,tight=1.):
    O,h,fw,pn=frame(side); V,Fc,sh=geometry(tight); P=O+V[:,:1]*h+V[:,1:2]*fw+V[:,2:]*pn; m=mesh('fist'+side,[tuple(p) for p in P],Fc); bm=bmesh.new(); bm.from_mesh(m.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(m.data); bm.free(); m.data.polygons.foreach_set('use_smooth',np.ones(len(m.data.polygons),bool))
    dep=ss(.050,.0,abs(V[:,2]-.022)*2)*ss(.060,.075,V[:,0])*ss(.112,.100,V[:,0]); return m,np.clip(np.outer(sh*(1-.18*dep),tint),0,1)
def fist_weights(side):
    V=geometry()[0]; k=ss(-.025,.020,V[:,0]); w=np.zeros((len(V),len(BONES))); w[:,BONES.index('hand'+side)]=k; w[:,BONES.index('fore'+side)]=1-k; return w
