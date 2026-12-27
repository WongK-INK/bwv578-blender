from pathlib import Path
import bpy,runpy,os
from math import sin,cos,pi,exp
from mathutils import Vector as V
import numpy as np
D=Path(__file__).resolve().parent
def src(name):return runpy.run_path(str(D/(name+'.py')))
S=bpy.context.scene
S.render.fps=30
S.frame_start=1;S.frame_end=300
S.render.engine='BLENDER_EEVEE'
S.eevee.taa_render_samples=16
S.eevee.shadow_ray_count=4
S.eevee.shadow_step_count=10
S.render.resolution_percentage=100
S.render.resolution_x=1280
S.render.resolution_y=720
S.render.image_settings.compression=15
S.render.use_overwrite=True
S.render.use_file_extension=True
for l in bpy.data.lights:l.use_shadow_jitter=False
S.render.filepath='//../渲染/预览帧/perform_'
src('fine_console')['build']()
st=src('scoreplan')
h=src('hands')
smooth=h['sm']
def stroke(f,a,b):
    return smooth((f-a+1.23)/1.23)*smooth((b+.65-f)/1.25)
def map_pose(side):
    sgn=(-1 if side=='L' else 1)
    group='Manual_I' if sgn<0 else 'Manual_II'
    front=-108 if sgn<0 else 11
    level=800 if sgn<0 else 870
    notes=st['notes'][side]
    keys={n:bpy.data.objects[f'{group}_{n:03}'] for a,b,n,i in notes}
    x={n:k.location.x*1e3 for n,k in keys.items()}
    accidental={n:k['accidental'] for n,k in keys.items()}
    for n,k in keys.items():
        for i in range(1,301):
            k['press']=max(stroke(i,a,b) for a,b,m,j in notes if n==m)
            k.keyframe_insert(data_path='["press"]',frame=i)
    if side=='L':
        path=[(-6,-53),(0,-52),(4,-48),(6,-53),(8,-77),(10,-84),(12,-62),(14,-34),(17,-14),(21,-14),(24,-8),(27,4),(29,2),(32,-11),(35,-22),(39,-19),(43,-22),(46,-21),(48,-27),(51,-31),(55,-25),(57,-22),(62,-30),(67,-26)]
    else:
        path=[(-5,89),(0,90),(2,107),(4,118),(6,143),(8,176),(10,182),(12,162),(13,153),(15,120),(17,115),(20,170),(22,173),(24,178),(27,184),(30,196),(33,202),(40,205),(49,202),(54,201),(60,204),(67,198)]
    out=[]
    for f in range(1,301):
        t=(f-4)/4.5
        u=next(j for j in range(1,len(path)) if t<=path[j][0])
        t0,x0=path[u-1];t1,x1=path[u]
        wx=x0+(x1-x0)*smooth((t-t0)/(t1-t0))
        # The wrist leads shifts and floats higher when preparing to play raised notes.
        blk=max([exp(-((f-.54*a-.46*b)/6.0)**2) for a,b,n,j in notes if accidental[n]]+[0])
        arch=4*blk+1.6*cos(t*pi*.5)+2.2*sin(t*.36+sgn)+7*smooth((f-290)/10)
        w=V((wx,front-122+13*blk+2.1*sin(.52*t),level+41+arch))
        tips=[];eng=[]
        for j in range(5):
            dx=[-72,-39,-6,25,54][j]
            tx=wx+sgn*dx
            ty=front+[1,49,58,48,30][j]+2.8*blk
            rad=[6.85,5.83,5.83,5.47,4.85][j]
            tz=level+rad+[12,16,17,16,11][j]+arch+1.5*sin(2.25*t+j)
            active=[(max(a-f,0,f-b),a,b,n) for a,b,n,k in notes if k==j]
            dist=1000
            if active:
                dist,a,b,n=min(active)
                q=1-smooth((dist-.96)/4.9)
                black=accidental[n]
                depth=(61 if black else [10,35,39,34,18][j])
                if black and j in (0,4):depth=59
                tx=tx*(1-q)+q*x[n]
                ty=ty*(1-q)+q*(front+depth)
                p=stroke(f,a,b)
                travel=8*(145-depth)/(93 if black else 145)
                down=level+rad+(12 if black else 0)-p*travel
                aid=1-smooth((dist-.05)/2.75)
                tz=(1-aid)*tz+aid*down
                if black:
                    tz=max(tz,level+rad+12-travel*p+5*(1-aid))
            tips.append([tx,ty,tz])
            eng.append(1-smooth((dist-.01)/2.85))
        # Preserve anatomical order and open webs around an active finger.
        for k in range(6):
            for j in range(4):
                a,b=tips[j],tips[j+1]
                near=20.8 if j==0 else 18.7
                need=max(9.,near-abs(a[1]-b[1])*.32)
                gap=(b[0]-a[0])*sgn
                if gap<need:
                    bias=(1-eng[j]+.0001)/(2-eng[j]-eng[j+1]+.0002)
                    a[0]-=sgn*(need-gap)*bias
                    b[0]+=sgn*(need-gap)*(1-bias)
        out.append((w,tips))
    return out
plan={s:map_pose(s) for s in ['L','R']}
src('anatomy')['build'](plan)
src('feet')['build']()
if (D/'seated.py').exists() and not os.getenv('SKIPSEAT'):src('seated')['build']()
src('interior')['build']()
def shot(name,poses,lens):
    cam=bpy.data.cameras.new(name)
    cam.lens=lens;cam.clip_start=.008;cam.clip_end=45
    cam.passepartout_alpha=1.
    o=bpy.data.objects.new(name,cam)
    bpy.data.collections['Cameras'].objects.link(o)
    for fr,pt,look in poses:
        o.location=pt
        o.rotation_euler=(V(look)-o.location).to_track_quat('-Z','Y').to_euler()
        for k in ['location','rotation_euler']:o.keyframe_insert(data_path=k,frame=fr)
    return o
cams=[]
cams.append((1,shot('I  •  Manuals',[(1,(.046,-.132,1.719),(.046,-.048,.845)),(95,(.073,-.13,1.688),(.073,-.049,.845))],49)))
cams.append((95,shot('II  •  At the console',[(95,(2.03,-1.075,.952),(.025,-.225,.519)),(201,(1.995,-1.367,1.026),(.025,-.242,.525))],40)))
cams.append((201,shot('III  •  Trill',[(201,(.212,-.32,1.443),(.07,-.034,.858)),(265,(.136,-.303,1.47),(.06,-.038,.859))],50)))
if (D/'cathedral.py').exists() and not os.getenv('SKIPCHURCH'):
    cams.append((251,src('cathedral')['build']()))
src('cinema')['illuminate']()
for f,o in cams:
    m=S.timeline_markers.new(o.name,frame=f);m.camera=o
S.camera=cams[0][1]
for layer in bpy.data.collections:
    if layer.name=='Cathedral':
        for o in layer.objects:
            if o.type!='CAMERA':
                o.hide_render=True
                o.keyframe_insert(data_path='hide_render',frame=1)
                o.hide_render=False
                o.keyframe_insert(data_path='hide_render',frame=251)
S.frame_set(1)
S.sync_mode='FRAME_DROP'
if (D/'BWV578.wav').exists():
    editor=S.sequence_editor_create()
    audio=editor.strips.new_sound('Bach | GrandOrgue • Demo V1',str(D/'BWV578.wav'),1,1)
    audio.sound.pack()
    S.render.use_sequencer=False
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_camera_zoom=6
            area.spaces.active.camera=S.camera
bpy.context.preferences.filepaths.save_version=0
target=D/os.getenv('SAVE','motion.blend')
bpy.ops.wm.save_as_mainfile(filepath=str(target),relative_remap=False,compress=True)
print('Saved',target,flush=True)
if os.getenv('CHECK'):
    exec((D/'stills.py').read_text(encoding='utf-8'))

