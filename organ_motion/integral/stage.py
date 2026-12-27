"""Build a new performance in the approved V2 Blender room, keeping its original lights and colour science."""
import bpy,sys,os,math,json
from mathutils import Vector
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from shots import storyboard,frame,M
from music import DURATION,TOTAL,FPS
B=bpy.data
S=bpy.context.scene
C=B.collections['Cathedral']
def val(k,v):return float(os.getenv(k,str(v)))
def read(f):return json.loads((D/f).read_text(encoding='utf8'))
def write(f,o):(D/f).write_text(json.dumps(o,indent=1,ensure_ascii=False),encoding='utf8')
def curves(o):
    if not o.animation_data or not o.animation_data.action:return
    for layer in o.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for crv in bag.fcurves:yield crv
def interp(o,name):
    for crv in curves(o):
        for p in crv.keyframe_points:p.interpolation=name
        crv.update()
events=read('registration.json')
shots=storyboard()
manuals=('Manual_I','Manual_II','Pedal')
keymap={(g,k['midi_note']):k for g in manuals for k in B.collections[g].objects if 'midi_note' in k}
def cycles(samples):
    S.render.engine='CYCLES'
    S.cycles.device='CPU'
    S.render.threads_mode='FIXED';S.render.threads=int(val('THREADS',10))
    S.cycles.samples=int(samples)
    S.cycles.max_bounces=4
    S.cycles.diffuse_bounces=2
    S.cycles.glossy_bounces=2
    S.cycles.transmission_bounces=1
    S.cycles.sample_clamp_indirect=3.
    S.cycles.use_adaptive_sampling=True
    S.cycles.adaptive_threshold=.032
    S.cycles.adaptive_min_samples=min(12,int(samples))
    S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE'
    S.cycles.use_animated_seed=False;S.cycles.seed=578
    S.render.use_persistent_data=True
def keys_engine(samples=40):
    S.render.engine='BLENDER_EEVEE'
    S.eevee.taa_render_samples=int(samples)
    S.eevee.use_raytracing=True
    S.eevee.use_fast_gi=True
    S.eevee.fast_gi_method='AMBIENT_OCCLUSION_ONLY'
    S.eevee.fast_gi_distance=.044
    S.eevee.fast_gi_quality=.79
    S.eevee.fast_gi_ray_count=4
    S.eevee.fast_gi_step_count=14
    S.eevee.ray_tracing_options.screen_trace_thickness=.003
    S.eevee.ray_tracing_options.screen_trace_quality=.8
    S.render.use_persistent_data=True
    S.render.use_motion_blur=True
    S.render.motion_blur_shutter=.28
    S.render.motion_blur_position='CENTER'
    S.eevee.motion_blur_steps=1

def perform():
    assert len(keymap)==152
    for (collection,n),key in keymap.items():
        if key.animation_data and key.animation_data.action:key.animation_data.action=None
        assert key.animation_data and len(key.animation_data.drivers)==1
        key['press']=0.
        pairs=sorted((a*FPS+1,b*FPS+1) for a,b,m,g in events if m==n and g==collection)
        key['event_count']=len(pairs)
        if not pairs:continue
        ispedal=collection=='Pedal'
        points={1:0.,TOTAL:0.}
        for j,(a,b) in enumerate(pairs):
            before=1.06 if ispedal else .87
            if j:before=min(before,(a-pairs[j-1][1])*.51)
            after=.78 if ispedal else .62
            if j+1<len(pairs):after=min(after,(pairs[j+1][0]-b)*.46)
            points[a-before]=0.;points[a]=1.;points[b-.18]=1.;points[b+after]=0.
        # Build the dense fractional-frame action in bulk. Same hinge and travel as in V2.
        assert len(points)==len(pairs)*4+2
        key.keyframe_insert(data_path='["press"]',frame=1)
        fc=next(curves(key))
        assert fc.data_path=='["press"]'
        fc.keyframe_points.add(count=len(points)-1)
        fc.keyframe_points.foreach_set('co',[v for pair in sorted(points.items()) for v in pair])
        for p in fc.keyframe_points:p.interpolation='LINEAR'
        fc.update()
        assert len(fc.keyframe_points)==len(points)
    for a,b,n,g in events:assert (g,n) in keymap
    print('Performance:',sum(k['event_count'] for k in keymap.values()),'keys',len(keymap),flush=True)
def book():
    images={}
    for page in range(1,6):
        src=D/'score'/f'page-{page}.png'
        if page<=2:
            img=B.images[f'BGA-{173+page}.png']
            assert img.packed_file and img.packed_file.data==src.read_bytes()
            img.filepath=str(src)
        else:
            img=B.images.load(str(src));img.pack()
        img.name=f'BGA XXXVIII · p. {115+page}'
        images[page]=img
    for side in [0,1]:
        m=B.materials['BGA 1891 · page '+str(side+116)]
        nt=m.node_tree
        tint=next(n for n in nt.nodes if n.type=='MIX_RGB')
        initial=nt.nodes['Image Texture'];initial.location=(-1230,430)
        original=initial.outputs['Color']
        for k,(pg,f) in enumerate([(3,frame(M(32)+1.0)),(4,frame(M(45,3)+1.0))]):
            new=nt.nodes.new('ShaderNodeTexImage');new.image=images[pg+side]
            new.location=(-1230,70-k*370)
            mx=nt.nodes.new('ShaderNodeMixRGB');mx.blend_type='MIX'
            mx.label=f'BGA p.{115+pg+side}  •  f{f}';mx.location=(-855+230*k,335-100*k)
            nt.links.new(original,mx.inputs[1]);nt.links.new(new.outputs[0],mx.inputs[2])
            for j,v in ((1,0.),(f-1,0.),(f,1.)):
                mx.inputs[0].default_value=v;mx.inputs[0].keyframe_insert(data_path='default_value',frame=j)
            original=mx.outputs[0]
        nt.links.new(original,tint.inputs[1])
        tint.location=(-363,165)
        interp(nt,'CONSTANT')
        m.name='BGA 1891 | '+('右页 117 / 119 / 120' if side else '左页 116 / 118 / 119')
        B.objects['BGA 1891 · page '+str(side+116)].name='BGA | '+('右页' if side else '左页')
def setup():
    assert S.name.startswith('01') and len(B.scenes)==2
    S.frame_set(1)
    S.sequence_editor_clear()
    for scene in list(B.scenes):
        if scene!=S:B.scenes.remove(scene)
    for a in list(B.sounds):
        if not a.users:B.sounds.remove(a)
    for k in list(S.timeline_markers):S.timeline_markers.remove(k)
    for ob in list(B.collections['Cameras'].objects):B.objects.remove(ob,do_unlink=True)
    for d in list(B.cameras):
        if d.users==0:B.cameras.remove(d)
    S.name='01  |  BWV 578 · 三维演奏'
    S.frame_start=1;S.frame_end=TOTAL
    S.render.fps=FPS;S.render.fps_base=1.
    S.frame_preview_start=1;S.frame_preview_end=TOTAL;S.use_preview_range=False
    S.render.resolution_x=1920;S.render.resolution_y=1080;S.render.resolution_percentage=100
    S.render.use_file_extension=True;S.render.use_overwrite=False;S.render.use_sequencer=False
    S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB'
    S.render.image_settings.color_depth='8';S.render.image_settings.compression=20
    S.render.filepath='//../渲染/完整版_模型帧/B_'
    S.sync_mode='FRAME_DROP'
    S['score']='J. S. Bach | Fugue in G minor, BWV 578 | BGA XXXVIII (1891), no. XVIII, pp.116–120'
    S['timing']=f'30 fps | 70 bpm | 0.8 s preroll | final fermata | {len(events)} key attacks'
    S['谱源']='Bach-Gesellschaft Ausgabe 38, Ernst Naumann (1891) · pp. 116–120 · 小节 1–68'
    S['分镜']='23 个固定机位镜头，随乐句剪切。镜头叠化与结尾淡出在 02 中调整。'
    S['工作流']='01 为可编辑模型、琴键动作和摄影机。02 为成片剪辑。重新渲染模型与分镜素材后再同步更新 02。'
    S['音频']='GrandOrgue Demo V1 · Lars Palo 录制 · CC BY-SA 2.5 SE · 采样移调与混响，详见署名'
    S['键盘']='同一张表驱动音轨和全部 152 键。谱页在两次教堂过场时更新。'
    keys_engine(40)
    perform()
    book()
    for o in C.objects:
        o.animation_data_clear()
        last=None
        for shot in shots:
            if shot['keys']==last:continue
            last=o.hide_render=shot['keys']
            o.keyframe_insert(data_path='hide_render',frame=shot['start'])
        interp(o,'CONSTANT')
    for shot in shots:
        name=f"{shot['i']:02d}  |  {shot['title']}"
        cam=B.cameras.new(name);cam.clip_start=.016;cam.clip_end=38
        cam.passepartout_alpha=1.
        o=B.objects.new(name,cam)
        B.collections['Cameras'].objects.link(o)
        o.location=shot['eye']
        o.rotation_euler=(Vector(shot['at'])-Vector(shot['eye'])).to_track_quat('-Z','Y').to_euler()
        if shot['iris']:
            cam.dof.use_dof=True;cam.dof.aperture_fstop=shot['iris'];cam.dof.aperture_blades=9
            cam.dof.focus_distance=(Vector(shot['at'])-o.location).length+shot['offset']
        for f,l in [(shot['start'],shot['lens']),(shot['end'],shot['lens']*shot['ratio'])]:
            cam.lens=l;cam.keyframe_insert(data_path='lens',frame=f)
        S.timeline_markers.new(name,frame=shot['start']).camera=o
        if shot['i']==1:S.camera=o
    S.frame_set(1)
    for sc in B.screens:
        for area in sc.areas:
            if area.type=='VIEW_3D':
                sp=area.spaces.active;sp.camera=S.camera;sp.region_3d.view_perspective='CAMERA'
                sp.region_3d.view_camera_zoom=5;sp.overlay.show_overlays=False
                sp.shading.type='SOLID';sp.shading.color_type='MATERIAL'
    # Discard unused actions from ten-second performance only in the new file.
    for a in list(B.actions):
        if a.users==0:B.actions.remove(a)
    bpy.context.preferences.filepaths.save_version=0
    print('Scene',S.name,len(S.objects),len(S.timeline_markers),S.camera.name,flush=True)
def optics():
    results={};table={};S.frame_set(1)
    for shot,m in zip(shots,sorted(S.timeline_markers,key=lambda m:m.frame)):
        assert m.frame==shot['start']
        cam=m.camera
        crv=next(curves(cam.data))
        lenses=[round(crv.evaluate(f),7) for f in range(shot['first'],shot['last']+1)]
        table[shot['short']+str(shot['i'])]=lenses
        if not shot['keys']:continue
        S.frame_set(shot['end'])
        assert S.camera==cam
        include_ped=shot['short']=='Console'
        bounds={};failed=[]
        for a,b,n,g in events:
            if b*FPS+1<shot['first'] or a*FPS+1>shot['last']:continue
            if g=='Pedal' and not include_ped:continue
            obj=keymap[g,n]
            tip=min(v.co.y for v in obj.data.vertices)+.009
            h=max(v.co.z for v in obj.data.vertices)
            for z in [h,h-obj['travel_mm']/1000]:
                p=world_to_camera_view(S,cam,obj.location+Vector((0,tip,z)))
                bounds[g,n]=[round(p.x,4),round(p.y,4)]
                if min(p.x,1.-p.x,p.y,1.-p.y)<.05:failed.append((g,n))
        rng=[(min(v[j] for v in bounds.values()),max(v[j] for v in bounds.values())) for j in (0,1)]
        print('Framing',shot['short'],len(bounds),rng,'outside guide',sorted(set(failed)),flush=True)
        results[shot['short']]=dict(points={f'{k}_{n}':v for (k,n),v in bounds.items()},bounds=rng,outliers=sorted(set(failed)))
    write('framing.json',results);write('lens.json',table)
    S.frame_set(1)
def save():
    S.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(D/os.environ.get('BASEFILE','Stage.blend')),relative_remap=False,compress=True)
    print('Stage complete, original project left in place.',flush=True)
if __name__=='__main__':
    setup();optics();save()

