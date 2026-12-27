"""Assemble the traveling-camera master from Stage.blend using Blender 5.3.
Build once locally, conform in Blender, then write portable paths with transport.py.
BWV_MODE=prefit permits unfinished images for rig validation. 'final' requires all frames.
"""
import bpy,sys,os,math,json
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from cameras import clear,install,settings,interp,curves,B,S
from craft import link
from timeline import *
from organ_midi import verify as verify_midi
import action,console,joinery,hall,square
M=Path(os.getenv('BWV_MEDIA',str(D))).resolve()
mode=os.getenv('BWV_MODE','final')
assert mode in ('prefit','final')
check_timeline()
verified_events=json.loads((D/'registration.json').read_text('utf8'))
verify_midi(M/'BWV578_Principale.mid',verified_events)
wav=M/TRACK
samples=dict(console=40,hall=int(os.getenv('HALL_NS',36)),square=int(os.getenv('SQUARE_NS',36)),chest=44)
sets=dict(console='03  |  琴台与脚键',hall='04  |  中殿与楼廊',chest='05  |  风柜内部',square='06  |  暮色广场')
def sound(sc,existing=None):
    sc.use_audio=True;sc.sync_mode='FRAME_DROP'
    e=sc.sequence_editor_create()
    st=e.strips.new_sound('BWV 578  |  GrandOrgue · 48 kHz',str(wav),1,1)
    if existing and st.sound!=existing:
        duplicate=st.sound
        st.sound=existing
        if duplicate.users==0:B.sounds.remove(duplicate)
    if not st.sound.packed_file:st.sound.pack()
    assert st.left_handle==1 and st.right_handle==TOTAL+1
    st.volume=1.;st.mute=False
    return st.sound
def render_path(scene,n):
    scene.render.use_overwrite=False;scene.render.use_placeholder=False
    scene.render.filepath='//../渲染/教堂运镜版_工作帧/'+n+'/B_'
    scene.frame_start=1;scene.frame_end=TOTAL
    scene.frame_preview_start=1;scene.frame_preview_end=TOTAL;scene.use_preview_range=False;scene.frame_step=1
    scene.render.fps=FPS;scene.render.fps_base=1.
def markers(sc,items,cams):
    for m in list(sc.timeline_markers):sc.timeline_markers.remove(m)
    for s in items:
        cam=cams[s['i']]
        sc.timeline_markers.new(cam.name,frame=s['start']).camera=cam
    sc.camera=cams[items[0]['i']]
def groups(sc,required):
    for c in list(sc.collection.children):
        if c not in required:sc.collection.children.unlink(c)
    for c in required:
        if c.name not in sc.collection.children:sc.collection.children.link(c)
def alias(group,values):
    # The hall sees the same instrument at much greater distances. EEVEE only needs a coarser
    # shadow atlas on the very small desk lights there. Keep all geometry shared with the source.
    affected=[o for o in group.objects if o in values]
    if not affected:return group
    v=B.collections.new('中殿 · '+group.name)
    for o in group.objects:
        if o not in affected:v.objects.link(o);continue
        other=o.copy();other.data=o.data.copy();other.name='中殿 · '+o.name
        other.data.shadow_maximum_resolution=values[o]
        v.objects.link(other)
    return v
def layer_instances(extra):
    ctrl=B.collections.new('取景切换 · 各场景实例');S.collection.children.link(ctrl)
    for kind,seq in extra.items():
        ins=B.collections.new('并景 · '+sets[kind][6:])
        for part in seq:ins.children.link(part)
        ob=link(ctrl,None,'切换 · '+kind);ob.instance_type='COLLECTION';ob.instance_collection=ins
        ob.empty_display_type='PLAIN_AXES';ob.empty_display_size=.016
        ob['模型']=sets[kind]
        previous=None
        for s in shots:
            hidden=area(s)!=kind
            if previous==hidden:continue
            for prop in ['hide_render','hide_viewport']:
                setattr(ob,prop,hidden)
                ob.keyframe_insert(data_path=prop,frame=s['start'])
            previous=hidden
        interp(ob,'CONSTANT')
def models():
    clear()
    assert len(B.scenes)==1
    S.name='01  |  BWV 578 · 运镜总览'
    console.build()
    nave=hall.build();joinery.place_hall()
    extras={'hall':[B.collections['Cathedral'],nave],'chest':[action.build()],'square':[square.build()]}
    cams={s['i']:install(s,False) for s in shots}
    base=[c for c in S.collection.children if all(c not in gs for gs in extras.values())]
    cam_group=B.collections['Cameras']
    assert cam_group in base
    views={}
    print('MODELS',len(B.objects),'objects',len(B.meshes),'meshes',len(cams),'cameras',flush=True)
    # Source scenes share the desk and camera objects. They can render each take past a dissolve
    # without the neighbouring shot changing its camera, lighting or visibility at the main cut.
    for kind in ('console','hall','chest','square'):
        if kind=='console':required=base
        elif kind=='hall':required=base+extras[kind]
        elif kind=='chest':required=[cam_group,B.collections['Manual_II']]+extras[kind]
        else:required=[cam_group]+extras[kind]
        groups(S,required)
        S.frame_set(1)
        before={o:o.data.shadow_maximum_resolution for c in base for o in c.objects if o.type=='LIGHT' and o.data.use_shadow}
        settings(100,samples[kind],kind)
        if kind=='chest':S.eevee.shadow_pool_size='1024'
        if kind!='console':
            S.view_settings.exposure=-.985;S.view_settings.gamma=1.033
        changed={o:o.data.shadow_maximum_resolution for o,r in before.items() if abs(r-o.data.shadow_maximum_resolution)>.0000001}
        if kind=='hall':
            required=[alias(c,changed) if c in base else c for c in required]
            for o in changed:o.data.shadow_maximum_resolution=before[o]
        sc=S.copy();sc.name=sets[kind];sc.use_fake_user=True;views[kind]=sc
        sc.compositing_node_group=S.compositing_node_group.copy()
        sc.compositing_node_group.name='显影 · '+sets[kind][:2]
        for n in sc.compositing_node_group.nodes:
            if n.type=='R_LAYERS':n.scene=sc
        groups(sc,required)
        sc['用途']='分镜原景。使用与 01 相同的机位、焦段、摄影轨道和对应的原始三维物体。'
        sc['制作区域']=kind
        render_path(sc,sc.name[:2]);part=[s for s in shots if area(s)==kind]
        markers(sc,part,cams)
        sc.frame_set(part[0]['start'])
        assert sc.camera==cams[part[0]['i']]
        assert sc.eevee.taa_render_samples==samples[kind]
        print('STAGE',sc.name,len(sc.objects),len(part),len(changed),sc.eevee.shadow_pool_size,flush=True)
    groups(S,base)
    layer_instances(extras)
    settings(100,samples['console'],'console')
    render_path(S,'01');markers(S,shots,cams)
    # A single convenient preview with all marks and the same score, distinct from the four render stages.
    for s in shots:
        k=area(s);v=views[k];f=s['start']
        for path in ['view_settings.exposure','view_settings.gamma','render.motion_blur_shutter','eevee.taa_render_samples']:
            item,key=path.split('.')
            setattr(getattr(S,item),key,getattr(getattr(v,item),key))
            S.keyframe_insert(data_path=path,frame=f)
    interp(S,'CONSTANT')
    S['剪辑']='40 段移动摄影，房间与广场均为三维场景。成片中的叠化与淡出见 02。'
    S['演奏']='全曲 68 小节。1,798 次触键，与演奏混音共用同一事件表。'
    S['行程']='每层手键 61 键，前端下压 8 毫米。30 个脚键，前端下压 13 毫米。'
    S['提示']='01 适合预览全部演奏和运镜。03 到 06 可直接编辑各景模型，设置独立的投影精度和环境光遮蔽距离。'
    S['采样来源']='GrandOrgue demo sampleset V1 · Lars Palo 录制 · CC BY-SA 2.5 SE'
    S.frame_set(1)
    master=sound(S)
    for k,sc in views.items():sound(sc,master)
    for screen in B.screens:
        for region in screen.areas:
            if region.type!='VIEW_3D':continue
            sp=region.spaces.active
            sp.camera=S.camera;sp.use_local_camera=False
            sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=5
            sp.overlay.show_overlays=False
            sp.shading.type='SOLID';sp.shading.color_type='MATERIAL'
            sp.clip_start=.001;sp.clip_end=2400
    return master
def edit(master):
    sc=B.scenes.new('02  |  成片剪辑')
    bpy.context.window.scene=sc
    render_path(sc,'02')
    sc['剪辑']='40 个原尺寸动态序列，28 次直接切换，11 次叠化，结尾 35 帧淡出。'
    sc['音轨']='全曲共用一条连续的 48 kHz 双声道混音。'
    r=sc.render;r.resolution_x=1920;r.resolution_y=1080;r.resolution_percentage=100
    r.use_compositing=False;r.use_sequencer=True;r.use_file_extension=True
    r.image_settings.file_format='PNG';r.image_settings.color_depth='8';r.image_settings.color_mode='RGB'
    r.image_settings.compression=15;r.dither_intensity=0.;r.threads_mode='FIXED';r.threads=6
    sc.view_settings.view_transform='Standard';sc.view_settings.look='None'
    sc.view_settings.exposure=0;sc.view_settings.gamma=1
    sc.sequencer_colorspace_settings.name='sRGB'
    sound(sc,master)
    e=sc.sequence_editor
    black=e.strips.new_effect('底色  |  黑',type='COLOR',channel=2,frame_start=1,length=TOTAL)
    black.color=(0.,0.,0.);black.blend_type='REPLACE'
    assert black.right_handle==TOTAL+1
    for s in shots:
        a=s['first'];last=s['last'];cut=s['start'];n=s['blend'];i=s['i']
        name=f"{i:02d}  |  {s['title']}"
        source=M/relative(s,a)
        opened=(M/'frames/S11/1877.png') if not source.exists() and mode=='prefit' else source
        assert dimensions(opened)==(1920,1080,8,2)
        st=e.strips.new_image(name,str(opened),track(s),a,fit_method='ORIGINAL')
        if opened!=source:
            st.directory=str(source.parent)+os.sep;st.elements[0].filename=source.name
        for f in range(a+1,last+1):
            p=M/relative(s,f)
            if mode=='final':assert dimensions(p)==(1920,1080,8,2),p
            st.elements.append(p.name)
        st.color_tag={'p':'COLOR_02','t':'COLOR_08','k':'COLOR_04','h':'COLOR_03','m':'COLOR_07','x':'COLOR_05'}[s['kind']]
        st.right_handle=last+1;st.blend_type='ALPHA_OVER' if n else 'REPLACE'
        assert st.duration==last-a+1 and st.left_handle==a and len(st.elements)==last-a+1
        if n:
            for f in range(a,cut+n+1):
                st.blend_alpha=opacity(s,f);st.keyframe_insert(data_path='blend_alpha',frame=f)
        if i==len(shots):
            for f in range(CLOSE,TOTAL+1):
                st.blend_alpha=opacity(s,f);st.keyframe_insert(data_path='blend_alpha',frame=f)
        sc.timeline_markers.new(name,frame=cut)
        print('STRIP',i,track(s),name,st.left_handle,st.right_handle,len(st.elements),flush=True)
    for st in e.strips:st.select=False
    interp(sc,'LINEAR');sc.frame_set(1)
    return sc
def document():
    t=B.texts.new('演奏说明 · BWV 578')
    t.write('巴赫《g 小调小赋格》BWV 578    教堂运镜版\n\n')
    t.write('01  预览全曲的三维演奏和摄影轨道。按空格试听，使用小键盘 0 进入相机视角。\n')
    t.write('02  在视频序列编辑器中检查全片，含叠化、最终淡出和连续原声。所有序列为 1920 × 1080 原尺寸逐帧素材。\n')
    t.write('03  可编辑琴台、长凳、两层键盘及脚键。选中琴键，press 控制下压幅度。Manual_I、Manual_II 和 Pedal 共 152 键。\n')
    t.write('04  与 03 共用琴体，含中殿、烛台、东侧圣所和西端楼廊。05  机械剖视，风阀随上层琴键联动。06  教堂全景与广场。\n')
    t.write('修改模型后需重渲相关分镜，02 通过相对路径读取序列。各镜头的原始起止帧（含叠化余量）如下。\n\n')
    for s in shots:
        t.write(f"{s['i']:02d}    {sets[area(s)][:2]}    {s['first']:04d} – {s['last']:04d}     {s['title']}\n")
    t.write('\n谱源为 1891 年巴赫全集第 38 卷，Ernst Naumann 编订，第 116 至 120 页。\n')
    t.write('GrandOrgue demo sampleset V1，Lars Palo 录制。音管经移调、重组音栓、混合与混响处理，并与动画同步。\n')
    t.write('© 2006 Milan Digital Audio LLC   © 2009–2015 GrandOrgue contributors\n')
    t.write('https://github.com/GrandOrgue/grandorgue/releases/tag/3.17.3-1\n')
    t.write('CC BY-SA 2.5 SE   https://creativecommons.org/licenses/by-sa/2.5/se/\n')
def finish():
    bpy.context.window.scene=S;S.frame_set(1)
    target=D/os.getenv('OUTBLEND','Editwork.blend' if mode=='prefit' else 'Final.blend')
    assert not target.exists(),target
    def rel(path):return bpy.path.relpath(str(path),start=str(target.parent))
    for img in B.images:
        if not img.filepath:continue
        path=M/'score'/Path(img.filepath).name
        assert img.packed_file and img.packed_file.data==path.read_bytes()
        img.filepath=rel(path)
    for snd in list(B.sounds):
        if snd.users==0:B.sounds.remove(snd);continue
        assert snd.packed_file and snd.packed_file.data==wav.read_bytes()
        snd.filepath=rel(wav)
    for sc in B.scenes:
        for st in sc.sequence_editor.strips:
            if st.type=='IMAGE':st.directory=rel(st.directory).replace('\\','/').rstrip('/')+'/'
    document()
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=str(target),relative_remap=False,compress=True)
    print('Saved',target,len(B.sounds),'sounds,',len(B.scenes),'scenes',flush=True)
if __name__=='__main__':
    master=models()
    edit(master)
    finish()
