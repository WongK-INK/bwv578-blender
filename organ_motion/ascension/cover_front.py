"""Render a centered still from the film's console scene. The saved .blend is never modified."""
from pathlib import Path
import bpy, math, os
from mathutils import Vector
D=Path(__file__).resolve().parent
sc=next(s for s in bpy.data.scenes if s.name.startswith('03  |'))
bpy.context.window.scene=sc
for m in list(sc.timeline_markers):sc.timeline_markers.remove(m)
c=bpy.data.cameras.new('Cover · frontal')
cam=bpy.data.objects.new('Cover · frontal',c)
sc.collection.objects.link(cam)
sc.camera=cam
c.sensor_width=36
c.clip_start=.02;c.clip_end=12.
c.dof.use_dof=False
r=sc.render
r.use_motion_blur=False
r.use_sequencer=False
r.use_compositing=True
r.resolution_percentage=100
proof=os.getenv('COVER','proof')=='proof'
r.resolution_x=960 if proof else 3840
r.resolution_y=540 if proof else 2160
sc.eevee.taa_render_samples=10 if proof else int(os.getenv('COVER_SAMPLES','64'))
sc.eevee.shadow_pool_size='1536' if proof else '2048'
if not proof:
    for obj in sc.objects:
        if obj.type!='LIGHT' or not obj.data.use_shadow:continue
        # Fine shadows on the moving surfaces, broader penumbrae on the woodwork.
        if obj.name.startswith(('Pedal_fill','脚键')):limit=.00084
        elif obj.name.startswith(('Score lamp','琴灯','Stopboard','Stripbox')):limit=.00117
        elif obj.name.startswith(('侧柜','琴凳','正面反光')):limit=.00177
        else:limit=.0021
        obj.data.shadow_maximum_resolution=limit
r.image_settings.file_format='JPEG'
r.image_settings.color_mode='RGB'
r.image_settings.quality=int(os.getenv('PHOTO_Q','96'))
r.use_overwrite=False
r.use_file_extension=True
r.use_stamp=False
r.use_border=False
folder=D/'proof' if proof else D
plans={
    'A':(2.88,1.166,.574,29.,.0,1),
    'B':(3.14,1.265,.933,31.,-.128,1),
    'C':(3.68,1.27,1.27,35.5,-.194,1),
    'D':(3.18,1.305,.659,30.7,-.046,6943)}
for name in (plans if proof else [os.environ['COVER']]):
    y,h,z,lens,shift,frame=plans[name]
    sc.frame_set(frame)
    assert sc.camera==cam
    cam.location=(0,-y,h)
    cam.rotation_euler=(Vector((0,-.127,z))-cam.location).to_track_quat('-Z','Y').to_euler()
    c.shift_y=shift;c.lens=lens
    path=folder/(('BWV_cover_test_'+name+'.jpg') if proof else os.getenv('COVER_NAME','BWV578_管风琴正面封面.jpg'))
    assert not path.exists()
    r.filepath=str(path)
    print('COVER',name,frame,cam.location,c.lens,c.shift_y,sc.view_settings.exposure,flush=True)
    assert 'FINISHED' in bpy.ops.render.render(write_still=True,scene=sc.name)
    print('SAVED',path,path.stat().st_size,flush=True)
