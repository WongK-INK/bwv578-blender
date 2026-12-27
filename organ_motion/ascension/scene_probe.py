import bpy,sys,os
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from cameras import *
clear()
groups=list(S.collection.children)
print('INITIAL',S.name,S.frame_start,S.frame_end,S.render.filepath)
print('SCENES',list(B.scenes),list(B.sounds),S.animation_data)
for k in ('Studio','Loft'):
    print(k,[(o.name,o.data.shadow_maximum_resolution) for o in B.collections[k].objects if o.type=='LIGHT' and o.data.use_shadow])
c=col('new');o=link(c,None,'SAMPLE')
s=S.copy()
print('SAME',s.collection==S.collection,s.collection.children[0]==S.collection.children[0],s.objects[0]==S.objects[0],s.compositing_node_group==S.compositing_node_group)
print('LAYER',[(o.name,o.hide_render,o.hide_viewport) for o in s.collection.children])
print('ANIMATE',o.bl_rna.properties['hide_viewport'].is_animatable, S.render.bl_rna.properties['motion_blur_shutter'].is_animatable)
print('LIGHTS',B.lights[0].bl_rna.properties['shadow_maximum_resolution'].is_animatable)
print('SOUND',len(B.sounds),[i.packed_file is not None for i in B.sounds])
print('texts',list(B.texts))
print('OBJECTS',len(B.objects),len(B.collections))
print('RENDER',S.render.threads,S.view_settings.exposure,S.view_settings.gamma,S.eevee.shadow_pool_size,S.eevee.taa_render_samples)
