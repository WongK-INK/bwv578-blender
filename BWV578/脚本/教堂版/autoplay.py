"""BWV 578  |  Organ with no performer. 30 fps.
Run: blender -b BWV578.blend --python-exit-code 1 -P autoplay.py
"""
import os,runpy,bpy,json,math
from mathutils import Vector
from pathlib import Path
D=Path(__file__).resolve().parent
S=bpy.context.scene
def module(name):return runpy.run_path(str(D/(name+'.py')))
for grp in ['Hand_Targets','Foot_Targets','Cameras']:
    c=bpy.data.collections.get(grp)
    if c:
        for ob in list(c.objects):bpy.data.objects.remove(ob,do_unlink=True)
        if grp!='Cameras':bpy.data.collections.remove(c)
for flag in list(S.timeline_markers):S.timeline_markers.remove(flag)
S.name='BWV 578 • Pipe organ'
S.render.engine='BLENDER_EEVEE'
S.render.fps=30;S.render.fps_base=1
S.render.resolution_percentage=100
S.render.resolution_x=1920;S.render.resolution_y=1080
S.render.image_settings.file_format='PNG';S.render.image_settings.compression=15
S.render.filepath='//../渲染/教堂版帧/B_'
S.render.use_overwrite=False
S.frame_start=1;S.frame_end=300
S.sync_mode='FRAME_DROP'
S.eevee.taa_render_samples=16;S.eevee.shadow_ray_count=3;S.eevee.shadow_step_count=8
module('fine_console')['build']()
module('interior')['build']()
module('cinema')['illuminate']()
def pages():
    for n,page in enumerate((174,175)):
        mat=bpy.data.materials.new('BGA 1891 · page %s'%(page-58));mat.use_nodes=True
        nt=mat.node_tree;diff=nt.nodes.get('Principled BSDF')
        pic=nt.nodes.new('ShaderNodeTexImage')
        pic.image=bpy.data.images.load(str(D/'score'/('BGA-%d.png'%page)))
        pic.image.pack()
        mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
        mix.inputs[2].default_value=(.88,.757,.54,1);nt.links.new(pic.outputs['Color'],mix.inputs[1])
        nt.links.new(mix.outputs[0],diff.inputs['Base Color']);diff.inputs['Roughness'].default_value=.83
        v=[];fs=[];uv=[]
        for row in range(5):
            y=row/4
            for k in range(21):
                u=k/20
                s=u if n else 1-u
                rip=.019*math.sin(s*2.61)+.009*math.sin(s*6)
                v.append(((u+n-1)*.197,.132+y*.023-rip,.927+y*.267+.002*math.sin(u*3.142)))
                uv.append((u,y))
                a=row*21+k
                if row*k!=0:fs.append((a-22,a-21,a,a-1))
        mesh=bpy.data.meshes.new(mat.name);mesh.from_pydata(v,[],fs);mesh.update()
        tex=mesh.uv_layers.new()
        for loop in mesh.loops:tex.data[loop.index].uv=uv[loop.vertex_index]
        for f in mesh.polygons:f.use_smooth=True
        o=bpy.data.objects.new(mat.name,mesh)
        bpy.data.collections['Cabinet'].objects.link(o)
        mesh.materials.append(mat)
        so=o.modifiers.new('Folio','SOLIDIFY');so.thickness=.00163
pages()
# Curves are written using fractional frames at 3 positions before and after attack.
events=json.loads((D/'registration.json').read_text())
for collection in ['Manual_I','Manual_II','Pedal']:
    for key in bpy.data.collections[collection].objects:
        if 'midi_note' not in key:continue
        n=key['midi_note']
        pairs=sorted((a*30+1,b*30+1) for a,b,m,g in events if m==n and g==collection)
        if not pairs:continue
        points={1:0.,300:0.}
        for j,(a,b) in enumerate(pairs):
            before=1.06 if collection=='Pedal' else .87
            if j:before=min(before,(a-pairs[j-1][1])*.51)
            after=.78 if collection=='Pedal' else .62
            if j+1<len(pairs):after=min(after,(pairs[j+1][0]-b)*.46)
            points[a-before]=0.;points[a]=1.
            points[b-.18]=1.;points[b+after]=0.
        for t,p in sorted(points.items()):
            key['press']=p;key.keyframe_insert(data_path='["press"]',frame=t)
        for l in key.animation_data.action.layers:
            for st in l.strips:
                for bag in st.channelbags:
                    for fc in bag.fcurves:
                        for p in fc.keyframe_points:p.interpolation='LINEAR'
        key['press']=0.
        key['event_count']=len(pairs)
S['score']='Bach-Gesellschaft Ausgabe, Band 38, 1891, p.117 • BWV 578 mm.17 (beat 3) – 21 (beat 2)'
S['stops']='GrandOrgue Demo V1 • Montre, Bourdon, Octavin, FlHarm'
S['timing']='30fps • 100 BPM • 0.1s preroll • 159 attacks'
church=bpy.data.collections.new('Cathedral')
S.collection.children.link(church)
for k in ('gallery','facade','nave'):module(k)['build']()
for l in bpy.data.lights:
    if l.name.startswith('Basilica'):
        l.energy*=.68 if 'Aisle' in l.name else (.29 if 'Pier' in l.name else .43)
bpy.data.materials['Orgue | Hammered tin'].node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=.357
S.world.node_tree.nodes.get('Background').inputs[1].default_value=.13
S.view_settings.exposure=-.64
module('lighting')['build']()
for obj in church.objects:
    for f,hidden in [(1,True),(112,False),(166,True),(238,False)]:
        obj.hide_render=hidden;obj.keyframe_insert(data_path='hide_render',frame=f)
def shot(name,fr,until,lens,pose0,look0,pose1,look1,focus=0,fstop=9.0):
    d=bpy.data.cameras.new(name);d.lens=lens;d.clip_start=.016;d.clip_end=39
    d.passepartout_alpha=1
    o=bpy.data.objects.new(name,d);bpy.data.collections['Cameras'].objects.link(o)
    for idx,(t,a,b) in enumerate([(fr,pose0,look0),(until,pose1,look1)]):
        o.location=a
        o.rotation_euler=(Vector(b)-Vector(a)).to_track_quat('-Z','Y').to_euler()
        for k in ('location','rotation_euler'):o.keyframe_insert(data_path=k,frame=t)
        if focus:
            d.dof.use_dof=True;d.dof.aperture_fstop=fstop
            d.dof.focus_distance=(Vector(b)-Vector(a)).length+focus
            d.dof.keyframe_insert(data_path='focus_distance',frame=t)
    S.timeline_markers.new(name,frame=fr).camera=o
    return o
primary=shot('I   |   Registration',1,39,33.5,(-.776,-2.394,1.386),(-.015,-.067,.566),(-.593,-2.259,1.319),(.00,-.062,.578),.022,8.0)
shot('II  |   Fugue',40,111,50,(-.135,-.521,1.448),(.056,-.028,.841),(.020,-.493,1.399),(.078,-.022,.841),.007,8.5)
shot('III |   Tin and oak',112,165,34,(45.88,-10.25,5.66),(49.98,-1.72,10.19),(46.59,-9.98,5.86),(50.34,-1.67,10.96))
shot('IV  |   Counterpoint',166,237,49,(.336,-.521,1.198),(.079,.004,.846),(.229,-.544,1.24),(.081,.012,.845),.009,10)
shot('V   |   Nave',238,300,24.5,(49.905,-18.22,1.71),(50,-.96,8.68),(50,-16.68,1.91),(50,-1.13,8.84))
S.camera=primary
S.frame_set(1)
editor=S.sequence_editor_create()
strip=editor.strips.new_sound('BWV 578 | GrandOrgue',str(D/'BWV578.wav'),1,1)
strip.sound.pack();S.render.use_sequencer=False
for sc in bpy.data.screens:
    for a in sc.areas:
        if a.type=='VIEW_3D':
            sp=a.spaces.active;sp.camera=primary;sp.region_3d.view_camera_zoom=5
            sp.region_3d.view_perspective='CAMERA';sp.overlay.show_overlays=False
bpy.context.preferences.filepaths.save_version=0
target=D/os.getenv('SAVE','BWV578_Church.blend')
bpy.ops.wm.save_as_mainfile(filepath=str(target),relative_remap=False,compress=True)
print('Saved',target,flush=True)
if os.getenv('CHECK'):exec((D/'stills.py').read_text(encoding='utf-8'))
