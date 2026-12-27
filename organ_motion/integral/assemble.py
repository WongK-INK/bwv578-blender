"""Build the complete scored 3D performance and, when sources are ready, the 23-shot edit.
Run in Blender 5.3 on Stage.blend. BWV_MODE = 'play' (standalone controls), 'trial'
(in-memory edit check), 'prefit' (edit with the true filenames, before rendering has ended)
or 'final' (requires every source). No external inputs other than the files named below.
"""
import os,sys,math,bpy
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from stage import B,S,curves,interp
from timeline import shots,TRACK,TOTAL,FPS,CLOSE,track,opacity,scale,relative,width,dimensions,check_timeline
from collections import Counter
check_timeline()
M=Path(os.getenv('BWV_MEDIA',str(D))).resolve()
mode=os.getenv('BWV_MODE','final')
assert mode in ('play','trial','prefit','final')
wav=M/TRACK
def sound(scene):
    e=scene.sequence_editor_create()
    st=e.strips.new_sound('BWV 578  |  GrandOrgue · 48 kHz',str(wav),1,1)
    if not st.sound.packed_file:st.sound.pack()
    st.volume=1.;st.mute=False;scene.use_audio=True;scene.sync_mode='FRAME_DROP'
    assert st.left_handle==1 and st.right_handle==TOTAL+1
    return st
def prepare():
    assert S.name.startswith('01') and len(B.scenes)==1
    S.frame_set(1)
    assert len(S.timeline_markers)==len(shots)
    if S.sequence_editor:S.sequence_editor_clear()
    S.render.use_sequencer=False;S.render.use_overwrite=False
    S['演奏']='主速度每分钟 70 拍，四个声部，终止处渐慢。按空格听配乐。'
    S['音色']='Principale · 正常高音。脚键采用 16′ 与 8′ 基础音栓，收紧低频混响。'
    S['触键']='上层 910 次，下层 709 次，脚键 179 次。手键前端下行 8 毫米，脚键 13 毫米。'
    S['分镜']='23 个镜头，保持朝向，按乐句切换。教堂与琴台在同一三维场景内分区搭建。'
    S['音频']='GrandOrgue Demo V1 · Lars Palo 录制 · CC BY-SA 2.5 SE · 音管采样经移调、混合与混响。'
    S['工作流']=('三维演奏单文件，乐谱和音轨都已打包。可在时间线上查看分镜与键盘动作。'
        if mode=='play' else '01 中编辑模型和演奏。02 使用渲染素材剪辑。改变模型后需重渲染相关镜头。')
    src=sound(S)
    assert S.camera==min(S.timeline_markers,key=lambda x:x.frame).camera
    for screen in B.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                sp=area.spaces.active
                sp.camera=S.camera;sp.use_local_camera=False
                sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=5
                sp.overlay.show_overlays=False
                sp.shading.type='SOLID';sp.shading.color_type='MATERIAL'
    return src
def edit(master):
    sc=B.scenes.new('02  |  成片剪辑')
    bpy.context.window.scene=sc
    sc.frame_start=1;sc.frame_end=TOTAL
    sc.frame_preview_start=1;sc.frame_preview_end=TOTAL;sc.use_preview_range=False
    sc.sync_mode='FRAME_DROP'
    sc['剪辑']='十次叠化，十二次直接切换。末尾 3.20 秒淡至黑场。'
    sc['音轨']='连续立体声录音，与场景 01 共享。'
    sc['素材']='13 段手键序列，9 张教堂机位底图，其中中殿在两处使用。'
    r=sc.render;r.resolution_x=1920;r.resolution_y=1080;r.resolution_percentage=100
    r.use_compositing=False;r.use_sequencer=True;r.fps=FPS;r.fps_base=1.
    r.use_file_extension=True;r.use_overwrite=False
    r.image_settings.file_format='PNG';r.image_settings.color_depth='8';r.image_settings.color_mode='RGB'
    r.image_settings.compression=15
    r.dither_intensity=0.;r.threads_mode='FIXED';r.threads=6
    sc.view_settings.view_transform='Standard';sc.view_settings.look='None'
    sc.view_settings.exposure=0;sc.view_settings.gamma=1
    sc.sequencer_colorspace_settings.name='sRGB'
    r.filepath='//../渲染/教堂完整版_合成/B_'
    mix=sound(sc)
    if mix.sound!=master.sound:
        old=mix.sound
        try:
            mix.sound=master.sound
            if old.users==0:B.sounds.remove(old)
        except (AttributeError,TypeError):pass
    e=sc.sequence_editor
    black=e.strips.new_effect('底色  |  黑',type='COLOR',channel=2,frame_start=1,length=TOTAL)
    black.color=(0.,0.,0.);black.blend_type='REPLACE'
    assert black.right_handle==TOTAL+1
    for s in shots:
        a=s['first'];last=s['last'];cut=s['start'];n=s['blend'];i=s['i']
        name=f"{i:02d}  |  {s['title']}"
        source=M/relative(s,a)
        w=width(s)
        if mode=='trial':
            source=M/('manuals/K_0001.png' if s['keys'] else 'church/Nave.png')
            w=dimensions(source)[0]
        if mode=='prefit' and s['keys'] and not source.exists():
            source=M/'manuals/K_0001.png'
        assert dimensions(source)==(w,w*9//16,8 if s['keys'] else 16,2)
        st=e.strips.new_image(name,str(source),track(s),a,fit_method='ORIGINAL')
        if s['keys']:
            if mode=='prefit':st.elements[0].filename=Path(relative(s,a)).name
            for f in range(a+1,last+1):
                p=M/relative(s,f)
                if mode=='final':assert dimensions(p)==(1920,1080,8,2),p
                st.elements.append(source.name if mode=='trial' else p.name)
            st.color_tag='COLOR_04'
        else:
            st.color_tag='COLOR_03' if s['short']!='Nave' else 'COLOR_05'
            st.transform.filter='CUBIC_MITCHELL'
            for f in range(a,last+1):
                z=scale(s,f)*width(s)/w
                st.transform.scale_x=st.transform.scale_y=z
                for key in ('scale_x','scale_y'):st.transform.keyframe_insert(data_path=key,frame=f)
        st.right_handle=last+1
        st.blend_type='ALPHA_OVER' if n else 'REPLACE'
        assert st.duration==last-a+1 and st.left_handle==a
        assert len(st.elements)==(last-a+1 if s['keys'] else 1)
        if n:
            for f in range(a,cut+n+1):
                st.blend_alpha=opacity(s,f);st.keyframe_insert(data_path='blend_alpha',frame=f)
        if i==len(shots):
            for f in range(CLOSE,TOTAL+1):
                st.blend_alpha=opacity(s,f);st.keyframe_insert(data_path='blend_alpha',frame=f)
        sc.timeline_markers.new(name,frame=cut)
        print('STRIP',i,track(s),name,st.left_handle,st.right_handle,len(st.elements),flush=True)
    for st in e.strips:st.select=False
    interp(sc,'LINEAR')
    sc.frame_set(1)
    return sc
def document():
    t=B.texts.new('演奏说明 · BWV 578')
    t.write('巴赫《g 小调小赋格》BWV 578\n\n')
    t.write('按空格试听，时间线标记对应 23 个镜头。使用相机视角检查取景。\n')
    t.write('Manual_I 是下层键，Manual_II 是上层键，Pedal 是脚键。各键的 press 控制下压幅度。\n')
    if mode!='play':
        t.write('切换至场景 02 后打开视频序列编辑器，可检查叠化、变焦和尾声淡出。分镜素材使用相对路径。\n')
    t.write('\n乐谱选自 1891 年巴赫全集第 38 卷，Ernst Naumann 编订，第 116 至 120 页。\n')
    t.write('GrandOrgue demo sampleset V1，Lars Palo 录制。音管经移调、重组音栓、加入混响，并与演奏动画同步。\n')
    t.write('© 2006 Milan Digital Audio LLC   © 2009–2015 GrandOrgue contributors\n')
    t.write('https://github.com/GrandOrgue/grandorgue/releases/tag/3.17.3-1\n')
    t.write('CC BY-SA 2.5 SE   https://creativecommons.org/licenses/by-sa/2.5/se/\n')
def finish():
    bpy.context.window.scene=S;S.frame_set(1)
    for sc in B.scenes:sc.frame_set(1)
    for img in B.images:
        if not img.filepath:continue
        path=M/'score'/Path(img.filepath).name
        assert img.packed_file and img.packed_file.data==path.read_bytes()
        img.filepath=str(path)
    for snd in B.sounds:
        assert snd.packed_file and snd.packed_file.data==wav.read_bytes()
        snd.filepath=str(wav)
    document()
    if mode=='trial':
        print('In-memory test only',flush=True)
        return
    bpy.context.preferences.filepaths.save_version=0
    name={'play':'BWV578_三维演奏_定稿.blend','prefit':'Prefit.blend','final':'Final.blend'}[mode]
    target=D/os.getenv('OUTBLEND',name)
    assert not target.exists(),target
    # Give the local working file paths relative to its own directory.
    for img in B.images:
        if img.filepath:img.filepath=bpy.path.relpath(img.filepath,start=str(target.parent))
    for snd in B.sounds:snd.filepath=bpy.path.relpath(snd.filepath,start=str(target.parent))
    for sc in B.scenes:
        for st in sc.sequence_editor.strips:
            if st.type=='IMAGE':st.directory=bpy.path.relpath(st.directory,start=str(target.parent)).rstrip('\\/')+'/'
    bpy.ops.wm.save_as_mainfile(filepath=str(target),relative_remap=False,compress=True)
    print('Saved',target,len(B.sounds),'sounds,',len(B.scenes),'scenes',flush=True)
if __name__=='__main__':
    master=prepare()
    if mode!='play':E=edit(master)
    finish()
