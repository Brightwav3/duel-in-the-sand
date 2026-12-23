"""blender -b ../kit/parts.blend -P pack.py -- <ual1.zip> <ual2.zip>    characters + retargeted moves -> build/data.bin + build/data.json"""
import sys,os,json,struct,zipfile,subprocess; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,os.path.join(HERE,'../kit')]
import assemble as KIT
from lib import *
import looks
Z1,Z2=sys.argv[sys.argv.index('--')+1:][:2]; OUT=HERE+'/build/'; blob=bytearray(); KIT.CH.update(looks.CAST)
def add(a):
    while len(blob)%4: blob.append(0)
    o=len(blob); blob.extend(a if isinstance(a,(bytes,bytearray)) else a.tobytes()); return [o,len(blob)-o]
# ---------------------------------------------------------------- moves
C=np.array([[1,0,0],[0,0,-1],[0,1,0.]])                       # glTF y-up -> kit z-up, facing -Y
def qm(q): x,y,z,w=q/norm(q); return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def mq(m):
    q=np.empty(4); t=np.trace(m)
    if t>0: s=math.sqrt(t+1)*2; q[:]=((m[2,1]-m[1,2])/s,(m[0,2]-m[2,0])/s,(m[1,0]-m[0,1])/s,s/4)
    else:
        i=int(np.argmax(np.diag(m))); j=(i+1)%3; k=(i+2)%3; s=math.sqrt(max(1+m[i,i]-m[j,j]-m[k,k],1e-12))*2; q[i]=s/4; q[j]=(m[j,i]+m[i,j])/s; q[k]=(m[k,i]+m[i,k])/s; q[3]=(m[k,j]-m[j,k])/s
    return q/norm(q)
class Src:
    def __init__(s,z,name,names):
        b=zipfile.ZipFile(z).read(name); l=struct.unpack('<I',b[12:16])[0]; s.j=j=json.loads(b[20:20+l]); s.bin=b[28+l:]; s.par={c:i for i,n in enumerate(j['nodes']) for c in n.get('children',[])}; s.id={n.get('name'):i for i,n in enumerate(j['nodes'])}; s.names=names; s.an={a['name']:a for a in j['animations']}
    def acc(s,i):
        a=s.j['accessors'][i]; v=s.j['bufferViews'][a['bufferView']]; n=dict(SCALAR=1,VEC3=3,VEC4=4)[a['type']]; dt={5126:np.float32,5122:np.int16,5120:np.int8}[a['componentType']]; r=np.frombuffer(s.bin,dt,a['count']*n,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n).astype(float); return r if dt==np.float32 else np.maximum(r/np.iinfo(dt).max,-1)
    def load(s,clip):
        a=s.an[clip]; tr={}
        for c in a['channels']:
            q=a['samplers'][c['sampler']]; assert q.get('interpolation','LINEAR') in('LINEAR','STEP'); tr[(c['target']['node'],c['target']['path'])]=(s.acc(q['input'])[:,0],s.acc(q['output']))
        s.tr=tr; return max(t[0][-1] for t in tr.values())
    def val(s,n,p,t):
        nd=s.j['nodes'][n]; k=s.tr.get((n,p))
        if k is None: return np.array(nd.get(p,dict(translation=[0,0,0],rotation=[0,0,0,1],scale=[1,1,1])[p]),float)
        T,V=k; i=int(np.clip(np.searchsorted(T,t)-1,0,len(T)-1)); m=min(i+1,len(T)-1); f=0 if m==i else np.clip((t-T[i])/(T[m]-T[i]),0,1); a,b=V[i],V[m]
        if p=='rotation' and a@b<0: b=-b
        r=a*(1-f)+b*f; return r/norm(r) if p=='rotation' else r
    def pose(s,t):
        W={}
        def w(n):
            if n not in W:
                R=qm(s.val(n,'rotation',t)); T=s.val(n,'translation',t); S_=s.val(n,'scale',t)
                if n in s.par: Rp,Tp,Sp=w(s.par[n]); W[n]=(Rp@R,Tp+Rp@(Sp*T),Sp*S_)
                else: W[n]=(R,T,S_)
            return W[n]
        return {b:(C@w(s.id[m])[0]@C.T,C@w(s.id[m])[1]) for b,m in s.names.items()}
g1='Animation Library[Standard]/Godot/AnimationLibrary_Godot_Standard.glb'; g2='Universal Animation Library 2 [Standard]/Unreal-Godot/UAL2_Standard.glb'
n1=dict(pelvis='DEF-hips',spine='DEF-spine.001',chest='DEF-spine.003',neck='DEF-neck',head='DEF-head'); n2=dict(pelvis='pelvis',spine='spine_01',chest='spine_03',neck='neck_01',head='Head')
for s_,l in (('L','l'),('R','r')):
    n1|={'arm'+s_:'DEF-upper_arm.'+s_,'fore'+s_:'DEF-forearm.'+s_,'hand'+s_:'DEF-hand.'+s_,'leg'+s_:'DEF-thigh.'+s_,'shin'+s_:'DEF-shin.'+s_,'foot'+s_:'DEF-foot.'+s_,'toe'+s_:'DEF-toe.'+s_,'mid'+s_:'DEF-f_middle.01.'+s_}
    n2|={'arm'+s_:'upperarm_'+l,'fore'+s_:'lowerarm_'+l,'hand'+s_:'hand_'+l,'leg'+s_:'thigh_'+l,'shin'+s_:'calf_'+l,'foot'+s_:'foot_'+l,'toe'+s_:'ball_'+l,'mid'+s_:'middle_01_'+l}
A1,A2=Src(Z1,g1,n1),Src(Z2,g2,n2); NEXT=dict(armL='foreL',foreL='handL',handL='midL',legL='shinL',shinL='footL'); NEXT|={k[:-1]+'R':v[:-1]+'R' for k,v in list(NEXT.items())}
bw=KIT.paint.load('body')['w']; bco=coords(KIT.LIB['body'].data).astype(float); ground=bco[:,2].min(); low=np.where(bco[:,2]<2)[0]
def retarget(src,clip):
    src.load('A_TPose'); rest=src.pose(0); d=rest['toeL'][1]-rest['footL'][1]; assert d[1]<0 and rest['armL'][1][0]>0,('facing',d); fix={}
    for b in BONES: fix[b]=align(TIP[b]-J[b],rest[NEXT[b]][1]-rest[b][1]) if b in NEXT else np.eye(3)
    ratio=(J['pelvis'][2]-J['footL'][2])/(rest['pelvis'][1][2]-rest['footL'][1][2]); dur=src.load(clip); n=int(round(dur*30))+1; Q=np.empty((n,17,4)); P=np.empty((n,3))
    for f in range(n):
        p=src.pose(min(f/30,dur)); R={b:p[b][0]@rest[b][0].T@fix[b] for b in BONES}; T={}; mv=(p['pelvis'][1]-rest['pelvis'][1])*ratio
        for b in BONES: T[b]=J[b]+mv if PARENT[b] is None else T[PARENT[b]]+R[PARENT[b]]@(J[b]-J[PARENT[b]])
        zmin=skin(bco,bw,R,T)[:,2].min(); mv[2]-=zmin-ground; P[f]=mv
        for i,b in enumerate(BONES):
            q=mq(R[b] if PARENT[b] is None else R[PARENT[b]].T@R[b]); Q[f,i]=q if f==0 or q@Q[f-1,i]>=0 else -q
    return Q,P,dur
import bvh
class Run:
    "one full step cycle of a recorded run, turned so that it heads to -Y and starts with the left foot passing the right one"
    names=dict(pelvis='Hips',spine='LowerBack',chest='Spine1',neck='Neck',head='Head')
    for s_,l in (('L','Left'),('R','Right')): names|={'arm'+s_:l+'Arm','fore'+s_:l+'ForeArm','hand'+s_:l+'Hand','mid'+s_:l+'HandIndex1','leg'+s_:l+'UpLeg','shin'+s_:l+'Leg','foot'+s_:l+'Foot','toe'+s_:l+'ToeBase'}
    def __init__(s,take,a,b):
        N,P_,O,Ch,M,_=bvh.load(HERE+f'/mocap/{take}.bvh'); M=M[1:]; s.I={n:i for i,n in enumerate(N)}; s.G,s.X=bvh.fk(N,P_,O,Ch,M); s.rest=bvh.fk(N,P_,O,Ch,np.zeros((1,M.shape[1]))); s.a,s.b=a,b
        for l in('Left','Right'):                         # the recording skeleton stands with legs apart, so its feet are tilted: lay them flat where they stand
            f,t=s.I[l+'Foot'],s.I[l+'ToeBase']; y=s.X[:,[f,t],1]; k=np.argsort((y-y.min(0)).sum(1))[:8]; u=s.G[k,f,1].mean(0); s.G[:,f]=s.G[:,f]@align(np.array([0,1.,0]),u)
        d=s.X[b,0]-s.X[a,0]; h=math.atan2(d[0],d[2]); c_,s_=math.cos(-h),math.sin(-h); s.H=np.array([[c_,0,s_],[0,1,0],[-s_,0,c_]])
    def get(s,G,X,H): return {b:(C@H@G[s.I[m]]@C.T,C@H@X[s.I[m]]) for b,m in s.names.items()}
    def pose(s,k):
        t=s.a+k*(s.b-s.a); i=int(t); f=t-i; g=s.G[i]*(1-f)+s.G[i+1]*f; u,_,v=np.linalg.svd(g); return s.get(u@v,s.X[i]*(1-f)+s.X[i+1]*f,s.H)
def qmul_(a,b): x,y,z,w=a; X,Y,Z,W_=b; return np.array([w*X+x*W_+y*Z-z*Y,w*Y-x*Z+y*W_+z*X,w*Z+x*Y-y*X+z*W_,w*W_-x*X-y*Y-z*Z])
def cycle(src,shift,n=40):
    "retarget; the small difference between the end and the start is spread over the whole step, flight phase stays"
    rest=src.get(src.rest[0][0],src.rest[1][0],np.eye(3)); fix={b:align(TIP[b]-J[b],rest[NEXT[b]][1]-rest[b][1]) if b in NEXT else np.eye(3) for b in BONES}
    leg=lambda q,b,m,e:norm(q[m][1]-q[b][1])+norm(q[e][1]-q[m][1]); ratio=(norm(J['shinL']-J['legL'])+norm(J['footL']-J['shinL']))/leg(rest,'legL','shinL','footL'); Q=np.empty((n+1,17,4)); P=np.empty((n+1,3)); lo=np.empty(n+1)
    for f in range(n+1):
        p=src.pose(f/n); R={b:p[b][0]@fix[b] for b in BONES}; P[f]=p['pelvis'][1]*ratio
        for i,b in enumerate(BONES):
            q=mq(R[b] if PARENT[b] is None else R[PARENT[b]].T@R[b]); Q[f,i]=q if f==0 or q@Q[f-1,i]>=0 else -q
    for i in range(17):
        e=qmul_(Q[n,i]*[-1,-1,-1,1],Q[0,i]); e=e if e[3]>=0 else -e
        for f in range(n+1): q=e*(f/n)+np.array([0,0,0,1.])*(1-f/n); Q[f,i]=qmul_(Q[f,i],q/norm(q)); Q[f,i]/=norm(Q[f,i])
    speed=norm((P[n]-P[0])[:2]); P-=np.linspace(0,1,n+1)[:,None]*(P[n]-P[0]); P[:,:2]-=P[:,:2].mean(0); P[:,2]-=J['pelvis'][2]
    for f in range(n+1):
        R={};T={}
        for i,b in enumerate(BONES): a=PARENT[b]; R[b]=qm(Q[f,i]) if a is None else R[a]@qm(Q[f,i]); T[b]=J[b]+P[f] if a is None else T[a]+R[a]@(J[b]-J[a])
        lo[f]=skin(bco,bw,R,T)[:,2].min()-ground
    P[:,2]-=np.quantile(lo,.12); k=int(round(shift*n)); o=(np.arange(n+1)-k)%n; print('LOW',np.round(lo-np.quantile(lo,.12),3)[::4],'stride',round(speed,2)); Q,P=Q[o],P[o]
    for f in range(1,n+1): Q[f]*=np.where((Q[f]*Q[f-1]).sum(1)<0,-1,1)[:,None]
    return Q,P,n/30
def passing(Q,P):
    "fraction of the loop at which the left foot passes the right one on its way forward"
    y=[]
    for f in range(len(Q)):
        R={};T={}
        for i,b in enumerate(BONES): a=PARENT[b]; R[b]=qm(Q[f,i]) if a is None else R[a]@qm(Q[f,i]); T[b]=J[b]+P[f] if a is None else T[a]+R[a]@(J[b]-J[a])
        y.append(T['footR'][1]-T['footL'][1])
    return next((f-1+(-y[f-1])/(y[f]-y[f-1]))/(len(y)-1) for f in range(1,len(y)) if y[f-1]<0<=y[f])
CL=dict(idle=(A1,'Sword_Idle'),walk=(A1,'Walk_Loop'),stalk=(A1,'Crouch_Fwd_Loop'),roll=(A1,'Roll'),hitA=(A1,'Hit_Chest'),hitB=(A1,'Hit_Head'),death=(A1,'Death01'),stand=(A1,'Idle_Loop'),sit=(A1,'Sitting_Idle_Loop'),sittalk=(A1,'Sitting_Talking_Loop'),talk=(A1,'Idle_Talking_Loop'),
 atkA=(A2,'Sword_Regular_A'),recA=(A2,'Sword_Regular_A_Rec'),atkB=(A2,'Sword_Regular_B'),recB=(A2,'Sword_Regular_B_Rec'),atkC=(A2,'Sword_Regular_C'),block=(A2,'Sword_Block'),dash=(A2,'Sword_Dash_RM'),knock=(A2,'Hit_Knockback'),getup=(A2,'LayToIdle'),fold=(A2,'Idle_FoldArms_Loop'),lantern=(A2,'Idle_Lantern_Loop'),throw=(A2,'OverhandThrow'),yes=(A2,'Yes'),heavy=(A1,'Sword_Attack'),stagger=(A2,'Idle_Shield_Break'))
clips={}
for k,(s_,n) in CL.items():
    Q,P,dur=retarget(s_,n); clips[k]=dict(n=len(Q),q=add(np.round(Q*32767).astype('<i2')),p=add(P.astype('<f4'))); print('CLIP',k,n,round(dur,2),'travel',np.round(P[-1]-P[0],2),'dip',round(P[:,2].min(),2),flush=True)
w_=passing(*retarget(A1,'Walk_Loop')[:2]); print('CLIP faze chuze',round(w_,3),'jog UAL',round(passing(*retarget(A1,'Jog_Fwd_Loop')[:2]),3))
for k,(t_,a_,b_) in dict(run=('16_46',33,114),trot=('16_36',56,150)).items():
    Q,P,dur=cycle(Run(t_,a_,b_),w_); clips[k]=dict(n=len(Q),q=add(np.round(Q*32767).astype('<i2')),p=add(P.astype('<f4'))); print('CLIP',k,t_,round(dur,2),'z',np.round([P[:,2].min(),P[:,2].max()],3),flush=True)
# ---------------------------------------------------------------- rib blade: a split of old bone, corded grip, ring at the end
import hand
def ribblade():
    hd=(W-El)/norm(W-El)*[-1,1,1]; O_,_,_,pn_=hand.frame('R'); hp=O_+hd*(hand.GRIP[0]-.012)+pn_*hand.GRIP[1]; fw=np.array([0,-1,0.])-hd*(np.array([0,-1,0.])@hd); fw/=norm(fw); sd=np.cross(hd,fw); V=[];Fq=[];col=[]; o=hp+hd*.012
    P=lambda s,u,t:o+fw*s+hd*u+sd*t
    # blade outline: s along, spine and edge offsets, half thickness. sickle swell, notch near the grip
    B=[(.055,-.013,.013,.0060),(.078,-.020,.016,.0065),(.092,-.012,.017,.0060),(.106,-.021,.018,.0060),(.150,-.018,.027,.0058),(.200,-.006,.040,.0052),(.245,.012,.052,.0045),(.285,.034,.058,.0036),(.318,.058,.066,.0022),(.338,.080,.082,.0006)]
    for i,(s,a,b,t) in enumerate(B):
        m=a+(b-a)*.38
        for u,tt in ((a,t*.45),(m,t),(b,.0004),(b,-.0004),(m,-t),(a,-t*.45)): V.append(P(s,u,tt)); k=1-.18*(i%2); col.append((.80*k,.72*k,.56*k) if u!=b else (.95,.91,.80))
    for i in range(len(B)-1):
        for j in range(6): Fq.append((i*6+j,i*6+(j+1)%6,(i+1)*6+(j+1)%6,(i+1)*6+j))
    Fq+=[tuple(range(6))[::-1],tuple((len(B)-1)*6+j for j in range(6))]; n0=len(V)
    for i in range(12):                                         # cord
        s=-.060+.118*i/11; r=.0125+.0016*(i%2)+.002*(i in(0,11))
        for j in range(6): a=2*math.pi*j/6; V.append(P(s,math.cos(a)*r*1.15,math.sin(a)*r*.85)); k=.75+.35*(i%2); col.append((.10*k,.30*k,.33*k) if i not in(0,11) else (.45,.22,.09))
    for i in range(11):
        for j in range(6): Fq.append((n0+i*6+j,n0+i*6+(j+1)%6,n0+(i+1)*6+(j+1)%6,n0+(i+1)*6+j))
    n1_=len(V)
    for i in range(9):                                          # bone ring
        a=2*math.pi*i/9
        for j in range(4): b=2*math.pi*j/4; r=.017+.0045*math.cos(b); V.append(P(-.076+math.cos(a)*r,math.sin(a)*r,.0045*math.sin(b))); col.append((.72,.64,.48))
    for i in range(9):
        for j in range(4): k=(i+1)%9; Fq.append((n1_+i*4+j,n1_+i*4+(j+1)%4,n1_+k*4+(j+1)%4,n1_+k*4+j))
    return V,Fq,col,[P(.10,0,0),P(.33,.075,0)]
def hard(V,Fq,col,W_,name):
    m=mesh('hd',V,Fq); B=__import__('bmesh'); bm=B.new(); bm.from_mesh(m.data); B.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(m.data); bm.free(); m.data.polygons.foreach_set('use_smooth',np.zeros(len(m.data.polygons),bool)); w=np.zeros((len(V),17))
    for k,v in W_.items(): w[:,BONES.index(k)]=v
    return dict(name=name,**pack(m.data,w,np.zeros(len(V)),col))
def pack(me,w,sway,col=None,flat=False):
    me.calc_loop_triangles(); nt=len(me.loop_triangles); li=np.empty(nt*3,np.int32); me.loop_triangles.foreach_get('loops',li); lv=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',lv); co=coords(me); nn=np.empty(len(me.loops)*3,np.float32); me.corner_normals.foreach_get('vector',nn); nn=nn.reshape(-1,3)
    uv=np.zeros((len(me.loops),2),np.float32)
    if me.uv_layers: a=np.empty(len(me.loops)*2,np.float32); me.uv_layers.active.data.foreach_get('uv',a); uv=a.reshape(-1,2)
    key=np.c_[lv,np.round(nn*200),np.round(uv*8192)]; _,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); v=lv[ix]; o4=np.argsort(-w[v],1)[:,:4]; w4=np.take_along_axis(w[v],o4,1); w4/=w4.sum(1,keepdims=True); wq=np.round(w4*255).astype(int); wq[:,0]+=255-wq.sum(1)
    cq=np.full((len(v),4),255); cq[:,:3]=255 if col is None else np.clip(np.round(to_srgb(np.array(col)[v])*255),0,255); cq[:,3]=np.round(np.clip(sway[v],0,1)*255)
    d=np.zeros(len(v),np.dtype([('p','<f4',3),('n','i1',4),('uv','<u2',2),('j','u1',4),('w','u1',4),('c','u1',4)])); d['p']=co[v]; d['n'][:,:3]=np.round(nn[ix]*127); u=uv[ix]; d['uv']=np.round(np.clip(np.c_[u[:,0],1-u[:,1]],0,1)*65535); d['j']=o4; d['w']=wq; d['c']=cq
    return dict(vb=add(d),ib=add(inv[li].astype('<u2')),n=len(li))
chars={}
for name,q in looks.CAST.items():
    parts=[]; obs=KIT.build(name,pose='tpose',raw=True); sc_=q.get('scale',1.); crowd=name.startswith('lid')
    for o,_,rest in obs:
        part=o.name[len(name)+1:]; w=KIT.paint.load(part)['w']; c=rest.copy()
        if part=='body':                                # hips next to the hanging hand must not follow the arm
            q_=np.abs(c[:,0]/q.get('slim',1.))[:,None]*[1,0,0]+c*[0,1,1]; d_=np.full(len(c),9.)
            for a_,b_ in((S,El),(El,W),(W,W+(W-El)*.9)):
                t_=np.clip(((q_-a_)@(b_-a_))/((b_-a_)@(b_-a_)),0,1); d_=np.minimum(d_,np.linalg.norm(q_-a_-t_[:,None]*(b_-a_),axis=1))
            I_=[BONES.index(b+s_) for b in('arm','fore','hand') for s_ in 'LR']; L_=[BONES.index(b+s_) for b in('leg','shin') for s_ in 'LR']; bad=(c[:,2]<1.06)&(q_[:,0]<.235)&(w[:,I_].sum(1)>.01)&((d_>.085)|(w[:,L_].sum(1)>.15)); w=w.copy(); print('HIP',name,int(bad.sum()),np.round(c[bad].min(0),2) if bad.any() else '',np.round(c[bad].max(0),2) if bad.any() else '')
            r_=w[bad]; r_[:,I_]=0; e_=r_.sum(1)<.05; r_[e_,0]=1; w[bad]=r_/r_.sum(1,keepdims=True)
        sl=q.get('slim',1.)
        if sl!=1 and part=='body':                      # arms go back onto their joints, only the trunk stays wider or slimmer
            x0=c[:,0]/sl; aw=sum(w[:,BONES.index(b+s_)] for b in('arm','fore','hand') for s_ in 'LR'); k=aw*ss(S[0]-.03,S[0]+.12,abs(x0)); c[:,0]=x0*(sl+(1-sl)*k)
        setco(o.data,c)
        if part=='body': tint=hand.tone(o,ROOT+f'/out/{name}/body.png'); w=hand.strip(o,w); c=coords(o.data).astype(float); print('TINT',name,np.round(tint,3))
        z=c[:,2]; sw=ss(1.25,.80,z)*(c[:,1]>0) if part.startswith('scarf_tail') else (ss(.95,.40,z)*.8 if part=='coat_skirt' else np.zeros(len(c)))
        res=(512 if part in('body','head') else 256) if crowd else (1024 if part in('body','head','coat_skirt') else 512); jp=OUT+f'{name}_{part}.jpg'; subprocess.run(['ffmpeg','-v','error','-y','-i',ROOT+f'/out/{name}/{part}.png','-vf',f'scale={res}:{res}:flags=area','-q:v','4',jp],check=True)
        parts.append(dict(name=part,tex=add(open(jp,'rb').read()),**pack(o.data,w,sw)))
    ex={}
    for s_ in 'LR':
        fm,fc=hand.fist_mesh(s_,tint,1. if s_=='R' and not crowd else .8); fw_=hand.fist_weights(s_); parts.append(dict(name='fist'+s_,**pack(fm.data,fw_,np.zeros(len(fc)),fc))); bpy.data.objects.remove(fm)
    if not crowd: V,Fq,col,tp=ribblade(); parts.append(hard(V,Fq,col,dict(handR=1),'knife')); ex=dict(blade=[list(map(float,t)) for t in tp])
    chars[name]=dict(scale=sc_,parts=parts,**ex); print('CHAR',name,sum(p['n']//3 for p in parts),'tris',flush=True); [bpy.data.objects.remove(o) for o,_,_ in obs]
tip=ribblade()[3]
json.dump(dict(bones=BONES,parent=[BONES.index(PARENT[b]) if PARENT[b] else -1 for b in BONES],J=[list(map(float,J[b])) for b in BONES],ground=float(ground),blade=[list(map(float,t)) for t in tip],clips=clips,chars=chars),open(OUT+'data.json','w')); open(OUT+'data.bin','wb').write(blob); print('DONE',len(blob)//1024,'kB')
