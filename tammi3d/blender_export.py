"""Blender process. Preserve the exact GLB action slots, armature and morph targets."""
from pathlib import Path
from math import pi
from mathutils import Vector, Quaternion
import sys,bpy as bpy
src,dst=[Path(v) for v in sys.argv[sys.argv.index('--')+1:]]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=30; scene.render.fps_base=1
scene.frame_set(0)
result=bpy.ops.import_scene.gltf(filepath=str(src),import_pack_images=True,
    bone_heuristic='TEMPERANCE',disable_bone_shape=True,merge_vertices=False,import_select_created_objects=False)
assert 'FINISHED' in result
objects=[obj for obj in scene.objects if obj.type=='MESH']
rig=next(obj for obj in scene.objects if obj.type=='ARMATURE')
rig.name=src.stem;rig.data.name=src.stem+' · Rig'
rig.data.display_type='OCTAHEDRAL'
rig.show_in_front=False
rig.data.show_names=False
if 'root' in rig.data.bones:rig.data.bones['root'].use_deform=False
assert all(any(m.type=='ARMATURE' and m.object==rig for m in obj.modifiers) for obj in objects)
sets={key:rig.data.collections.new(key) for key in ('Central','Left','Right')}
for bone in rig.data.bones:
    side='Left' if bone.name.startswith('left') else 'Right' if bone.name.startswith('right') else 'Central'
    sets[side].assign(bone)
# Group skin pieces by role while keeping each object editable.
parent=rig.users_collection[0]
parts={}
for obj in objects:
    keys={g.name for g in obj.vertex_groups if g.index in {i.group for v in obj.data.vertices[:24] for i in v.groups if i.weight>.001}}
    if 'head' in keys:category='01  Head'
    elif any(k.endswith(('UpperArm','LowerArm','Hand','Shoulder')) for k in keys):category='03  Arms'
    elif any(k.endswith(('UpperLeg','LowerLeg','Foot','Toes')) for k in keys):category='04  Legs'
    else:category='02  Torso'
    if obj.data.shape_keys:category='00  Expressions'
    if category not in parts:
        collection=bpy.data.collections.new(category)
        parent.children.link(collection);parts[category]=collection
    parts[category].objects.link(obj)
    for coll in list(obj.users_collection):
        if coll!=parts[category]:coll.objects.unlink(obj)
# Imported KHR_materials_unlit nodes retain projected textures and linear tints.
# Cycles ignores raster back-face culling, so connect a real transparency branch.
for mat in bpy.data.materials:
    if not mat.node_tree:continue
    nodes=mat.node_tree.nodes;links=mat.node_tree.links
    output=next((n for n in nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output),None)
    if not output or not output.inputs[0].links:continue
    if not (mat.use_backface_culling or mat.name.endswith(' contours')):continue
    mat.use_backface_culling=True
    color=output.inputs[0].links[0].from_socket
    mask=nodes.new('ShaderNodeNewGeometry');mask.location=(270,-90)
    invisible=nodes.new('ShaderNodeBsdfTransparent');invisible.location=(495,54)
    sides=nodes.new('ShaderNodeMixShader');sides.location=(724,280)
    output.location=(940,275)
    links.new(mask.outputs['Backfacing'],sides.inputs[0])
    links.new(color,sides.inputs[1]);links.new(invisible.outputs[0],sides.inputs[2])
    links.new(sides.outputs[0],output.inputs[0])
for im in bpy.data.images:
    if im.source=='FILE' and not im.packed_file:im.pack()
scene.render.engine='CYCLES'
scene.cycles.samples=8;scene.cycles.use_denoising=False;scene.cycles.transparent_max_bounces=28
scene.view_settings.view_transform='Standard'
scene.world=bpy.data.worlds.new('Studio')
scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.85,.909,.936,1)
scene.render.resolution_x=scene.render.resolution_y=1280;scene.render.resolution_percentage=100
actions=[a for a in bpy.data.actions if a.users>0]
last=max((round(a.frame_range[1]) for a in actions),default=0)
scene.frame_start=0;scene.frame_end=max(1,last)
if actions:
    scene.timeline_markers.new('Start',frame=0);scene.timeline_markers.new('Return',frame=last)
    rig['Motion']=f'0–{last} · 30 fps'
# Fit the camera to the actual animation rather than just the bind pose.
lo=Vector((1e8,)*3);hi=-lo
for f in sorted(set(round(last*t/10) for t in range(11))):
    scene.frame_set(f);bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    for obj in objects:
        evaluated=obj.evaluated_get(graph)
        for corner in evaluated.bound_box:
            p=evaluated.matrix_world @ Vector(corner)
            lo.x=min(lo.x,p.x);lo.z=min(lo.z,p.z);hi.x=max(hi.x,p.x);hi.z=max(hi.z,p.z)
center=(hi+lo)/2
span=max(hi.x-lo.x,hi.z-lo.z)
cam=bpy.data.objects.new('Full view',bpy.data.cameras.new('Turntable'))
scene.collection.objects.link(cam)
cam.location=(center.x,-5.,center.z);cam.rotation_euler=(pi/2,0,0)
cam.data.type='ORTHO';cam.data.ortho_scale=span*1.1
cam.hide_set(True);scene.camera=cam
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type!='VIEW_3D':continue
        space=area.spaces.active
        r=space.region_3d
        r.view_distance=span*.99;r.view_location=center
        r.view_rotation=Quaternion((.70710678,.70710678,0,0));r.view_perspective='ORTHO'
        space.overlay.show_overlays=False
        space.shading.type='MATERIAL';space.shading.studiolight_background_alpha=0.
        space.clip_start=.005;space.clip_end=100.
bpy.context.view_layer.objects.active=rig
scene.frame_set(0);bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
print('Tammi 3D Blender',bpy.app.version_string,len(rig.data.bones),'bones,',len(objects),'mesh objects,',len(actions),'actions,',last+1,'frames')
