"""Render point-of-view animation with shutter handles, preserving complete takes on resume.
Blender background: open original Stage.blend, --python-exit-code 1 -P record.py.
SCENE=console/hall/square, IDS=comma-separated shots, NS=EEVEE samples, PCT=resolution percentage.
"""
import os,bpy,sys,struct,time,shutil,math
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from cameras import *
from time import ctime
from mathutils import Vector
kind=os.getenv('SCENE','console')
pct=int(os.getenv('PCT',100))
ns=int(os.getenv('NS',44 if kind=='console' else 40))
base=D/os.getenv('OUTPUT','frames')
start=int(os.getenv('FIRST',1));end=int(os.getenv('LAST',TOTAL))
assert pct==100 or base.name!='frames'
def okay(path):
    if not path.is_file() or path.stat().st_size<21000*(pct/100)**2:return False
    with path.open('rb') as f:
        f.seek(16)
        if struct.unpack('>IIBB',f.read(10))!=(1920*pct//100,1080*pct//100,8,2):return False
        f.seek(-8,2)
        return f.read(8)==b'IEND\xaeB\x60\x82'
def jobs(s):
    a=max(start,s['first']);b=min(end,s['last'])
    if a>b:return
    f=a
    while f<=b:
        if (D/('pause_'+kind)).exists():raise SystemExit('pause requested')
        if okay(base/fn(s,f)):f+=1;continue
        last=f
        while last<b and not okay(base/fn(s,last+1)):last+=1
        yield f,last
        f=last+1
clear()
config(kind)
settings(pct,ns,kind)
cameras={s['i']:install(s,False) for s in SHOTS if area(s)==kind}
ids=[int(q) for q in os.getenv('IDS').split(',')] if os.getenv('IDS') else list(cameras)
print('SHOT LIST',kind,ids,ns,pct,ctime(),flush=True)
for i in ids:
    shot=SHOTS[i-1]
    assert area(shot)==kind
    cam=cameras[i]
    S.camera=cam
    for f,last in jobs(shot):
        assert shutil.disk_usage(D).free>4.8e9
        out=base/('S%02d'%i)
        out.mkdir(parents=True,exist_ok=True)
        S.render.filepath=str(out) + os.sep
        S.frame_end=last;S.frame_start=f;S.frame_end=last;S.frame_step=1
        for test in [last,(f+last)//2,f]:
            S.frame_set(test)
            pos,at,lens,focus=pose(shot,test)
            assert S.camera==cam and (cam.location-Vector(pos)).length<.018,(i,test,cam.location,pos)
        print('RECORD',i,shot['name'],f,last,ctime(),flush=True)
        assert S.frame_start==f and S.frame_end==last and S.camera==cam
        assert 'FINISHED' in bpy.ops.render.render(animation=True)
        assert all(okay(base/fn(shot,j)) for j in range(f,last+1)),(i,f,last)
    print('FINISHED SHOT',i,shot['name'],ctime(),flush=True)
print('RECORDING COMPLETE',kind,ctime(),flush=True)
