from pathlib import Path
import bpy,os,json,math
from mathutils import Vector
S=bpy.context.scene
B=bpy.data
print('SCENE',S.name,list(S.items()),S.render.engine,S.world.name, S.render.filepath)
print('SCENES',[(s.name,len(s.objects)) for s in B.scenes])
print('AUDIO',[(a.filepath,a.name,a.users) for a in B.sounds])
print('PAGES',[(i.filepath,i.name,i.packed_file is not None,list(i.size)) for i in B.images])
for m in B.materials:
    if not m.name.startswith('BGA'):continue
    print('page',m.name,[(n.name,n.type) for n in m.node_tree.nodes])
print('COLL',[(i.name,len(i.objects)) for i in B.collections])
print('CAM', [(i.name,list(i.location), i.data.lens) for i in B.collections['Cameras'].objects])
print('EDIT',[(s.name,s.sequence_editor is not None,s.render.use_sequencer) for s in B.scenes])
print('SCREEN',bpy.context.screen.name)
for grp in ('Pedal','Manual_I','Manual_II'):
    for n in [36,38,48,50,55,60,62,65,67,72,76,82,84,96]:
        k=next((o for o in B.collections[grp].objects if o.get('midi_note')==n),None)
        if not k:continue
        p=k.matrix_world@Vector((0,min(v.co.y for v in k.data.vertices)+.009,max(v.co.z for v in k.data.vertices)))
        print(grp,n,k.name,tuple(round(a,5) for a in p),k.get('event_count',0),k.get('press'),len(k.animation_data.drivers))
print('LIGHT',[(l.name,tuple(round(x,2) for x in l.location)) for l in S.objects if l.type=='LIGHT' and l.location.x<12])
print('KEY MESH',[(o.name,list(o.location),list(o.dimensions)) for o in S.objects if o.name.startswith('BGA')])
print('RES',S.render.resolution_x,S.render.resolution_y,S.eevee.taa_render_samples,S.render.image_settings.color_depth,S.render.dither_intensity,S.view_settings.exposure,S.view_settings.gamma,S.view_settings.look)
for key in ('space','camera','video','desk','music','lead','piece'):
    print(key,S.get(key))
print('TAGS',[(t.name,t.users) for t in B.texts])
print('World', S.world.node_tree.nodes['Background'].inputs[1].default_value)
print('Used engines',S.view_settings.view_transform, S.render.use_compositing)
print('CH',[(o.name,o.type,list(o.location)) for o in list(B.collections['Cathedral'].objects)[:15]])
