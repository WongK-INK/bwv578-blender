"""Set up editable Blender VSE conform with the actual manual frames and the two overscanned static sets."""
import os,bpy,json,math
from pathlib import Path
D=Path(os.environ.get('BWV_MEDIA',str(Path(__file__).resolve().parent)))
WORK=Path(__file__).resolve().parent
B=bpy.data
def new_music(scene,source,name):
    e=scene.sequence_editor_create()
    sound=e.strips.new_sound(name,str(source),1,1)
    if not sound.sound.packed_file:sound.sound.pack()
    assert sound.sound.packed_file
    sound.volume=1.
    scene.use_audio=True
    return sound
def scene_edit(test=False):
    sc=B.scenes.new('02  |  成片剪辑')
    bpy.context.window.scene=sc
    sc.frame_start=1;sc.frame_end=300;sc.sync_mode='FRAME_DROP'
    r=sc.render
    r.resolution_x=1920;r.resolution_y=1080;r.resolution_percentage=100
    r.use_compositing=False;r.use_sequencer=True
    r.fps=30;r.fps_base=1;r.use_overwrite=False
    r.use_file_extension=True
    r.filepath='//../渲染/教堂版_v2_合成/B_'
    r.image_settings.file_format='PNG';r.image_settings.color_depth='8';r.image_settings.color_mode='RGB'
    r.image_settings.compression=15
    r.dither_intensity=0.
    r.threads_mode='FIXED';r.threads=6
    sc.view_settings.view_transform='Standard';sc.view_settings.look='None'
    sc.view_settings.exposure=0;sc.view_settings.gamma=1
    sc.sequencer_colorspace_settings.name='sRGB'
    e=sc.sequence_editor_create()
    table=json.loads((D/'lens.json').read_text())
    key=D/'manuels'/'K_0001.png'
    k=e.strips.new_image('I   |   双层键盘',str(key),2,1,fit_method='ORIGINAL')
    for f in range(2,157):
        name='K_%04d.png'%f
        if not test:assert (key.parent/name).is_file()
        elif not (key.parent/name).is_file():name='K_%04d.png'%(f-75)
        k.elements.append(name)
    k.blend_type='REPLACE';k.color_tag='COLOR_04'
    k.right_handle=157
    assert len(k.elements)==156 and k.duration==156,(len(k.elements),k.duration)
    def room(i,t0,t1,marker,name,width,seq):
        src=D/f'view_{i}.png' if not test else D/f'e_{180 if i==2 else 260}.png'
        if not src.is_file():raise FileNotFoundError(src)
        clip=e.strips.new_image(name,str(src),i+1,t0,fit_method='ORIGINAL')
        clip.right_handle=t1+1
        clip.blend_type='ALPHA_OVER' if seq else 'REPLACE'
        clip.transform.filter='CUBIC_MITCHELL'
        clip.color_tag='COLOR_03' if i==2 else 'COLOR_05'
        # The 3-D set and camera body are stationary. Scale is exactly the pinhole focal length ratio.
        initial=table[marker-1][i-1]
        for f in range(t0,t1+1):
            z=table[f-1][i-1]/initial*1920./width
            clip.transform.scale_x=clip.transform.scale_y=z
            for attr in ['scale_x','scale_y']:clip.transform.keyframe_insert(data_path=attr,frame=f)
        for f in (range(marker-seq,marker+seq+1) if seq else ()): 
            alpha=(1-math.cos(math.pi*(f-marker+seq)/(2*seq)))*.5
            clip.blend_alpha=alpha
            clip.keyframe_insert(data_path='blend_alpha',frame=f)
        return clip
    w=998 if test else 2208
    m=room(2,139,219,148,'II  |   银管与雕饰',w,9)
    n=room(3,220,300,220,'III |   教堂中殿',w,0)
    for f,title in [(1,'触键'),(148,'银管'),(220,'中殿')]:sc.timeline_markers.new(title,frame=f)
    new_music(sc,D/'BWV578_v2.wav','BWV 578 | GrandOrgue • 48 kHz')
    for s in e.strips:
        s.select=False
        print(s.name,s.type,s.channel,s.left_handle,s.right_handle,s.duration,flush=True)
    for f in (1,60,139,148,156,157,180,211,220,229,300):
        sc.frame_set(f)
        print('VSE',f,'alpha',round(m.blend_alpha,3),round(n.blend_alpha,3),'scales',m.transform.scale_x,n.transform.scale_x,flush=True)
    sc.frame_set(1)
    return sc

def render_checks(sc):
    sc.render.use_overwrite=True
    for q in os.getenv('PROBE','1,34,190,220,260').split(','):
        f=int(q)
        sc.frame_set(f)
        sc.render.filepath=str(WORK/('vse_%03d.png'%f))
        bpy.ops.render.render(scene=sc.name,write_still=True)
if __name__=='__main__':
    sc=scene_edit(test=os.getenv('TEST')=='1')
    bpy.context.window.scene=sc
    render_checks(sc)

