"""Render selected takes from the edited Blender file, including the overlap handles.
Background Blender invocation. Set IDS to comma-separated shot numbers.
The output goes to a separate D-drive folder. Original image sequences are left in place.
Optional PROOF=0,0.5,1 makes test frames. Optional FIRST and LAST limit a render to a frame range.
"""
import bpy,sys,os,math,shutil
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from timeline import *
from cameras import B
items=[int(i) for i in os.environ['IDS'].split(',')]
test=os.getenv('PROOF')
tag=os.getenv('TAG','recast')
base=Path(os.environ.get('OUTPUT',str(D/('proof' if test else 'takes')))).resolve()
media=Path(os.environ.get('BWV_MEDIA',str(D))).resolve()
assert base!=media/'frames'
views={sc['制作区域']:sc for sc in B.scenes if '制作区域' in sc}
assert len(views)==4
first=int(os.getenv('FIRST',1));last=int(os.getenv('LAST',TOTAL))
if os.getenv('RAY_TEST'):
    from exterior_view import test as check_occlusion
    check_occlusion(B.collections['Vespers • 暮色广场'])
for i in items:
    s=shots[i-1];assert i==s['i']
    sc=views[area(s)];bpy.context.window.scene=sc
    r=sc.render
    for m in list(sc.timeline_markers):sc.timeline_markers.remove(m)
    camera=next(ob for ob in B.collections['Cameras'].objects if ob.name.startswith('%02d  |'%i))
    sc.camera=camera;r.use_sequencer=False
    if test:
        span=[round(s['first']+float(t)*(s['last']-s['first'])) for t in test.split(',')]
        r.resolution_percentage=int(os.getenv('PCT','50'))
        if os.getenv('NS'):sc.eevee.taa_render_samples=int(os.environ['NS'])
    else:
        span=range(max(first,s['first']),min(last,s['last'])+1)
        if not span:continue
        assert r.resolution_percentage==100
    print('SCENE',sc.name,'SHOT',i,sc.eevee.taa_render_samples,'samples',span[0],span[-1],flush=True)
    r.use_overwrite=False;sc.frame_step=1
    if test:
        for f in span:
            sc.frame_set(f)
            p=base/('%s_%02d_%04d.png'%(tag,i,f))
            p.parent.mkdir(exist_ok=True,parents=True)
            assert not p.exists(),p
            r.filepath=str(p)
            assert 'FINISHED' in bpy.ops.render.render(write_still=True,scene=sc.name)
            assert p.exists()
    else:
        dst=base/('S%02d'%i)
        dst.mkdir(parents=True,exist_ok=True)
        assert shutil.disk_usage(dst).free>4.8e9
        for f in span:assert not (base/fn(s,f)).exists(),f
        sc.frame_end=span[-1];sc.frame_start=span[0];sc.frame_end=span[-1];sc.frame_set(span[0])
        r.filepath=str(dst)+os.sep
        assert 'FINISHED' in bpy.ops.render.render(animation=True,scene=sc.name)
        for f in span:assert dimensions(base/fn(s,f))==(1920,1080,8,2)
print('SELECTED TAKES READY',items,base,flush=True)
