import bpy
from mathutils import Vector
from collections import Counter
S=bpy.context.scene;B=bpy.data
for obj in list(B.collections['Cathedral'].objects):
    if obj.type=='LIGHT':
        if abs(obj.location.y+3.183)<.01:print('L',obj.name,tuple(obj.location),obj.data.energy)
        continue
    if obj.type!='MESH':continue
    if obj.name.startswith('Finial'):
        if abs(obj.location.y+3.29)<.02:print('C',obj.name,tuple(round(v,4) for v in obj.location),tuple(round(v,4) for v in obj.dimensions))
        continue
    q=[tuple(round(x,4) for x in (obj.matrix_world@v.co-Vector((50,0,0)))) for v in obj.data.vertices if -4.11<obj.location.y+v.co.y<-2.568]
    Z=[(u[1],u[2]) for u in q if 4.948<u[2]<6.622 and abs(u[0])<4.33]
    if Z:print(obj.name,Counter(Z).most_common(12),sorted(Z,key=lambda u:-u[1])[:5])
for group in S.collection.children:print(group.name,len(group.objects),group.hide_render,group.hide_viewport)
for x in [S.view_settings,S.render,S.eevee,S.eevee.ray_tracing_options]:
    for p in x.bl_rna.properties:
        if p.identifier in ('shadow_pool_size','exposure','gamma','motion_blur_shutter','taa_render_samples','fast_gi_distance','screen_trace_thickness','shadow_maximum_resolution'):print(p.identifier,p.is_animatable,getattr(x,p.identifier))
print('Collections render',B.collections['Cathedral'].bl_rna.properties['hide_render'].is_animatable,'visibility',S.objects[0].bl_rna.properties['hide_render'].is_animatable)
