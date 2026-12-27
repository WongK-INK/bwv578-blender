import bpy,os,sys,math,json
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from cut import *
from craft import col,link,S,B
def curves(o):
    if o.animation_data and o.animation_data.action:
        for layer in o.animation_data.action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    if bag.slot!=o.animation_data.action_slot:continue
                    for c in bag.fcurves:yield c
def interp(o,typ='LINEAR'):
    for c in curves(o):
        for p in c.keyframe_points:p.interpolation=typ
        c.update()
def clear():
    S.frame_set(1)
    for m in list(S.timeline_markers):S.timeline_markers.remove(m)
    for o in list(B.collections['Cameras'].objects):B.objects.remove(o,do_unlink=True)
    for d in list(B.cameras):
        if d.users==0:B.cameras.remove(d)
    for o in B.collections['Cathedral'].objects:o.animation_data_clear();o.hide_render=False
    if S.sequence_editor:S.sequence_editor_clear()
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.filepaths.file_preview_type='NONE'
def install(s,bind=True):
    name='%02d  |  %s'%(s['i'],s['title'])
    d=B.cameras.new(name)
    d.clip_start={'console':.015,'hall':.09,'square':.35,'chest':.004}[area(s)]
    d.clip_end={'console':9,'hall':44,'square':2400,'chest':2.5}[area(s)]
    d.passepartout_alpha=1.
    if s['iris']:
        d.dof.use_dof=True;d.dof.aperture_fstop=s['iris'];d.dof.aperture_blades=9
    o=link(B.collections['Cameras'],d)
    prev=None
    # Every eighth frame plus the exact head, cut, tail and chord. Include fractional shutter handles.
    frames=sorted(set(range(s['first'],s['last']+1,4 if s['kind']=='x' else 6))|{s['first']-1,s['start'],s['end'],s['last'],s['last']+1})
    for f in frames:
        eye,target,l,foc=pose(s,f)
        o.location=eye
        q=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y')
        prev=q.to_euler('XYZ',prev) if prev else q.to_euler()
        o.rotation_euler=prev
        d.lens=l;d.keyframe_insert(data_path='lens',frame=f,group='摄影 · 焦段')
        if s['iris']:
            d.dof.focus_distance=foc;d.dof.keyframe_insert(data_path='focus_distance',frame=f,group='摄影 · 焦点')
        for data in ('location','rotation_euler'):o.keyframe_insert(data_path=data,frame=f,group='轨道 · 机位与方向')
    # Continuous first derivative on the rig. Lenses travel in sync.
    for anim in (o,d):
        for c in curves(anim):
            for p in c.keyframe_points:
                p.interpolation='BEZIER'
                p.handle_left_type=p.handle_right_type='AUTO_CLAMPED'
            c.update()
    o['movement']=s['name'];o['cue']=fmt(s['time'])
    if bind:S.timeline_markers.new(name,frame=s['start']).camera=o
    return o
def settings(pct=100,ns=40,kind='console'):
    S.render.engine='BLENDER_EEVEE'
    E=S.eevee
    E.taa_render_samples=ns
    E.use_raytracing=True;E.use_fast_gi=True
    E.fast_gi_method='AMBIENT_OCCLUSION_ONLY'
    E.fast_gi_distance={'console':.049,'hall':.7,'square':1.4,'chest':.022}[kind]
    E.fast_gi_quality=.77;E.fast_gi_ray_count=4;E.fast_gi_step_count=14
    E.ray_tracing_options.screen_trace_thickness={'console':.003,'hall':.07,'square':.12,'chest':.001}[kind]
    E.ray_tracing_options.screen_trace_quality=.8
    E.shadow_ray_count=3;E.shadow_step_count=8
    if kind!='chest':
        # The 1080p wide interior requires more than 6,144 shadow pages.
        # Keep the original light sampling and expand the atlas to 8,192 pages.
        E.shadow_pool_size='2048' if kind=='hall' else '1536'
        for ob in S.objects:
            if ob.type!='LIGHT' or not ob.data.use_shadow:continue
            L=ob.data
            if kind=='hall':
                # Reserve the fine atlas pages for the organ, carvings and direct
                # key light. Broad secondary light on distant stone and floors
                # needs coarser texels than the nearby metalwork.
                if ob.name.startswith(('Aisle','Pier','Return','Low return','Nave bounce','Stone bounce','Vault bounce')):
                    L.shadow_maximum_resolution=.012
                elif ob.name.startswith('拱廊'):
                    L.shadow_maximum_resolution=.009
                elif ob.name in B.collections['Cathedral'].objects:
                    L.shadow_maximum_resolution=.0039
                else:
                    L.shadow_maximum_resolution=.0054
            elif ob.name.startswith(('侧柜','琴凳','机身','正面','翼侧','柱墙')):
                L.shadow_maximum_resolution=.00114
            elif ob.name.startswith('脚键'):
                L.shadow_maximum_resolution=.00036
            elif kind=='square':L.shadow_maximum_resolution=.0155
            elif ob.name.startswith(('Gallery light','Rim','Fill','Bounce','Stopboard')):
                L.shadow_maximum_resolution=.0009
    R=S.render;R.use_sequencer=False;R.use_compositing=True
    R.resolution_percentage=pct;R.resolution_x=1920;R.resolution_y=1080
    R.use_motion_blur=True;R.motion_blur_shutter=.36 if kind=='console' else .42
    R.motion_blur_position='CENTER';E.motion_blur_steps=1
    R.image_settings.file_format='PNG';R.image_settings.color_mode='RGB';R.image_settings.color_depth='8';R.image_settings.compression=16
    R.use_file_extension=True;R.use_overwrite=True;R.use_persistent_data=True
    R.use_placeholder=False;R.fps=30;R.fps_base=1.
    R.threads_mode='FIXED';R.threads=9
    if kind=='console':
        S.view_settings.exposure=-.775
        S.view_settings.gamma=1.057
    S.frame_start=1;S.frame_end=TOTAL
def read(x):return json.loads((D/x).read_text('utf8'))
def write(x,v):
    target=D/x;target.parent.mkdir(exist_ok=True,parents=True)
    target.write_text(json.dumps(v,ensure_ascii=False,indent=1),'utf8')
def get_keys():return {(g,o['midi_note']):o for g in ['Manual_I','Manual_II','Pedal'] for o in B.collections[g].objects if 'midi_note' in o}
def where(o,p):
    return world_to_camera_view(S,S.camera,o.matrix_world @ Vector(p))
def mark(o,tip=.006):
    y=min(v.co.y for v in o.data.vertices)
    z=max(v.co.z for v in o.data.vertices)
    return where(o,(0,y+tip,z))
def guides(cams):
    ev=read('registration.json')
    keys=get_keys()
    dump={}
    for s in SHOTS:
        kind=s['kind']
        if kind not in 'ktp':continue
        cam=cams[s['i']];S.camera=cam
        rows=[];out=[]
        for a,b,n,g in ev:
            f=frame(a)
            if f<s['start'] or f>s['end']:continue
            if kind=='p' and g!='Pedal':continue
            if kind=='k' and g=='Pedal':continue
            S.frame_set(f)
            assert cam==S.camera
            ob=keys[g,n]
            p=mark(ob,.023 if g=='Pedal' else .008)
            row=[g,n,f,round(p.x,4),round(p.y,4)]
            rows.append(row)
            if min(p.x,1-p.x,p.y,1-p.y)<.036:out.append(row)
        dump[s['name']]=rows
        ranges=[(min(row[j] for row in rows),max(row[j] for row in rows)) for j in [3,4]]
        print('GUIDE',s['i'],s['name'],ranges,len(rows),len(out),out[:4],flush=True)
    write('guides.json',dump)
def config(name):
    if name in ('console','hall'):
        import console,joinery
        console.build()
        if name=='hall':
            import hall
            hall.build();joinery.place_hall()
        else:
            B.collections['Cathedral'].hide_render=True
    else:
        for group in S.collection.children:
            if group.name not in ['Cathedral','Cameras']:group.hide_render=True
        if name=='chest':
            B.collections['Cathedral'].hide_render=True
            import action
            action.build()
        if name=='square':
            B.collections['Cathedral'].hide_render=True
            import square
            square.build()
def save(name):
    S.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(D/name),compress=True,relative_remap=False)
def preview():
    tag=os.getenv('TAG','proof');kind=os.getenv('SCENE','console')
    clear();config(kind)
    pct=int(os.getenv('PCT',42));ns=int(os.getenv('NS',10))
    settings(pct,ns,kind)
    if os.getenv('NO_MB'):S.render.use_motion_blur=False
    cams={s['i']:install(s,False) for s in SHOTS if area(s)==kind}
    if os.getenv('GUIDES'):guides(cams)
    if os.getenv('BENCHCHECK'):
        from sight import test
        test(cams)
    if os.getenv('DRAFT'):S.camera=next(iter(cams.values()));save(os.getenv('DRAFT'))
    seq=[]
    if os.getenv('IDS'):ids=[int(k) for k in os.getenv('IDS').split(',')]
    else:ids=list(cams)
    for i in ids:
        s=SHOTS[i-1]
        for pct in list(map(float,os.getenv('AT','.5').split(','))):
            seq.append((i,round(s['first']+pct*(s['last']-s['first']))))
    if os.getenv('FRAMES'):
        seq=[]
        for f in map(int,os.environ['FRAMES'].split(',')):
            data=[s for s in SHOTS if s['i'] in ids and s['first']<=f<=s['last']]
            assert len(data)==1,(f,ids)
            seq.append((data[0]['i'],f))
    for i,f in seq:
        cam=cams[i];S.camera=cam
        S.frame_set(f)
        print('PROOF',i,f,cam.name,flush=True)
        S.render.filepath=str(D/'proof'/('%s_%02d_%04d.png'%(tag,i,f)))
        bpy.ops.render.render(write_still=True)
