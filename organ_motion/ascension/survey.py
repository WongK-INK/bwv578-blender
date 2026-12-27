import bpy,sys,os
from mathutils import Vector
from pathlib import Path
D=Path(__file__).resolve().parent
S=bpy.context.scene
B=bpy.data
for c in B.collections:
    print(c.name,len(c.objects),sum(len(o.data.polygons) for o in c.objects if o.type=='MESH'),c.hide_render)
for o in S.objects:
    if o.type=='LIGHT':
        if not o.name in B.collections['Cathedral'].objects:
            print(o.name,tuple(round(x,3) for x in o.location),round(o.data.energy,3),o.data.type,round(getattr(o.data,'size',0),2),o.data.use_shadow)
        continue
    if o.type not in ('MESH','FONT') or '_Stop_' in o.name or o.name.startswith('Finial') or ('midi_note' in o and 'Pedal' not in o.name and o['midi_note'] not in (48,60,62,72)):continue
    if 'Cathedral' in [c.name for c in o.users_collection]:continue
    pts=[o.matrix_world@Vector(q) for q in o.bound_box]
    print(o.name,o.hide_render, *(str(round(min(q),3))+'..'+str(round(max(q),3)) for q in zip(*pts)))
print('VIEW',S.view_settings.view_transform,S.view_settings.look,S.render.compositor_device,S.render.engine,S.render.fps)
print('COMPOSITOR',S.compositing_node_group.name)
print('MAPS',[(i.name,i.filepath,i.packed_file is not None) for i in B.images])
print('SETUP',S.world.name, len(S.objects),[c.name for c in S.collection.children])
print('SCENE',S.name)
for m in [m for m in B.materials if m.name.startswith('BGA')]:
    for l in m.node_tree.animation_data.action.layers:
        for strip in l.strips:
            for bag in strip.channelbags:
                for c in bag.fcurves:print(m.name,c.data_path,[p.co.x for p in c.keyframe_points])
