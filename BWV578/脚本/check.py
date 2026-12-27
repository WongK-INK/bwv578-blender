"""Check all key controls in memory, then render a low-cost camera test. Never save over the project."""
from pathlib import Path
import bpy
from mathutils import Vector
root=Path(bpy.data.filepath).resolve().parents[1]
scene=bpy.context.scene
assert Path(bpy.path.abspath(scene.render.filepath)).resolve().parent==root/'渲染'
assert Path(bpy.app.tempdir).resolve().is_relative_to(root/'临时文件')
assert Path(bpy.utils.user_resource('CONFIG')).resolve().is_relative_to(root/'缓存')
keys=[]
for group,count in [('Manual_I',61),('Manual_II',61),('Pedal',30)]:
    obs=list(bpy.data.collections[group].objects)
    assert sorted(o['midi_note'] for o in obs)==list(range(36,36+count))
    keys+=obs
assert len(bpy.data.collections['Cameras'].objects)==3
for k in keys:
    k['press']=1.
    k.update_tag()
bpy.context.view_layer.update()
for k in keys:
    tip=min(v.co.y for v in k.data.vertices)
    travel=k.location.z-(k.matrix_world @ Vector((0,tip,0))).z
    assert abs(travel-k['travel_mm']/1000)<1e-6,(k.name,travel)
    k['press']=0.
    k.update_tag()
bpy.context.view_layer.update()
assert all(abs(k.rotation_euler.x)<1e-6 for k in keys)
print('PASS',len(keys),'notes: ID, press, travel, return. Paths:',bpy.app.tempdir,bpy.utils.user_resource('CONFIG'),flush=True)
scene.cycles.samples=6
scene.cycles.max_bounces=3
scene.render.resolution_percentage=100
scene.render.resolution_x=1280
scene.render.resolution_y=960
scene.camera.data.lens=64
scene.render.filepath=str(root/'渲染'/'琴台_全景.png')
bpy.ops.render.render(write_still=True)
for name in ('02_Manuals','03_Pedals'):
    scene.camera=bpy.data.objects[name]
    scene.render.resolution_x=800
    scene.render.resolution_y=450
    scene.render.filepath=str(root/'渲染'/(name+'.png'))
    bpy.ops.render.render(write_still=True)
