import bpy,math,sys,os,numpy as np
from mathutils import Vector
ROOT=os.path.dirname(os.path.abspath(__file__))
def gpu():
    s=bpy.context.scene; s.render.engine='CYCLES'
    p=bpy.context.preferences.addons['cycles'].preferences
    for t in ('OPTIX','CUDA'):
        try:
            p.compute_device_type=t; p.get_devices()
            for d in p.devices: d.use=d.type==t
            s.cycles.device='GPU'; return
        except Exception as e: print(e)
def coords(me):
    a=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',a); return a.reshape(-1,3)
def normals(me):
    a=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('normal',a); return a.reshape(-1,3)
def setco(me,a): me.vertices.foreach_set('co',a.astype(np.float32).ravel()); me.update()
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def studio():
    s=bpy.context.scene
    w=bpy.data.worlds.new('W'); s.world=w; w.use_nodes=True
    bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.55,.6,.72,1); bg.inputs[1].default_value=.55
    l=bpy.data.lights.new('sun','SUN'); l.energy=3.6; l.angle=.03; l.color=(1,.88,.7)
    o=bpy.data.objects.new('sun',l); s.collection.objects.link(o); o['studio']=1
    c=bpy.data.cameras.new('cam'); co=bpy.data.objects.new('cam',c); s.collection.objects.link(co); s.camera=co
    s.view_settings.view_transform='Standard'
    s.cycles.samples=40; s.cycles.use_denoising=True
    return o,co
def shot(sun,cam,path,az,el,target,dist,res=(700,1100),lens=70,sunaz=None):
    s=bpy.context.scene; s.render.resolution_x,s.render.resolution_y=res
    a=math.radians(az); e=math.radians(el); t=Vector(target)
    d=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    cam.location=t+d*dist; cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); cam.data.lens=lens
    b=math.radians((az if sunaz is None else sunaz)-45); q=Vector((math.sin(b)*.7,-math.cos(b)*.7,.72))
    sun.rotation_euler=(-q).to_track_quat('-Z','Y').to_euler()
    s.render.filepath=path; bpy.ops.render.render(write_still=True)

# ---------- noise
def _h(i,j,k,s):
    n=(i*73856093 ^ j*19349663 ^ k*83492791 ^ (s*2654435)).astype(np.int64)&0x7fffffff
    n=((n>>13)^n)*((n*(n&0xffff)*15731+789221)&0x7fffffff)&0x7fffffff
    return (n&0xffffff)/0xffffff
def noise(p,f,seed=0):
    q=p*f; i=np.floor(q).astype(np.int64); r=q-i; r=r*r*r*(r*(r*6-15)+10); o=0
    for a in (0,1):
        for b in (0,1):
            for c in (0,1):
                w=(r[:,0] if a else 1-r[:,0])*(r[:,1] if b else 1-r[:,1])*(r[:,2] if c else 1-r[:,2])
                o=o+w*_h(i[:,0]+a,i[:,1]+b,i[:,2]+c,seed)
    return o*2-1
def fbm(p,f,oc=4,seed=0):
    o=0;a=1;t=0
    for k in range(oc): o=o+a*noise(p,f*2**k,seed+k*7); t+=a; a*=.5
    return o/t
def srgb(h):
    c=np.array([int(h[i:i+2],16)/255 for i in (0,2,4)]); return np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)

def weather(co,col,ro,dust=.3,wear=None,seed=0):
    n1=fbm(co,9,5,11+seed); n2=fbm(co,38,4,21+seed); n3=fbm(co,160,3,31+seed)
    cc=col*(1+.18*n1+.2*n2+.16*n3)[:,None]; d=np.clip(.2+.55*n1+.4*n2+.35*ss(.5,.0,co[:,2]),0,1)[:,None]*dust
    cc=cc*(1-d)+srgb('8f7a58')*(.8+.3*n3[:,None])*d
    if wear is not None:
        e=np.clip(wear*(.5+.9*n2),0,1)[:,None]*.5; cc=cc*(1-e)+srgb('9a8768')*e
    return np.clip(cc,0,1),np.clip(ro+.1*n2,.15,1)
def put(me,col,ro,mat):
    n=len(me.vertices); a=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); ro=np.broadcast_to(ro,n)[:,None]
    a.data.foreach_set('color',np.concatenate([np.broadcast_to(col,(n,3)),ro],1).astype(np.float32).ravel())
    m=me.attributes.new('Mat','FLOAT','POINT'); m.data.foreach_set('value',np.broadcast_to(np.float32(mat),n).copy())
def mesh(name,v,f,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,q)) for q in v],[],[tuple(map(int,q)) for q in f]); me.update()
    me.polygons.foreach_set('use_smooth',np.full(len(me.polygons),smooth)); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
def edges(me):
    e=np.empty(len(me.edges)*2,np.int32); me.edges.foreach_get('vertices',e); return e.reshape(-1,2)
def smooth(co,E,w,it,lam=.6):
    """masked laplacian, only touching vertices with weight"""
    n=len(co); keep=(w[E[:,0]]>0)|(w[E[:,1]]>0); E=E[keep]; ids=np.unique(E); mp=np.full(n,-1); mp[ids]=np.arange(len(ids))
    e=mp[E]; c=co[ids].astype(np.float64); ww=(w[ids]*lam)[:,None]; i=np.concatenate([e[:,0],e[:,1]]); j=np.concatenate([e[:,1],e[:,0]])
    dg=np.maximum(np.bincount(i,minlength=len(ids)),1)[:,None]
    for _ in range(it):
        s=np.stack([np.bincount(i,c[j,k],minlength=len(ids)) for k in range(3)],1)/dg; c+=ww*(s-c)
    co=co.copy(); co[ids]=c; return co
S=np.array([.195,.01,1.37]); El=np.array([.300,-.004,1.075]); W=np.array([.378,-.075,.868])
H=np.array([.105,-.01,.88]); K=np.array([.130,.002,.495]); A=np.array([.172,.056,.11])
def limb(p,a,b,c,ref):
    """t along the limb in metres (0 at a), theta around it"""
    def seg(p,a,b):
        d=b-a; L=np.linalg.norm(d); d=d/L; t=(p-a)@d; q=p-a-np.clip(t,0,L)[:,None]*d; return t,np.linalg.norm(q,axis=1),L,d
    t1,d1,L1,u1=seg(p,a,b); t2,d2,L2,u2=seg(p,b,c); w=ss(-.03,.03,((p-b)@((u1+u2)/2)))
    t=np.where(w<.5,np.minimum(t1,L1+.0+np.maximum(t2,0)),L1+t2); t=t1*(1-w)+(L1+t2)*w
    u=u1*(1-w[:,None])+u2*w[:,None]; u/=np.linalg.norm(u,axis=1,keepdims=True)
    ax=a+(b-a)*(np.clip(t1/L1,None,1))[:,None]; ax2=b+(c-b)*np.clip(t2/L2,0,None)[:,None]
    r=p-(ax*(1-w[:,None])+ax2*w[:,None]); r-= (r*u).sum(1,keepdims=True)*u
    e1=ref-(u@ref)[:,None]*u; e1/=np.linalg.norm(e1,axis=1,keepdims=True); e2=np.cross(u,e1)
    return t,np.arctan2((r*e2).sum(1),(r*e1).sum(1)),np.linalg.norm(r,axis=1),L1
def fields(co):
    p=co.copy(); p[:,0]=abs(p[:,0]); x,y,z=p.T
    da=(x-.187)-(z-1.30)*.12; da=np.where(z<1.2,x-.195-(1.2-z)*.02,da)
    arm=(da>0)&(z>.6)&(z<1.45)
    neck=z-(1.432+.42*(y+.03))
    return p,x,y,z,da,arm,neck
def face(co):
    """sharper, leaner features: brow, nose, cheekbones, jaw, lids"""
    c=co.astype(np.float64).copy()
    def push(px,py,pz,r,d,sym=True):
        r=np.array(r if hasattr(r,'__len__') else (r,r,r)); 
        for sg in ((1,-1) if sym and px else (1,)):
            w=np.exp(-((((c-np.array([sg*px,py,pz]))/r)**2).sum(1))); c[:]+=w[:,None]*np.array([sg*d[0],d[1],d[2]])
    push(.058,-.050,1.497,(.020,.030,.018),(.0050,0,-.0015))      # jaw corner
    push(.022,-.135,1.470,(.020,.02,.014),(.0030,-.0030,-.0025))  # chin, squarer
    push(0,-.145,1.468,(.02,.02,.014),(0,-.0040,-.0020))
    push(.050,-.110,1.520,(.016,.022,.018),(-.0040,.0015,0))      # hollow cheek
    push(.057,-.105,1.553,(.016,.020,.010),(.0025,-.0020,.0010))  # cheekbone
    push(.030,-.142,1.594,(.024,.016,.0085),(0,-.0032,-.0022))    # brow ridge
    push(0,-.150,1.582,(.0085,.016,.014),(0,-.0042,0))            # nose bridge
    push(.012,-.150,1.572,(.007,.014,.018),(-.0014,0,0))
    push(.017,-.155,1.537,(.008,.014,.009),(-.0028,0,.0004))      # nostrils
    push(.033,-.137,1.5815,(.019,.010,.0046),(0,-.0006,-.0021))   # upper lid
    push(0,-.158,1.5165,(.024,.012,.0045),(0,.0012,-.0008))       # thinner upper lip
    push(0,-.158,1.503,(.022,.012,.005),(0,.0012,.0010))
    return c.astype(np.float32)
def shape(co,E,scale):
    """dress the bare body: smooth it, drop anatomy, leave head alone"""
    p,x,y,z,da,arm,neck=fields(co); t,th,r,L1=limb(p,S,El,W,np.array([0,1.,0]))
    hand=arm&(t>.515)
    co=face(co); suit=ss(.0,-.02,neck)*(~hand); suit*=ss(.03,.1,z)
    co=smooth(co,E,suit,int(110*scale))
    g=ss(.70,.76,z)*ss(1.0,.93,z)*ss(.14,.08,x); co=smooth(co,E,g,int(1500*scale))
    ch=ss(1.08,1.14,z)*ss(1.33,1.27,z)*(y<-.02)*(~arm); co=smooth(co,E,ch*.8,int(260*scale))
    return co
def box(u,v,u0,u1,v0,v1,rad):
    cu,cv=(u0+u1)/2,(v0+v1)/2; qx=abs(u-cu)-(u1-u0)/2+rad; qy=abs(v-cv)-(v1-v0)/2+rad
    return np.minimum(np.maximum(qx,qy),0)+np.hypot(np.maximum(qx,0),np.maximum(qy,0))-rad

from numpy.linalg import norm
from mathutils.bvhtree import BVHTree
HAIRLINES=dict(
 hair_short=([0,18,36,50,56,63,68,82,87,101,107,113,135,180],[1.629,1.630,1.638,1.652,1.634,1.602,1.568,1.564,1.600,1.602,1.578,1.548,1.532,1.528]),
 hair_curly=([0,18,36,50,57,64,70,82,87,101,107,113,135,180],[1.636,1.637,1.642,1.650,1.630,1.598,1.560,1.556,1.594,1.596,1.570,1.536,1.514,1.508]),
 hair_braids=([0,18,36,50,62,70,82,87,101,107,113,135,180],[1.648,1.647,1.640,1.626,1.604,1.580,1.572,1.602,1.604,1.578,1.550,1.532,1.526]))
def hairline(az,style='hair_short'):
    "height of the hairline by angle from the front, degrees, traced from the video"
    h=np.interp(az,*HAIRLINES[style])
    if style=='hair_braids': h=h-.0055*np.abs(np.sin(np.asarray(az)*np.pi/21.))*(np.asarray(az)<72)
    return h
def braid(x,y,z):
    "position across the plaits, 0 at a parting, 0.5 on top of a plait; plaits run from the hairline back to the tail"
    return (np.degrees(np.arctan2(np.abs(x),z-1.572+.18*(y+.05)))/25.+.5)%1
def active(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
def mod(o,t,**k):
    m=o.modifiers.new(t,t); [setattr(m,a,v) for a,v in k.items()]; active(o); bpy.ops.object.modifier_apply(modifier=m.name)
def thicken(o,th):
    "give cloth a thickness, but remember the single sheet so the low version can be cut from it"
    k=o.copy(); k.data=o.data.copy(); k.name=o.name+'_single'; k['th']=th; bpy.context.scene.collection.objects.link(k); mod(o,'SOLIDIFY',thickness=th,offset=1)
def tris(o): return sum(len(p.vertices)-2 for p in o.data.polygons)
def reduce(o,target,sym=False):
    r=target/max(tris(o),1)
    if r<1: mod(o,'DECIMATE',ratio=r,use_symmetry=sym,symmetry_axis='X')
    return o
def join(name,objs):
    active(objs[0]); [o.select_set(True) for o in objs]
    if len(objs)>1: bpy.ops.object.join()
    objs[0].name=name; objs[0].data.name=name; return objs[0]
def unwrap(o,angle=66,margin=.004):
    active(o)
    while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(angle),island_margin=margin,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
def polys(me,k=4):
    f=np.empty(len(me.polygons)*k,np.int32); me.polygons.foreach_get('vertices',f); return f.reshape(-1,k)
def submesh(name,co,F,keep):
    f=F[keep[F].all(1)]; ids=np.unique(f); mp=np.full(len(co),-1); mp[ids]=np.arange(len(ids)); return mesh(name,co[ids],mp[f])
def vertex_ao(o,others=(),n=90,dist=.35):
    """occlusion by casting rays from every vertex"""
    V=[];F=[]
    for q in (o,*others):
        b=len(V); V+= [Vector(v) for v in coords(q.data)]; F+=[tuple(b+i for i in p.vertices) for p in q.data.polygons]
    bv=BVHTree.FromPolygons(V,F); rng=np.random.default_rng(1); d=rng.normal(size=(n,3)); d/=norm(d,axis=1)[:,None]; out=[]
    for p,m in zip(coords(o.data),normals(o.data)):
        h=0;t=0
        for q in d:
            c=q@m
            if c<0: q=-q; c=-c
            t+=c; r=bv.ray_cast(Vector(p+m*.004),Vector(q),dist)
            if r[0] is None: h+=c
            else: h+=c*min(r[3]/dist,1)**.7*.8
        out.append(h/t)
    return np.array(out,np.float32)
def texmap(o,res,ao=None,flat=False):
    """rasterise the mesh into its own UV space: position, normal, occlusion per texel"""
    me=o.data; me.calc_loop_triangles(); co=coords(me); no=normals(me); uv=np.empty(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2)*res
    ao=np.ones(len(co)) if ao is None else ao; A=np.concatenate([co,no,ao[:,None]],1); buf=np.zeros((res,res,7),np.float32); m=np.zeros((res,res),bool)
    for t in me.loop_triangles:
        q=uv[list(t.loops)]; x0,y0=np.floor(q.min(0)-1).astype(int).clip(0); x1,y1=np.ceil(q.max(0)+1).astype(int).clip(None,res-1)
        if x1<x0 or y1<y0: continue
        X,Y=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5); a,b,c=q; D=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(D)<1e-9: continue
        w0=((b[1]-c[1])*(X-c[0])+(c[0]-b[0])*(Y-c[1]))/D; w1=((c[1]-a[1])*(X-c[0])+(a[0]-c[0])*(Y-c[1]))/D; w2=1-w0-w1; e=.75/max(math.sqrt(abs(D)),1); k=(w0>-e)&(w1>-e)&(w2>-e)
        W=np.stack([w0[k],w1[k],w2[k]],1); yy,xx=(Y[k]-.5).astype(int),(X[k]-.5).astype(int); buf[yy,xx]=W@A[list(t.vertices)]; m[yy,xx]=True
        if flat: buf[yy,xx,3:6]=t.normal
    return buf,m
def bake_from(o,mid,ao,buf,far=.016):
    """replace texel position, normal and occlusion with those of the nearest point on the detailed mesh"""
    me=mid.data; me.calc_loop_triangles(); co=coords(me); no=normals(me); tv=np.array([t.vertices for t in me.loop_triangles]); bv=BVHTree.FromPolygons([Vector(v) for v in co],[tuple(map(int,t)) for t in tv]); near=bv.find_nearest; q=np.empty((len(buf),3)); ix=np.empty(len(buf),np.int64)
    nb=buf[:,3:6]/np.maximum(norm(buf[:,3:6],axis=1),1e-9)[:,None]; ray=bv.ray_cast
    def hit(p,n):
        n=Vector(n); p=Vector(p); h=ray(p+n*far,-n,far*2+.004)          # look down onto the detailed surface from outside
        if h[0] and h[1].dot(n)>0: return h
        h=near(p+n*.008,.06); return h
    for i,p in enumerate(buf[:,:3].tolist()): h=hit(p,nb[i].tolist()); (q.__setitem__(i,h[0]),ix.__setitem__(i,h[2])) if h[0] else (q.__setitem__(i,p),ix.__setitem__(i,0))
    a,b,c=(co[tv[ix,k]].astype(float) for k in range(3)); v0=b-a; v1=c-a; v2=q-a; d00=(v0*v0).sum(1); d01=(v0*v1).sum(1); d11=(v1*v1).sum(1); d20=(v2*v0).sum(1); d21=(v2*v1).sum(1); D=np.maximum(d00*d11-d01**2,1e-18); w1=np.clip((d11*d20-d01*d21)/D,0,1); w2=np.clip((d00*d21-d01*d20)/D,0,1); w0=np.clip(1-w1-w2,0,1); W_=np.stack([w0,w1,w2],1); W_/=W_.sum(1,keepdims=True)
    n=(no[tv[ix]]*W_[...,None]).sum(1); n/=np.maximum(norm(n,axis=1),1e-9)[:,None]; out=buf.copy(); out[:,:3]=q; out[:,3:6]=n; out[:,6]=(ao[tv[ix]]*W_).sum(1); bad=(n*nb).sum(1)<.05; out[bad]=buf[bad]; out[bad,6]=np.median(out[~bad,6]); return out
def dilate(img,m,it=10):
    for _ in range(it):
        s=np.zeros_like(img); w=np.zeros(m.shape,np.float32)
        for ax,sh in ((0,1),(0,-1),(1,1),(1,-1)): s+=np.roll(img*m[...,None],sh,ax); w+=np.roll(m,sh,ax)
        f=(~m)&(w>0); img[f]=s[f]/w[f][:,None]; m=m|f
    return img
def to_srgb(c): c=np.clip(c,0,1); return np.where(c<.0031308,c*12.92,1.055*c**(1/2.4)-.055)
def save_png(path,lin,m,res):
    img=np.zeros((res,res,3),np.float32); img[m]=lin; img=dilate(img,m); im=bpy.data.images.new(os.path.basename(path),res,res,alpha=False); px=np.ones((res,res,4),np.float32); px[...,:3]=to_srgb(img); im.pixels.foreach_set(px.ravel()); im.filepath_raw=path; im.file_format='PNG'; im.save(); return im
# ---------- skeleton shared by every character (rest pose, metres, facing -Y, left is +X)
J=dict(pelvis=(0,.005,.93),spine=(0,.0,1.04),chest=(0,.0,1.17),neck=(0,.0,1.43),head=(0,-.03,1.50),
 armL=S,foreL=El,handL=W,armR=S*[-1,1,1],foreR=El*[-1,1,1],handR=W*[-1,1,1],legL=H,shinL=K,footL=A,legR=H*[-1,1,1],shinR=K*[-1,1,1],footR=A*[-1,1,1])
J={k:np.array(v,float) for k,v in J.items()}; BONES=list(J)
PARENT=dict(pelvis=None,spine='pelvis',chest='spine',neck='chest',head='neck',armL='chest',foreL='armL',handL='foreL',armR='chest',foreR='armR',handR='foreR',legL='pelvis',shinL='legL',footL='shinL',legR='pelvis',shinR='legR',footR='shinR')
TIP=dict(armL=El,foreL=W,handL=W+(W-El)*.6,legL=K,shinL=A,footL=np.array([.215,-.10,.03])); TIP|={k[:-1]+'R':v*[-1,1,1] for k,v in list(TIP.items())}
TIP|=dict(pelvis=J['spine'],spine=J['chest'],chest=J['neck'],neck=J['head'],head=J['head']+[0,0,.2])
def weights(co):
    p,x,y,z,da,arm,neck=fields(co); n=len(co); w=np.zeros((n,len(BONES))); I={b:i for i,b in enumerate(BONES)}
    ta,_,_,La=limb(p,S,El,W,np.array([0,1.,0])); tl,_,_,Ll=limb(p,H,K,A,np.array([0,1.,0])); L=co[:,0]>0; Lw=norm(W-El)
    wa=ss(-.028,.040,da)*(z>.6)*(z<1.45)*(1-ss(1.40,1.45,z)*(da<.02)); wa=np.where((z<1.2)&(z>.6)&(da>0),1,wa)*(z>.6)
    fo=ss(La-.045,La+.045,ta); ha=ss(La+Lw-.025,La+Lw+.020,ta)
    side=ss(-.012,.012,co[:,0]); wl=ss(.055,-.060,z-(.845+.42*np.clip(x-.02,0,.2)))*(1-wa); sh=ss(Ll-.055,Ll+.055,tl); ft=ss(.135,.075,z)
    for s,sel,sd in (('L',L,side),('R',~L,1-side)):
        a=wa*sel; w[:,I['arm'+s]]=a*(1-fo); w[:,I['fore'+s]]=a*fo*(1-ha); w[:,I['hand'+s]]=a*fo*ha
        l=wl*sd; w[:,I['leg'+s]]=l*(1-sh); w[:,I['shin'+s]]=l*sh*(1-ft); w[:,I['foot'+s]]=l*sh*ft
    r=(1-wa)*(1-wl); a=ss(.97,1.08,z); b=ss(1.08,1.22,z); c=ss(1.40,1.455,z); d=ss(1.475,1.53,z+.35*np.minimum(y+.03,0)*-1)
    for k,v in (('pelvis',(1-a)),('spine',a*(1-b)),('chest',a*b*(1-c)),('neck',a*b*c*(1-d)),('head',a*b*c*d)): w[:,I[k]]=r*v
    return w/np.maximum(w.sum(1,keepdims=True),1e-6)
FACE=dict(jaw=0,long=0,nose=0,nosew=0,chin=0,cheek=0,brow=0,skull=0)
def face_shape(co,f):
    "per-character proportions, applied to the head and to anything worn on it"
    f=FACE|f; c=co.copy(); x,y,z=co.T; ax=abs(x); fr=ss(.01,-.05,y); g=lambda a,b,d,r:np.exp(-(((ax-a)**2+(y-b)**2+(z-d)**2)/r**2)); lo=ss(1.550,1.470,z)*ss(1.425,1.452,z)*fr
    c[:,0]*=1+f['jaw']*.10*lo; c[:,2]-=f['long']*.010*ss(1.560,1.470,z)*ss(1.41,1.452,z)*fr; k=g(0,-.168,1.542,.021); c[:,1]-=f['nose']*.008*k; c[:,0]*=1+f['nosew']*.35*k; c[:,1]-=f['chin']*.008*g(0,-.140,1.466,.022); c[:,0]+=np.sign(x)*f['cheek']*.006*g(.060,-.085,1.550,.024); c[:,1]-=f['brow']*.0025*g(.022,-.145,1.594,.018); c[:,0]*=1+f['skull']*.05*ss(1.57,1.62,z); return c
def rot(axis,ang):
    a=np.array(axis,float); a/=norm(a); K_=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]); return np.eye(3)+math.sin(ang)*K_+(1-math.cos(ang))*K_@K_
def align(a,b):
    a=a/norm(a); b=b/norm(b); v=np.cross(a,b); s=norm(v); return np.eye(3) if s<1e-8 else rot(v,math.atan2(s,a@b))
def solve(pose):
    """pose: bone -> {'euler':[pitch,roll,yaw] degrees, local} or {'dir':[x,y,z] in body space,'twist':deg}"""
    R={};T={}
    for b in BONES:
        par=PARENT[b]; Rp=np.eye(3) if par is None else R[par]; q=pose.get(b,{}); 
        if 'dir' in q: d=J[b]*0+TIP[b]-J[b]; r=align(Rp@d,np.array(q['dir'],float))@Rp; r=rot(r@d,math.radians(q.get('twist',0)))@r
        else:
            e=[math.radians(v) for v in q.get('euler',(0,0,0))]; r=Rp@rot((0,0,1),e[2])@rot((0,1,0),e[1])@rot((1,0,0),e[0])
        R[b]=r; T[b]=J[b]+np.array(pose.get('move',(0,0,0))) if par is None else T[par]+R[par]@(J[b]-J[par])
    return R,T
def skin(co,w,R,T):
    out=np.zeros_like(co,dtype=float)
    for i,b in enumerate(BONES):
        k=w[:,i:i+1]
        if k.max()>0: out+=k*((co-J[b])@R[b].T+T[b])
    return out
