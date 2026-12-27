import bpy,json
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
D=Path(__file__).resolve().parent
S=bpy.context.scene
events=json.loads((D/'registration.json').read_text())
for f0,f1 in [(1,39),(40,111),(166,237)]:
    projected=[]
    for a,b,n,g in events:
        f=round(30*a)+1
        if f<f0 or f>f1 or (f0>1 and g=='Pedal'): continue
        S.frame_set(f)
        o=next(k for k in bpy.data.collections[g].objects if k.get('midi_note')==n)
        v=[p.co.copy() for p in o.data.vertices]
        at=Vector((0,min(q.y for q in v)+(.033 if g=='Pedal' else .012),max(q.z for q in v)))
        p=world_to_camera_view(S,S.camera,o.matrix_world @ at)
        projected.append((f,g,n,round(p.x,3),round(p.y,3)))
    print(f0,f1,'Range X,Y',[(min(x[i] for x in projected),max(x[i] for x in projected)) for i in (3,4)])
    print([x for x in projected if not (.033<x[3]<.967 and .033<x[4]<.967)][:12])

