"""Render the animated manual, including transition handles, at full resolution."""
import os,bpy,runpy,json,math
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
D=Path(__file__).resolve().parent
A=runpy.run_path(str(D/'set_stage.py'))
S=bpy.context.scene
if 'Maestoso' not in S.name:A['stage']()
A['keys_engine'](40)
f1=A['CUT1']
CH=bpy.data.collections['Cathedral']
for o in CH.objects:
    o.animation_data_clear();o.hide_render=True
cam=S.camera
for m in list(S.timeline_markers):
    if m.frame>1:S.timeline_markers.remove(m)
S.camera=cam
keys={ (g,k.get('midi_note')):k for g in ['Manual_I','Manual_II'] for k in bpy.data.collections[g].objects if k.get('midi_note')!=None }
data=json.loads((D/'registration.json').read_text())
bb=[]
for a,b,n,g in data:
    if a>5.16 or g=='Pedal':continue
    k=keys[g,n]
    S.frame_set(int(a*30+1+.5))
    loc=Vector((0,min(v.co.y for v in k.data.vertices)+.009,max(v.co.z for v in k.data.vertices)))
    p=world_to_camera_view(S,cam,k.matrix_world@loc)
    bb.append([float(p.x),float(p.y)])
    assert .04<p.x<.96 and .04<p.y<.96,(a,n,g,list(p))
print('ALL NOTED KEYS IN FRAME',len(bb),[(min(v[j] for v in bb),max(v[j] for v in bb)) for j in (0,1)],flush=True)
S.render.use_overwrite=False
S.render.filepath=str(D/'manuels'/'K_')
S.frame_start=int(os.getenv('FIRST','1'));S.frame_end=int(os.getenv('LAST','156'))
S.frame_set(S.frame_start)
S.render.resolution_percentage=100
bpy.ops.render.render(animation=True)
