"""Builds the shared body and every swappable part. Run once: blender -b body.blend -P base.py"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
import time,bmesh
T0=time.time()
def log(*a): print("LOG",round(time.time()-T0,1),*a,flush=True)
sc=bpy.context.scene; b=bpy.data.objects['GEO-body_male_realistic']; b.location.x=0; bpy.context.view_layer.update()
eyes=[bpy.data.objects['GEO-body_male_realistic.eye.'+s] for s in 'LR']; EC=[np.array(e.matrix_world.translation) for e in eyes]; cx=(EC[0]+EC[1])[0]/2; EC=[e-[cx,0,0] for e in EC]
m=b.modifiers[0]; m.levels=m.render_levels=2; dg=bpy.context.evaluated_depsgraph_get(); dg.update(); me=bpy.data.meshes.new_from_object(b.evaluated_get(dg))
co=shape(coords(me),edges(me),.3); setco(me,co); 
def carve(px,py,pz,r,dx,dy,dz):
    s=np.where(co[:,0]>=0,1.,-1.); w_=np.exp(-(((abs(co[:,0])-px)**2+(co[:,1]-py)**2+(co[:,2]-pz)**2)/r**2)); co[:,0]+=s*dx*w_*(px>0); co[:,1]+=dy*w_; co[:,2]+=dz*w_
co=co.astype(float)
for q in ((.026,-.142,1.594,.014,0,-.0050,-.0030),(.033,-.136,1.5805,.0070,0,-.0008,-.0036),(.033,-.134,1.5665,.0070,0,0,.0014),(0,-.156,1.575,.012,0,-.0060,0),(0,-.170,1.547,.012,0,-.0060,-.0020),(.050,-.098,1.518,.018,-.0060,.002,0),(.062,-.085,1.552,.016,.0030,-.003,0),(.058,-.045,1.478,.020,.0050,0,0),(0,-.138,1.466,.016,0,-.0060,-.001),(0,-.150,1.497,.007,0,-.0015,0)): carve(*q)
setco(me,co); nn=normals(me); F=polys(me); p,x,y,z,da,arm,neck=fields(co); ta,_,_,La=limb(p,S,El,W,np.array([0,1.,0])); GL=.500
log('source',len(co))
# ---------------- figure, cut into overlapping pieces so each gets its own budget
# half-widths measured on the standing figure of the reference video
tl,thl,rl,Ll=limb(p,H,K,A,np.array([0,1.,0])); _,tha,ra,_=limb(p,S,El,W,np.array([0,1.,0])); leg=(~arm)&(z<.80); sx=co[:,0]; E_=edges(me)
tgt=np.interp(z,[.16,.26,.30,.35,.42,.50,.58,.66,.74,.80],[.030,.040,.058,.078,.079,.074,.078,.084,.092,.095]); add=np.where(leg,np.clip(tgt-rl,0,.05)*.85,0)*ss(.80,.74,z)
fold=lambda c,w:np.exp(-(((z-c)/w)**2)); add+=leg*(.006*np.sin(thl*2+z*60)*fold(.36,.05)+.005*np.sin(thl*3-z*70)*fold(.52,.045)+.005*np.sin(thl*2+z*55)*fold(.76,.04))
ta_t=np.interp(ta,[-.02,.10,.26,.33,.42,.49,.52],[.050,.056,.054,.053,.053,.049,.036]); add+=np.where(arm,np.clip(ta_t-ra,0,.03)*.85,0)*ss(.02,.07,ta)+arm*.0035*np.sin(tha*2+ta*70)*np.exp(-((ta-La)/.05)**2)
bk=y>-.02; tor=(~arm)&(z>.85); vest=tor*ss(.004,-.004,np.maximum(np.maximum(x-.135,z-1.372),1.074-z)); belt_=tor*ss(.004,-.002,abs(z-1.050)-.024)
pack=tor*bk*ss(.004,-.003,box(sx,z,-.074,.056,1.112,1.345,.012)); add+=.0045+vest*.008+belt_*.013+pack*.012
suit=co+nn*add[:,None]; lw=leg*ss(.80,.74,z)*.8+arm*ss(.03,.08,ta)*ss(GL,GL-.05,ta)*.5; suit=smooth(suit,E_,lw,14)
trunk=submesh('trunk',suit,F,(neck<.004)&~(arm&(ta>GL+.012))&(z>.245)); reduce(trunk,4200)
hand=co+nn*(.0015+.0085*ss(GL+.050,GL+.004,ta))[:,None]          # flared cuff
hands=submesh('hands',hand,F,arm&(ta>GL)); reduce(hands,1900)
def boot(sg):
    k=(z<.318)&(co[:,0]*sg>0)&~arm; q=co+nn*(.015+(np.clip(np.interp(z,[.12,.17,.25,.32],[.050,.056,.066,.070])-rl,.010,.045)-.015)*ss(.10,.17,z))[:,None]; q[:,1]=np.where((q[:,1]<-.03)&(z<.13),-.03+(q[:,1]+.03)*1.10,q[:,1]); o=submesh('boot',q,F,k); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary]); bmesh.ops.triangulate(bm,faces=[q for q in bm.faces if len(q.verts)>4]); bm.to_mesh(o.data); bm.free()
    mod(o,'REMESH',mode='VOXEL',voxel_size=.005); c=coords(o.data); c=smooth(c,edges(o.data),np.ones(len(c))*(.25+.75*ss(.1,.04,c[:,2])),40); c[:,2]=np.where(c[:,2]<.020,-.016,c[:,2]); setco(o.data,c)
    n=normals(o.data); n[:,2]=0; c=c+n*(.007*(c[:,2]<.022))[:,None]; setco(o.data,c); return reduce(o,620)
bts=[boot(1),boot(-1)]
for o in (trunk,hands,*bts): q=o.data.attributes.new('boot','FLOAT','POINT'); q.data.foreach_set('value',np.full(len(o.data.vertices),float(o in bts),np.float32))
body=join('body',[trunk,hands,*bts]); log('body tris',tris(body))
head=submesh('head',co,F,(neck>-.075)&(z>1.36)&(~arm)&(x<.14)); reduce(head,9000)
def ball(c):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=16,v_segments=10,radius=.0121); q=bpy.data.meshes.new('e'); bm.to_mesh(q); bm.free(); o=bpy.data.objects.new('e',q); sc.collection.objects.link(o); setco(q,coords(q)+c); return o
head=join('head',[head,ball(EC[0]),ball(EC[1])]); log('head tris',tris(head))
# ---------------- low-poly head: a hand-laid grid wrapped onto the detailed one, features only painted
HB=BVHTree.FromPolygons([Vector(v) for v in coords(head.data)],[tuple(q.vertices) for q in head.data.polygons])
AZ=[0,7.5,15,21,28,43,60,78,97,118,148,180]; RZ=[1.392,1.426,1.452,1.465,1.486,1.5015,1.5115,1.5235,1.5295,1.5365,1.5600,1.5700,1.5830,1.5930,1.628,1.660,1.677]
def ring_r(a,zz):
    cy=-.045 if zz>1.46 else -.045+.022*min((1.46-zz)/.04,1); d=Vector((math.sin(a),-math.cos(a),0)); h=HB.ray_cast(Vector((0,cy,zz))+d*.3,-d,.3)[0]; return (math.hypot(h.x,h.y-cy) if h else .05),cy
def skull(az,zz):
    "radius with the ear removed"
    if 74<az<112 and 1.528<zz<1.614: r0,c0=ring_r(math.radians(72),zz); r1,_=ring_r(math.radians(113),zz); return r0+(r1-r0)*(az-72)/41,c0
    return ring_r(math.radians(az),zz)
full=AZ+[360-a for a in AZ[-2:0:-1]]; V=[];Fq=[]; n=len(full)
for zz in RZ:
    for a in full: r,cy=skull(min(a,360-a),zz); t=math.radians(a); V.append((math.sin(t)*r,cy-math.cos(t)*r,zz))
# nose laid out by hand on the measured profile. row height: (ridge y), (edge of the ridge x,y), (foot on the cheek x,y)
NOSE={1.5235:(-.1505,(.0080,-.1490),(.0180,-.1415)),   # where it meets the lip
      1.5295:(-.1660,(.0085,-.1605),(.0188,-.1440)),   # underside edge and wings
      1.5365:(-.1685,(.0078,-.1635),(.0190,-.1420)),   # tip
      1.5600:(-.1578,(.0056,-.1550),(.0150,-.1360)),   # bridge
      1.5700:(-.1515,(.0056,-.1485),(.0146,-.1375)),   # between the eyes
      1.5830:(-.1475,(.0075,-.1460),(.0175,-.1420)),   # root
      1.5930:(-.1465,(.0090,-.1462),(.0200,-.1460))}   # brow
for zi,(y0,e,f) in NOSE.items():
    r_=RZ.index(zi)*n; V[r_]=(0.,y0,zi)
    for a,(x_,y_) in ((7.5,e),(15,f)): V[r_+full.index(a)]=(x_,y_,zi); V[r_+full.index(360-a)]=(-x_,y_,zi)
V.append((0,-.045,1.6847)); top=len(V)-1
for i in range(len(RZ)-1):                               # triangles mirrored left to right
    for j in range(n): k=(j+1)%n; a_,b_,c_,d_=i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j; Fq+=[(a_,b_,d_),(b_,c_,d_)] if j<n//2 else [(a_,b_,c_),(a_,c_,d_)]
Fq+=[((len(RZ)-1)*n+j,(len(RZ)-1)*n+(j+1)%n,top) for j in range(n)]
ear=submesh('ear',co,F,(x>.0705)&(y>-.052)&(y<.020)&(z>1.534)&(z<1.606)); reduce(ear,44); headlow=join('head_low',[mesh('head_low',V,Fq),ear]); log('head low',tris(headlow))
# ---------------- hair: one solid faceted mass with an angular cut hairline
def hairgrid(name,cols,rows,side,crown,quiff,jag=0.,seed=2):
    rng=np.random.default_rng(seed); full=cols+[360-a for a in cols[-2:0:-1]]; n=len(full); V=[];Fq=[]; Rn=rng.random((rows+1,n,2))
    for i in range(rows+1):
        for q,a in enumerate(full):
            az=min(a,360-a); ca=math.cos(math.radians(az)); hz=float(hairline(az,name)); v=max(i-1,0)/(rows-1); zz=hz+(1.668-hz)*(1-(1-v)**1.25); r,cy=skull(az,min(zz,1.676)); t=math.radians(a)
            if i==0: r-=.004; up=0
            else: k=(Rn[i,q,0]-.45)*jag; r+=side*(.8+.2*min(v*3,1))+quiff*max(ca,0)**1.5*(1-v)**.7+crown*.5*max(-ca,0)*v+k; up=(side+crown*max(.35,.6-.4*ca))*v*.9+k*.5*v+(Rn[i,q,1]-.5)*jag*.8*(1 if i>1 else .6)-.003*(i==1)
            r*=1-.20*v**4; V.append((math.sin(t)*r,cy-math.cos(t)*r,zz+up))
    V.append((0,-.030,1.6847+side*.8+crown*.60)); top=len(V)-1
    for i in range(rows):
        for j in range(n): k=(j+1)%n; Fq.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j))
    Fq+=[(rows*n+j,rows*n+(j+1)%n,top) for j in range(n)]; return mesh(name,V,Fq)
hs_=hairgrid('hair_short',[0,20,36,50,58,68,82,88,101,112,140,180],5,.0100,.012,.0075)
hc=hairgrid('hair_curly',[0,14,27,39,50,58,69,82,88,101,112,128,145,163,180],6,.0135,.012,.008,.026)
hb=hairgrid('hair_braids',[0,10.5,21,31.5,42,52.5,63,72,82,88,101,112,140,180],5,.0055,.004,.001)
P_=[(0,.052,1.592,.012),(0,.082,1.592,.024),(0,.104,1.568,.017),(0,.116,1.545,.022),(0,.124,1.505,.013),(0,.126,1.478,.003)]; V=[];Fq=[]
for X,Y,Z,r in P_:
    for j in range(5): a=2*math.pi*j/5; V.append((X+math.cos(a)*r,Y+math.sin(a)*r*.6,Z+math.sin(a)*r*.7))
for i in range(5):
    for j in range(5): Fq.append((i*5+j,i*5+(j+1)%5,(i+1)*5+(j+1)%5,(i+1)*5+j))
hb=join('hair_braids',[hb,mesh('pony',V,Fq)])
# ---------------- turban: crossing wraps over a cap
nu,nv=44,15; V=[];Fq=[]
for i in range(nu):
    for j in range(nv):
        a=2*math.pi*i/nu; v=j/(nv-1); el=math.pi*.5*(v**.85)-.10; low=-.012+.044*(.5-.5*math.cos(a))+.024*math.sin(a)**2; r=np.array([.097,.121,.090]); d=np.array([math.sin(a)*math.cos(el),-math.cos(a)*math.cos(el),math.sin(el)])
        up=el>.80+.18*math.cos(a+.5); w=math.cos(((el-.45*math.sin(a+1)) if up else (el+.26*math.sin(a+.4)))*8.5)+(.5 if up else 0); bulge=.012*math.cos(el)*abs(math.sin(a)); w*=math.cos(el)**.6; V.append(np.array([0,-.040,1.612-low*(1-v)+0])+d*(r+.006*w+bulge))
for i in range(nu):
    for j in range(nv-1): Fq.append((i*nv+j,((i+1)%nu)*nv+j,((i+1)%nu)*nv+j+1,i*nv+j+1))
tb=mesh('turban',V,Fq); bm=bmesh.new(); bm.from_mesh(tb.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.001); be=[e for e in bm.edges if e.is_boundary]; r=bmesh.ops.extrude_edge_only(bm,edges=be); [setattr(v,'co',v.co+(Vector((0,-.04,1.60))-v.co)*.22) for v in r['geom'] if isinstance(v,bmesh.types.BMVert)]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(tb.data); bm.free()
log('hair',tris(hc),tris(hs_),tris(hb),tris(tb))
# ---------------- belt with pouches
bx=(~arm); Q=[];
def ring(z0,l):
    k=bx&(abs(z-z0)<.012); q=suit[k]-[0,-.025,0]; a=np.arctan2(q[:,0],q[:,1]); r=np.hypot(q[:,0],q[:,1]); g=np.linspace(0,2*np.pi,28,endpoint=False); return g,np.array([r[abs((a-h+np.pi)%(2*np.pi)-np.pi)<.12].max() for h in g])+l
g,R=ring(.965,.0075); prof=[(-.021,0),(-.021,.007),(.021,.007),(.021,0)]; V=[];Fq=[]
for i in range(28):
    for h,o_ in prof: V.append((math.sin(g[i])*(R[i]+o_),math.cos(g[i])*(R[i]+o_)-.025,.965+h+.010*math.cos(g[i])))
for i in range(28):
    for j in range(3): Fq.append((i*4+j,((i+1)%28)*4+j,((i+1)%28)*4+j+1,i*4+j+1))
items=[mesh('belt',V,Fq)]
def pouch(deg,w,h,d,dz):
    a=math.radians(deg); r=np.interp(a%(2*np.pi),np.r_[g,2*np.pi],np.r_[R,R[0]])+.006; bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.bevel(bm,geom=bm.edges[:],offset=.10,segments=1,affect='EDGES'); q=bpy.data.meshes.new('p'); bm.to_mesh(q); bm.free(); c=coords(q)*[w,d,h]; c[:,1]+=d/2; c[:,1]*=np.where(c[:,2]>h*.1,1.12,1)
    o=bpy.data.objects.new('p',q); sc.collection.objects.link(o); out=np.array([math.sin(a),math.cos(a),0]); sx=np.array([math.cos(a),-math.sin(a),0]); setco(q,c[:,:1]*sx+c[:,1:2]*out+c[:,2:]*[0,0,1]+out*r+[0,-.025,.965+dz+.010*math.cos(a)]); return o
items+=[pouch(28,.080,.090,.044,-.008),pouch(33,.058,.115,.046,-.085),pouch(-50,.080,.076,.040,-.008),pouch(98,.050,.060,.028,-.004),pouch(180,.052,.046,.008,0)]
belt=join('belt_pouches',items); log('belt',tris(belt))
# ---------------- cloth, simulated on the body in rest pose, then reduced
def collider(o):
    k=o.copy(); k.data=o.data.copy(); sc.collection.objects.link(k); k.modifiers.new('c','COLLISION'); k.collision.thickness_outer=.006; k.collision.cloth_friction=25; return k
full=join('col',[submesh('c1',suit,F,~arm|(ta<.3))]); reduce(full,9000); bpy.data.objects.remove(full)
def grid(nu,nv,fn,wrap=False):
    V=np.array([fn(i/(nu if wrap else nu-1),j/(nv-1)) for i in range(nu) for j in range(nv)]); Fg=[]
    for i in range(nu if wrap else nu-1):
        for j in range(nv-1): a=i*nv+j; q=((i+1)%nu)*nv+j; Fg.append((a,q,q+1,a+1))
    return V,Fg
allF=[tuple(map(int,q)) for q in F]; bv=BVHTree.FromPolygons([Vector(v) for v in suit],allF)
def out(q,d):
    "push a point to at least d outside the body"
    q=Vector(q); h=bv.find_nearest(q); s=(q-h[0]).dot(h[1]); return np.array(h[0]+h[1]*d) if s<d else np.array(q)
# cowl: a rolled collar that spills over the shoulders, folds coil around the neck
ridge=lambda t:(1-abs(2*(t%1)-1))**1.4
def cowl(u,v,k=1.,up=0.):
    a=2*math.pi*u; s,c=math.sin(a),math.cos(a); bk=.5+.5*c; rt=.092+.012*bk; zt=1.425+.080*bk
    rh=math.hypot(s*.196,c*(.180 if c>0 else .150))*k; zh=up+1.285+.095*s*s-.012*(1-abs(s))**1.5+.018*math.sin(a+.7); cy=-.030
    if v<.16: t=v/.16; r=rt-.012*(1-t); zz=zt-.055*(1-t)
    else: t=(v-.16)/.84; r=rt+(rh-rt)*t**.72+.012*math.sin(min(t*5,math.pi)); zz=zt+.014*math.sin(min(t*6,math.pi))-(zt-zh)*t**1.5
    q=out((s*r,cy+c*r*1.08,zz),.016 if v>.16 else .004); d=np.array([s*.8,c*.8,.6]); t=max((v-.16)/.84,0)
    f=ridge(t*3.1+.55*math.sin(a-.5)+.10*math.sin(3*a)); f2=ridge(t*1.7-.8*math.sin(a+1.1)+.3); return q+d*(.021*f+.008*f2)*min(t*5,1)*(1-.45*t)
def soft(o,it): setco(o.data,smooth(coords(o.data),edges(o.data),np.ones(len(o.data.vertices)),it,.5)); return o
V,Fg=grid(60,24,cowl,True); cw=soft(mesh('scarf_cowl',V,Fg),4); thicken(cw,.006); reduce(cw,2600)
V,Fg=grid(44,14,lambda u,v:cowl(u,v,.66,.075),True); wr=soft(mesh('scarf_wrap',V,Fg),3); thicken(wr,.005); reduce(wr,1500)
# tails: hang straight down from the most protruding point of the back
def tail(name,xc,x1,z0,z1,w0,w1,ragged,nfold,lift):
    NU,NV=20,26; Y=np.zeros((NU,NV)); X=np.zeros((NU,NV)); Z=np.zeros((NU,NV))
    for i in range(NU):
        u=i/(NU-1); top=-1.; end=z1+ragged*(.8*abs(((u*2.6+.2)%1)-.5)+1.1*abs(u-.45)**1.3+.12*math.sin(u*37))
        for j in range(NV):
            v=j/(NV-1); zz=z0+(end-z0)*v; w=w0+(w1-w0)*v; xx=xc+(x1-xc)*v+(u-.5)*w; r=bv.ray_cast(Vector((max(min(xx,.165),-.165),.6,zz)),Vector((0,-1,0)))[0]; yb=(r.y if r else max(top-.024,.02))+.020; top=max(top-.004,yb); edge=max(abs(xx)-.150,0)
            Y[i,j]=top+lift*v*v+.016*ridge(u*nfold+.25*math.sin(v*4))*min(.35+v*1.5,1)-edge*.9; X[i,j]=xx+.008*math.sin(v*6+u*3); Z[i,j]=zz
    V=np.stack([X,Y,Z],2).reshape(-1,3); Fg=[(i*NV+j,(i+1)*NV+j,(i+1)*NV+j+1,i*NV+j+1) for i in range(NU-1) for j in range(NV-1)]; o=mesh(name,V,Fg); thicken(o,.005); return reduce(o,1100)
tl_=tail('scarf_tail_long',.090,.098,1.395,.800,.150,.120,.20,3.2,.015); ts=tail('scarf_tail_short',-.105,-.110,1.395,1.045,.160,.175,.045,3.6,.01)
def stream(u,v):
    s=u; w=.150*(1+.25*math.sin(s*5))*(1-.75*s**2.2); return (-.02+.86*s,.085+.10*s+.040*math.sin(s*9)+.012*ridge(v*2.6+s),1.415-.05*s+.035*math.sin(s*7+.6)+(v-.5)*w-(.03*abs(v-.5) if s>.9 else 0))
V,Fg=grid(34,10,stream); sr=mesh('scarf_stream',V,Fg); thicken(sr,.005); log('cloth',tris(cw),tris(tl_),tris(ts),tris(sr))
# worm-rider hooks: pole through the fist, curved hook above it
def tube(P,R,n=6):
    P=np.array(P); V=[];Fq=[]
    for i,c in enumerate(P):
        t=P[min(i+1,len(P)-1)]-P[max(i-1,0)]; t/=norm(t); a=np.cross(t,[0,1,.13]); a/=norm(a); b_=np.cross(t,a)
        for j in range(n): q=2*math.pi*j/n; V.append(c+(a*math.cos(q)+b_*math.sin(q))*R[i])
    for i in range(len(P)-1):
        for j in range(n): Fq.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    return V,Fq+[tuple(range(n))[::-1],tuple((len(P)-1)*n+j for j in range(n))]
hk=[]
for sg in (1,-1):
    h=(W-El)/norm(W-El)*[sg,1,1]; o=W*[sg,1,1]+h*.085+np.array([-sg*.020,-.012,-.01]); ox=np.array([sg,0,0.])-h*h[0]*sg; ox/=norm(ox)
    P=[o+h*t for t in (.92,.5,.2,.0,-.05)]; Rk=[.013,.013,.014,.015,.015]
    for k in range(1,9): q=k/8*math.pi*1.05; P.append(o-h*.05-h*math.sin(q)*.100+ox*(1-math.cos(q))*.075); Rk.append(.017*(1-k/8)**.6+.002)
    hk.append(mesh('h',*tube(P,Rk)))
join('hooks',hk)
# ---------------- coat skirt for uniforms
V=[];Fq=[]; n=30; ZZ=[.985,.88,.74,.56,.37]
for i in range(n+1):
    a=math.pi+.10+(2*math.pi-.20)*i/n; r=np.interp(a%(2*np.pi),np.r_[g,2*np.pi],np.r_[R,R[0]])
    for k,zz in enumerate(ZZ): q=r+.004+.052*k/4*(1+.5*abs(math.sin(a)))+.010*(k/4)*math.sin(a*9); V.append((math.sin(a)*q,math.cos(a)*q*(1+.25*k/4)-.025,zz))
for i in range(n):
    for k in range(4): Fq.append((i*5+k,i*5+k+1,(i+1)*5+k+1,(i+1)*5+k))
sk=mesh('coat_skirt',V,Fq); mod(sk,'SOLIDIFY',thickness=.006,offset=1)
# ---------------- curved bone knife, held in the right fist
V=[];Fq=[]; hp=(W+(W-El)/norm(W-El)*.085)*[-1,1,1]; hd=(W-El)/norm(W-El)*[-1,1,1]; fw=np.array([0,-1,0.])-hd*(np.array([0,-1,0.])@hd); fw/=norm(fw); sd=np.cross(hd,fw)
for i in range(15):
    s=-.055+.335*i/14; r=.012 if s<.06 else .015*(1-((s-.06)/.225)**1.8)+.0006; c=hp+hd*.012+fw*s+hd*(.10*max(s-.05,0)**1.4*2.2)
    for j in range(6): a=2*math.pi*j/6; V.append(c+hd*math.cos(a)*r*1.25+sd*math.sin(a)*r*.45)
for i in range(14):
    for j in range(6): Fq.append((i*6+j,i*6+(j+1)%6,(i+1)*6+(j+1)%6,(i+1)*6+j))
Fq+=[tuple(range(6))[::-1],tuple(84+j for j in range(6))]; kn=mesh('knife',V,Fq)
# ---------------- sheath slung across the lower back
V=[];Fq=[]
bs=lambda X,Z:(lambda r:(r.y if r else .10))(bv.ray_cast(Vector((X,.5,Z)),Vector((0,-1,0)))[0])
for i in range(12):
    s=i/11; X=.020+.150*s; Z=1.165-.40*s; r=.0125 if s<.24 else (.021 if s<.30 else .017*(1-.45*(s-.3)/.7)); Y=max(bs(X,Z),.085+.03*(1-s))+.024
    for j in range(7): a=2*math.pi*j/7; V.append((X+math.cos(a)*r*.93,Y+math.sin(a)*r*.75,Z+math.cos(a)*r*.36))
for i in range(11):
    for j in range(7): Fq.append((i*7+j,i*7+(j+1)%7,(i+1)*7+(j+1)%7,(i+1)*7+j))
Fq+=[tuple(range(7))[::-1],tuple(77+j for j in range(7))]; mesh('sheath',V,Fq)
# ---------------- finish: normals out, UV, weights, occlusion, texel maps
PARTS=dict(body=2048,head=1024,hair_curly=512,hair_short=512,hair_braids=512,turban=1024,belt_pouches=1024,scarf_tail_long=1024,scarf_tail_short=1024,scarf_cowl=1024,scarf_wrap=1024,scarf_stream=1024,hooks=512,coat_skirt=1024,knife=256,sheath=512)
RIG=dict(hair_curly='head',hair_short='head',hair_braids='head',turban='head',belt_pouches='pelvis',knife='handR',sheath='spine')
for o in list(bpy.data.objects):
    if o.name not in PARTS and not o.name.endswith('_single') and o is not headlow and o.name!='head_low': bpy.data.objects.remove(o)
KEEP={}
LOW=dict(body=1600,turban=270,scarf_tail_long=170,scarf_tail_short=150,scarf_stream=190,scarf_cowl=330,scarf_wrap=270,coat_skirt=220,knife=60,sheath=70,hooks=190)
for k,res in PARTS.items():
    mid=bpy.data.objects[k]; mid.data.polygons.foreach_set('use_smooth',np.ones(len(mid.data.polygons),bool))
    if k in ('knife','coat_skirt','sheath','hooks','head','hair_curly','hair_short','hair_braids'): bm=bmesh.new(); bm.from_mesh(mid.data); (bmesh.ops.recalc_face_normals(bm,faces=bm.faces) if k!='head' else None); bm.to_mesh(mid.data); bm.free()
    others=[bpy.data.objects['body']] if k.startswith('scarf') or k in('belt_pouches','coat_skirt') else ([bpy.data.objects['head']] if k.startswith('hair') or k=='turban' else [])
    ao=vertex_ao(mid,others,60 if k=='head' else 90); o=mid
    if k=='head': o=headlow; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
    elif k+'_single' in bpy.data.objects: o=bpy.data.objects[k+'_single']; reduce(o,int(LOW[k]/2.25)); mod(o,'SOLIDIFY',thickness=o['th'],offset=1)
    elif k in LOW: o=mid.copy(); o.data=mid.data.copy(); sc.collection.objects.link(o); reduce(o,LOW[k],k=='body')
    KEEP[k]=(o,mid); o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),bool))
    unwrap(o); c=coords(o.data); w=np.zeros((len(c),len(BONES))); I={q:i for i,q in enumerate(BONES)}
    if k in ('body','head'):
        w=weights(c)
        if k=='head': w[:]*=0; a=ss(1.43,1.50,c[:,2]+.30*(c[:,1]+.03)*-1*0); e=ss(1.40,1.435,c[:,2]); w[:,I['chest']]=1-e; w[:,I['neck']]=e*(1-a); w[:,I['head']]=e*a; q=(c[:,2]>1.455)&(c[:,1]<-.075); w[q]=0; w[q,I['head']]=1
    elif k in RIG: w[:,I[RIG[k]]]=1
    elif k=='scarf_stream': w[:,I['chest']]=1
    elif k=='hooks': w[:,I['handL']]=c[:,0]>0; w[:,I['handR']]=c[:,0]<=0
    elif k.startswith('scarf_tail'): a=ss(1.25,.85,c[:,2])*(c[:,1]>0); w[:,I['chest']]=1-a; w[:,I['spine']]=a*.5; w[:,I['pelvis']]=a*.5
    elif k in ('scarf_cowl','scarf_wrap'): a=ss(1.45,1.52,c[:,2])*.5; r_=ss(.13,.23,abs(c[:,0]))*.55; w[:,I['chest']]=(1-a)*(1-r_); w[:,I['neck']]=a*(1-r_); w[:,I['armL']]=r_*(c[:,0]>0); w[:,I['armR']]=r_*(c[:,0]<0)
    elif k=='coat_skirt': a=ss(.90,.45,c[:,2])*.6; sL=ss(-.10,.10,c[:,0]); w[:,I['pelvis']]=1-a; w[:,I['legL']]=a*sL; w[:,I['legR']]=a*(1-sL)
    for i,bn_ in enumerate(BONES):
        if w[:,i].max()>.001:
            vg=o.vertex_groups.new(name=bn_)
            for v in np.where(w[:,i]>.001)[0]: vg.add([int(v)],float(w[v,i]),'REPLACE')
    ex={}
    if k=='body': bt=np.empty(len(c),np.float32); o.data.attributes['boot'].data.foreach_get('value',bt); b2,m2=texmap(o,res,bt); ex['boot']=(b2[m2][:,6]>.5).astype(np.float32)
    buf,mk=texmap(o,res); T_=buf[mk]; FL=texmap(o,res,flat=True)[0][mk][:,3:6]; T_=bake_from(o,mid,ao,T_,.030 if k.startswith('scarf') else .016) if o is not mid else texmap(o,res,ao)[0][mk]; 
    if k=='head':                                              # the face is painted on its own low surface, so features stay crisp
        lo=texmap(o,res)[0][mk]; X_,Y_,Z_=abs(lo[:,0]),lo[:,1],lo[:,2]; f_=Y_<-.095; T_[f_,:3]=lo[f_,:3]
        q_=(Y_<-.132)&(((Z_>1.519)&(Z_<1.548)&(X_<.024))|((Z_>1.494)&(Z_<1.511)&(X_<.032))); T_[q_,3:6]=lo[q_,3:6]; T_[q_,6]=np.quantile(T_[f_,6],.6)
    mix=.22 if k=='head' else (.18 if k in LOW else 1.); T_[:,3:6]=T_[:,3:6]*(1-mix)+FL*mix; T_[:,3:6]/=np.maximum(norm(T_[:,3:6],axis=1),1e-9)[:,None]
    o.data.set_sharp_from_angle(angle=math.radians(dict(head=44,body=38,turban=35).get(k,14 if k.startswith('hair') else 38)))
    np.savez(ROOT+'/parts/'+k+'.npz',**ex,w=w.astype(np.float32),d=T_,m=mk,res=res,ec=np.array(EC)); log(k,tris(o),'tris') #(ROOT+'/parts/'+k+'.npz',w=w.astype(np.float32),d=T_,m=mk,res=res,ec=np.array(EC)); log(k,tris(o),'tris; texture used',round(mk.mean(),2))
for k,(o,mid) in KEEP.items():
    if o is not mid: bpy.data.objects.remove(mid)
    o.name=k; o.data.name=k
bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/parts.blend',compress=True); log('saved')
