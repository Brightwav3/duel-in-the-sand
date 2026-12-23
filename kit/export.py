"""blender -b parts.blend -P export.py   Writes every character as a rigged GLB: 17 bones, one clip per pose, fist morphs."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import assemble as KIT
from lib import *
from mathutils import Matrix
OUT=ROOT+'/glb/'; os.makedirs(OUT,exist_ok=True); sc=bpy.context.scene; only=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def M4(R,t): m=np.eye(4); m[:3,:3]=R; m[:3,3]=t; return Matrix(m.tolist())
for name,q in KIT.CH.items():
    if only and name not in only: continue
    obs=KIT.build(name,pose='tpose',raw=True); ar=bpy.data.armatures.new(name); rig=bpy.data.objects.new(name,ar); sc.collection.objects.link(rig); active(rig); bpy.ops.object.mode_set(mode='EDIT')
    for b in BONES: e=ar.edit_bones.new(b); e.head=J[b]; e.tail=TIP[b]; e.parent=ar.edit_bones[PARENT[b]] if PARENT[b] else None
    bpy.ops.object.mode_set(mode='OBJECT'); rest={b:ar.bones[b].matrix_local.copy() for b in BONES}
    for o,_,co in obs:
        o.hide_set(False); o.parent=rig; o.modifiers.new('rig','ARMATURE').object=rig
        if o.name.endswith('_body'):
            w=KIT.paint.load('body')['w']; o.shape_key_add(name='Basis')
            for s in 'LR': k=o.shape_key_add(name='fist_'+s); k.value=0; k.data.foreach_set('co',KIT.fist(co.copy(),w,s).astype(np.float32).ravel())
    rig.animation_data_create()
    for pn,pz in KIT.PO.items():
        R,T=solve(pz); act=bpy.data.actions.new(pn); rig.animation_data.action=act
        for b in BONES:
            pb=rig.pose.bones[b]; pb.rotation_mode='QUATERNION'; par=PARENT[b]; me_=M4(R[b],T[b]-R[b]@J[b])@rest[b]
            if par: pm=M4(R[par],T[par]-R[par]@J[par])@rest[par]; pb.matrix_basis=(rest[par].inverted()@rest[b]).inverted()@pm.inverted()@me_
            else: pb.matrix_basis=rest[b].inverted()@me_
            pb.keyframe_insert('rotation_quaternion',frame=0); pb.keyframe_insert('location',frame=0)
        tr=rig.animation_data.nla_tracks.new(); tr.name=pn; tr.strips.new(pn,0,act); rig.animation_data.action=None
    for pb in rig.pose.bones: pb.matrix_basis=Matrix()
    rig.scale=[q.get('scale',1.)]*3; bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); [o.select_set(True) for o,_,_ in obs]
    bpy.ops.export_scene.gltf(filepath=OUT+name+'.glb',export_format='GLB',use_selection=True,export_image_format='JPEG',export_image_quality=90,export_animations=True,export_animation_mode='NLA_TRACKS',export_morph=True,export_yup=True)
    KIT.log(name,round(os.path.getsize(OUT+name+'.glb')/1e6,1),'MB'); [bpy.data.objects.remove(o) for o,_,_ in obs]; bpy.data.objects.remove(rig); [bpy.data.actions.remove(a) for a in list(bpy.data.actions)]
