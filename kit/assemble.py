"""blender -b parts.blend -P assemble.py -- [name ...]   Builds characters from characters.json, renders them, exports GLB."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
import paint,json,time
T0=time.time()
def log(*a): print("LOG",round(time.time()-T0,1),*a,flush=True)
CH=json.load(open(ROOT+'/characters.json',encoding='utf8')); PO=json.load(open(ROOT+'/poses.json')); sc=bpy.context.scene; LIB={o.name:o for o in bpy.data.objects if o.type=='MESH'}
for o in LIB.values(): o.hide_render=True; o.hide_set(True)
def material(name,img):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); t=nt.nodes.new('ShaderNodeTexImage'); t.image=img; nt.links.new(t.outputs['Color'],p.inputs['Base Color']); p.inputs['Roughness'].default_value=.95; p.inputs['Specular IOR Level'].default_value=.12; return m
def fist(co,w,side):
    """curl everything past the knuckles into the palm"""
    s=1 if side=='L' else -1; c=co*[s,1,1]; h=(W-El)/norm(W-El); fw=np.array([0,-1,0.])-h*(np.array([0,-1,0.])@h); fw/=norm(fw); pn=np.cross(fw,h); pn*=np.sign(pn@np.array([-1,0,0])); o=W+h*.082; hand=(co[:,0]*s>0)&(((c-W)@h)>.03)&(c[:,2]>.6)&(c[:,2]<1.0)&(c[:,0]>.25)
    q=c-o; u=q@h; v=q@fw; n=q@pn; k=hand&(u>0); r=.021; a=np.clip(u/r,0,4.2); uu=np.sin(a)*(r-n); nn=r-np.cos(a)*(r-n); c2=c.copy(); c2[k]=(o+uu[:,None]*h+v[:,None]*fw+nn[:,None]*pn)[k]; return c2*[s,1,1]
def build(name,x0=0.,yaw=0.,pose=None,raw=False):
    q=CH[name]; pal=paint.PALETTES[q['palette']]; want=['body','head']; tex={}
    if 'hair' in q: want.append(q['hair'])
    if 'turban' in q: want.append('turban')
    want+=q.get('scarf',{}).get('parts',[])+q.get('gear',[]); pz=PO[pose or q['pose']]; R,T=solve(pz); obs=[]; sl=q.get('slim',1.); sk=q.get('scale',1.)
    for part in want:
        if part=='body': M,c=paint.paint_body(q['outfit'],q['palette'],q['skin'])
        elif part=='head': M,c=paint.paint_head(q['skin'],beard=q.get('beard'),brow=q.get('brow',1.),slope=q.get('slope',.35),collar=pal.get('dark',pal['black']),scalp=q.get('hair') or ('hair_short' if 'turban' in q else None))
        elif part.startswith('hair'): M,c=paint.paint_hair(part)
        elif part=='turban': M,c=paint.paint_turban(q['turban'])
        elif part.startswith('scarf'): M,c=paint.paint_cloth(part,q['scarf']['color'])
        elif part=='hooks': M,c=paint.paint_hooks()
        elif part=='belt_pouches': M,c=paint.paint_belt(pal)
        elif part=='coat_skirt': M,c=paint.paint_coat(pal)
        elif part=='sheath': M,c=paint.paint_sheath(pal)
        elif part=='knife': M,c=paint.paint_knife()
        os.makedirs(ROOT+'/out/'+name,exist_ok=True); im=save_png(ROOT+'/out/'+name+'/'+part+'.png',c,M['m'],M['res']); o=LIB[part].copy(); o.data=LIB[part].data.copy(); o.name=name+'_'+part; sc.collection.objects.link(o); o.hide_render=False; o.hide_set(False); o.data.materials.clear(); o.data.materials.append(material(o.name,im))
        co=coords(o.data).astype(float)
        if part=='head' or part.startswith('hair') or part=='turban': co=face_shape(co,q.get('face',{}))
        if sl!=1:
            ax=np.zeros_like(co); ax[:,0]=co[:,0]; b=(co[:,2]<1.42); co[:,0]=np.where(b,co[:,0]*sl,co[:,0])
        rest=co.copy(); f=pz.get('fist',''); 
        if part=='body':
            for s in f: co=fist(co,M['w'],s)
        p=skin(co,M['w'],R,T)*sk; obs.append([o,p,rest])
    if raw:
        for o,_,rest in obs: setco(o.data,rest)
        return obs
    zmin=min(p[:,2].min() for _,p,_ in obs[:1]); a=math.radians(yaw); Rz=rot((0,0,1),a)
    for o,p,_ in obs: p[:,2]-=zmin; setco(o.data,p@Rz.T+[x0,0,0])
    log(name,sum(tris(o) for o,_,_ in obs),'tris'); return obs
def ground(col='c58a66'):
    o=mesh('ground',[(-40,-40,0),(40,-40,0),(40,40,0),(-40,40,0)],[(0,1,2,3)]); m=bpy.data.materials.new('g'); m.use_nodes=True; p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); p.inputs['Base Color'].default_value=(*srgb(col),1); p.inputs['Roughness'].default_value=1; o.data.materials.append(m); return o
if __name__=='__main__':
    gpu(); sun,cam=studio(); ground(); w=sc.world; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(1,.80,.66,1); bg.inputs[1].default_value=.60; sun.data.energy=2.0; sun.data.color=(1,.90,.76); sun.data.angle=.02
    O=ROOT+'/out/'; av=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    def clear(obs): [bpy.data.objects.remove(o) for o,_,_ in obs]
    a=build('hrdina',yaw=-30); shot(sun,cam,O+'cmp_duel.png',180,17,(0,0,.76),2.55,(740,1400),48,sunaz=75); clear(a)
    a=build('pruzkumnik',yaw=-6); shot(sun,cam,O+'cmp_city.png',180,9,(0,0,.84),3.2,(848,1400),62,sunaz=250); clear(a)
    a=build('jezdec'); shot(sun,cam,O+'cmp_rider.png',180,24,(0,0,.62),3.0,(952,900),50,sunaz=200); clear(a)
    a=build('arena'); shot(sun,cam,O+'cmp_arena.png',180,14,(0,0,.86),3.3,(800,1400),58,sunaz=200); clear(a)
    for i,(n,az) in enumerate((('muz_jeskyne',55),('copanky',-40),('hrdina',20),('souper',-15))):
        a=build(n,pose='stoj'); h=coords([o for o,_,_ in a if o.name.endswith('_head')][0].data); q=(h.max(0)+h.min(0))/2; shot(sun,cam,O+f'face{i}.png',az,6,(0,float(q[1]),float(h[:,2].max()-.17)),1.05,(700,700),75,sunaz=az+40); clear(a)
    if 'fast' not in av:
        obs=[]; names=list(CH)
        for i,n in enumerate(names): obs+=build(n,x0=(i-(len(names)-1)/2)*1.12,yaw=18)
        shot(sun,cam,O+'lineup_front.png',0,6,(0,0,.86),12.2,(2400,700),50,sunaz=20); shot(sun,cam,O+'lineup_back.png',180,6,(0,0,.86),12.2,(2400,700),50,sunaz=200)
    log('rendered')
