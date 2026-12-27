"""Render the Blender Video Sequencer at 1920 x 1080.
The default cache stores every church frame and dissolve. Opaque manual shots
are already final RGB PNGs, so encode.py takes those directly from the source.
Use ONLY=all for a contiguous edit after changing any settings in the Blender editor.
"""
from pathlib import Path
import os,sys,bpy,math,itertools
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from timeline import shots,TOTAL,raw_frame,relative,active,dimensions,width,track
M=Path(os.getenv('BWV_MEDIA',str(D)))
probe=os.getenv('PROBE')
trial=os.getenv('BWV_MODE')=='trial'
only=os.getenv('ONLY','composite')
assert only in ('composite','all','church','blend','keys')
if trial:assert probe
out=D/os.getenv('COMPOSED','tests' if probe else 'conform')
out.mkdir(parents=True,exist_ok=True)
sc=next(sc for sc in bpy.data.scenes if sc.name.startswith('02'))
bpy.context.window.scene=sc
r=sc.render
r.use_sequencer=True;r.use_compositing=False;r.use_overwrite=True
r.threads_mode='FIXED';r.threads=int(os.getenv('VSE_THREADS','6'))
r.resolution_percentage=100;r.use_placeholder=False
r.filepath=str(out/'B_')
def framepath(f):
    return out/('B_%04d.png'%f)
def complete(f):
    p=framepath(f)
    if not p.is_file():return False
    try:return dimensions(p)==(1920,1080,8,2)
    except (AssertionError,OSError,ValueError):return False
def kind(f):
    if raw_frame(f):return 'keys'
    if len(active(f))>1:return 'blend'
    return 'church'
def validate(f):
    if trial:return
    for s in active(f):
        p=M/relative(s,f)
        w=width(s)
        assert dimensions(p)==(w,w*9//16,8 if s['keys'] else 16,2),p
if probe:
    for num in probe.split(','):
        frame=int(num);assert 1<=frame<=TOTAL
        validate(frame)
        sc.frame_set(frame);sc.render.filepath=str(framepath(frame))
        print('CHECK',frame,kind(frame),flush=True)
        bpy.ops.render.render(write_still=True,scene=sc.name)
        assert complete(frame)
else:
    first=int(os.getenv('FIRST','1'));last=int(os.getenv('LAST',str(TOTAL)))
    frames=[f for f in range(first,last+1) if
            (only=='all' or only=='composite' and not raw_frame(f) or only==kind(f))
            and (os.getenv('REPLACE')=='yes' or not complete(f))]
    assert 1<=first<=last<=TOTAL
    for f in frames:validate(f)
    print('CONFORM',len(frames),'frames',only,'in',out,flush=True)
    for _,pairs in itertools.groupby(enumerate(frames),key=lambda pair:pair[1]-pair[0]):
        span=[f for j,f in pairs]
        a=span[0];b=span[-1]
        sc.frame_start=a;sc.frame_end=b;sc.frame_step=1;sc.frame_set(a)
        print('SECTION',a,b,flush=True)
        result=bpy.ops.render.render(animation=True,scene=sc.name)
        assert 'FINISHED' in result
        assert all(complete(f) for f in span)
print('CONFORM COMPLETE',flush=True)
