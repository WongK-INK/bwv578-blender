"""Run in Blender background mode on a factory-startup scene, with this file in 脚本/."""
from pathlib import Path
from math import asin
import runpy
import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
target=ROOT/'工程'/'BWV578.blend'
if not bpy.app.background or bpy.data.filepath or target.exists():
    raise RuntimeError('Use a new background session and an unused project filename')
source=runpy.run_path(str(HERE/'console.py'))
scene=bpy.context.scene
scene.name='BWV 578  |  Organ'
scene.unit_settings.system='METRIC'
scene.render.engine='CYCLES'
scene.cycles.samples=48
scene.cycles.use_denoising=True
scene.cycles.max_bounces=5
scene.render.fps=60
scene.render.fps_base=1.0
scene.frame_start=1
scene.frame_end=720
scene.render.resolution_x=3840
scene.render.resolution_y=2160
scene.render.resolution_percentage=50
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.render.filepath='//../渲染/BWV578_'
scene.render.use_overwrite=False
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=-.35
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for c in list(bpy.data.collections):
    bpy.data.collections.remove(c)

groups={}
for label in ['Manual_I','Manual_II','Pedal','Stops','Cabinet','Hand_Targets',
              'Foot_Targets','Cameras','Studio']:
    groups[label]=bpy.data.collections.new(label)
    scene.collection.children.link(groups[label])

def obj(group,name,data,pos):
    o=bpy.data.objects.new(name,data)
    groups[group].objects.link(o)
    o.location=pos
    return o

def material(name,c,rough,metal,wood=False):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    col=tuple(((v+.055)/1.055)**2.4 if v>.04045 else v/12.92 for v in c)
    m.diffuse_color=(*col,1)
    nodes=m.node_tree.nodes
    link=m.node_tree.links.new
    bs=nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*col,1)
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    if wood:
        coords=nodes.new('ShaderNodeTexCoord')
        scale=nodes.new('ShaderNodeVectorMath')
        scale.operation='MULTIPLY'
        scale.inputs[1].default_value=(95,4,52) if name in ('Oak','PedalDark') else (3,32,95)
        tex=nodes.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value=1.4
        tex.inputs['Detail'].default_value=3.5
        tex.inputs['Distortion'].default_value=.18
        ramp=nodes.new('ShaderNodeValToRGB')
        for e,p,k in zip(ramp.color_ramp.elements,(.22,.78),(.58,1.46)):
            e.position=p
            e.color=(*(x*k for x in col),1)
        link(coords.outputs['Object'],scale.inputs[0])
        link(scale.outputs[0],tex.inputs['Vector'])
        link(tex.outputs['Fac'],ramp.inputs['Fac'])
        link(ramp.outputs[0],bs.inputs['Base Color'])
        for node,x in [(coords,-1060),(scale,-830),(tex,-620),(ramp,-360)]:
            node.location=(x,290)
    return m

mats={k:material(k,source['color'](k),rough,metal,k in ('Walnut','Panel','Edge','Oak','PedalDark'))
      for k,(_,rough,metal) in source['PALETTE'].items()}

for group,name,mat,vs,fs,r,pivot,note in source['model']():
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(a-b for a,b in zip(v,pivot)) for v in vs],[],fs)
    mesh.update()
    assert not mesh.validate(),name
    mesh.materials.append(mats[mat])
    o=obj(group,name,mesh,pivot)
    b=o.modifiers.new('Rounded edges','BEVEL')
    b.width=r
    b.segments=3
    b.harden_normals=True
    if note is None:
        continue
    pedal=group=='Pedal'
    sharp=mat in ('Ebony','PedalDark')
    travel=(.013 if pedal else .008)
    length=pivot[1]-min(v[1] for v in vs)
    ztop=max(v[2] for v in vs)-pivot[2]
    offset=(.065 if pedal else .020)
    o['midi_note']=note
    o['contact_local_m']=[0.,-length+offset,ztop]
    o['travel_mm']=1000*travel
    o['press']=0.0
    o.id_properties_ui('press').update(min=0.0,max=1.0,default=0.0,
                                     description='0 = released, 1 = fully depressed')
    o['accidental']=sharp
    d=o.driver_add('rotation_euler',0).driver
    d.type='SCRIPTED'
    var=d.variables.new()
    var.name='press'
    var.type='SINGLE_PROP'
    var.targets[0].id=o
    var.targets[0].data_path='["press"]'
    d.expression=f'min(1,max(0,press))*{asin(travel/length):.10f}'

for side,sgn in (('L',-1),('R',1)):
    for group,label,where in [('Hand_Targets','Wrist',(sgn*.115,-.171,.875)),
                              ('Foot_Targets','Ankle',(sgn*.115,-.390,.178))]:
        point=obj(group,label+'_'+side,None,where)
        point.empty_display_type='PLAIN_AXES'
        point.empty_display_size=.04
        point.hide_render=True

floor_mesh=bpy.data.meshes.new('Floor')
floor_mesh.from_pydata([(-24,-24,0),(24,-24,0),(24,24,0),(-24,24,0)],[],[(0,1,2,3)])
floor_mesh.materials.append(material('Floor',(.27,.254,.247),.77,0))
obj('Studio','Floor',floor_mesh,(0,0,-.001))

def aim(o,p):
    o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
    return o
def camera(label,xyz,focus,lens):
    c=bpy.data.cameras.new(label)
    c.lens=lens
    c.clip_start=.01
    c.clip_end=60
    c.passepartout_alpha=.92
    return aim(obj('Cameras',label,c,xyz),focus)
scene.camera=camera('01_Console',(1.48,-3.44,2.47),(0,-.078,.536),49)
camera('02_Manuals',(0,-.535,1.875),(0,-.012,.818),37)
camera('03_Pedals',(0,-1.035,.653),(0,-.198,.067),24)
def light(label,xyz,focus,power,rgb,size):
    data=bpy.data.lights.new(label,'AREA')
    data.energy=power
    data.color=rgb
    data.shape='DISK'
    data.size=size
    aim(obj('Studio',label,data,xyz),focus)
light('Window',(-1.38,-1.14,2.42),(0,0,.74),115,(1,.81,.61),1.4)
light('Fill',(1.47,-1.0,1.40),(0,0,.49),53,(.70,.82,1),1.32)
light('Rim',(.42,.93,2.0),(0,0,.8),92,(1,.76,.54),1.16)
light('Pedal_fill',(-.12,-.64,.57),(0,-.038,.04),8,(1,.82,.65),.63)
world=bpy.data.worlds.new('Soft ambient')
world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.28,.31,.37,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.42
scene.world=world
for sc in bpy.data.screens:
    for area in sc.areas:
        if area.type!='VIEW_3D':
            continue
        sp=area.spaces.active
        sp.clip_start=.005
        sp.overlay.show_overlays=False
        sp.shading.color_type='MATERIAL'
        sp.shading.light='STUDIO'
        sp.shading.show_cavity=True
        sp.region_3d.view_perspective='CAMERA'
        sp.region_3d.view_camera_zoom=8
        sp.region_3d.view_distance=2.15
        sp.region_3d.view_location=(0,0,.55)
scene.frame_set(1)
bpy.context.view_layer.update()
assert not target.exists()
result=bpy.ops.wm.save_as_mainfile(filepath=str(target),relative_remap=False,compress=True)
assert 'FINISHED' in result
print('Saved',target)
