import sys,bpy
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from cameras import *
print('ACTIVE',S.name,flush=True)
for sc in B.scenes:
    print('SC',sc.name,sc.camera.name if sc.camera else '',len(sc.objects), sc.frame_current,len(sc.timeline_markers),sc.render.use_sequencer,len(sc.sequence_editor.strips),sc.eevee.taa_render_samples,sc.view_settings.exposure,sc.render.motion_blur_shutter,sc.eevee.fast_gi_distance)
    if sc.name.startswith('02'):
        for st in list(sc.sequence_editor.strips)[2:4]:
            print(st.type,st.name,st.directory,len(st.elements),st.elements[0].filename,st.blend_alpha)
        continue
    for n in sc.compositing_node_group.nodes:
        if n.type=='R_LAYERS':print(n.type,n.scene.name if n.scene else 'None')
print([(t.name,t.filepath,t.packed_file is not None) for t in B.images])
print([(t.name,t.filepath,t.packed_file is not None) for t in B.sounds])
for f in [1,233,382,743,904,1540,1899,3343,3750,6945,7107]:
    S.frame_set(f)
    deps=bpy.context.evaluated_depsgraph_get()
    instances=[o.object for o in deps.object_instances if o.is_instance]
    print('TIMING',f,S.camera.name,S.view_settings.exposure,S.view_settings.gamma,[(o.name,o.hide_render,o.hide_viewport) for o in B.collections['取景切换 · 各场景实例'].objects],len(instances),instances[0].name if instances else None)
print('PAGE STATES')
for label in ['左页 116 / 118 / 119','右页 117 / 119 / 120']:
    for c in curves(B.materials['BGA 1891 | '+label].node_tree):print(c.data_path,[(round(p.co.x,1),p.co.y) for p in c.keyframe_points])
print('Collections',[(c.name,len(c.objects)) for c in S.collection.children])
print('chest',[(k,B.objects[k].location[:], B.objects[k].rotation_euler[:]) for k in ['Pallet · 077','Pull-down · 077','Return · 077']])
