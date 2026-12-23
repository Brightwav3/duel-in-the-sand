"""blender -b -P lineup.py   Loads the exported GLB files and renders all of them side by side."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
import json
CH=json.load(open(ROOT+'/characters.json',encoding='utf8')); bpy.ops.wm.read_factory_settings(use_empty=True); gpu(); sun,cam=studio(); sc=bpy.context.scene
o=mesh('ground',[(-40,-40,0),(40,-40,0),(40,40,0),(-40,40,0)],[(0,1,2,3)]); m=bpy.data.materials.new('g'); m.use_nodes=True; p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); p.inputs['Base Color'].default_value=(*srgb('c58a66'),1); p.inputs['Roughness'].default_value=1; o.data.materials.append(m)
bg=next(n for n in sc.world.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(1,.80,.66,1); bg.inputs[1].default_value=.60; sun.data.energy=2.0; sun.data.color=(1,.90,.76); sun.data.angle=.02; N=len(CH); rigs=[]
for i,(n,q) in enumerate(CH.items()):
    before=set(bpy.data.objects); acts=set(bpy.data.actions); bpy.ops.import_scene.gltf(filepath=ROOT+'/glb/'+n+'.glb'); new=[k for k in bpy.data.objects if k not in before]; rig=next(k for k in new if k.type=='ARMATURE'); A_=[a for a in bpy.data.actions if a not in acts and a.name.startswith(q['pose'])]
    for t in rig.animation_data.nla_tracks: t.mute=True
    rig.animation_data.action=A_[0]; rig.animation_data.action_slot=A_[0].slots[0]; fist=json.load(open(ROOT+'/poses.json'))[q['pose']].get('fist','')
    for k in new:
        if k.type=='MESH' and k.data.shape_keys:
            for s in fist: k.data.shape_keys.key_blocks['fist_'+s].value=1
        if k.type=='MESH' and k.parent!=rig: k.hide_render=True
    sc.frame_set(0); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); b=next(k for k in new if k.name.endswith('_body')).evaluated_get(dg); M=np.array(b.matrix_world); z=(coords(b.data)@M[:3,:3].T+M[:3,3])[:,2].min()
    rigs.append((rig,(i-(N-1)/2)*1.15,z)); rig.rotation_mode='XYZ'
for rig,x0,z in rigs: rig.location=(x0,0,-z)
for az,nm in ((0,'front'),(180,'back')):
    for rig,_,_ in rigs: rig.rotation_euler=(0,0,math.radians(18))
    shot(sun,cam,ROOT+f'/out/lineup_{nm}.png',az,6,(0,0,.86),13.6,(2600,700),50,sunaz=az+20)
print('LOG rendered',N)
