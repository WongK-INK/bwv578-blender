"""Cycles beauty renders of the stationary church. Process each distinct camera just once."""
from pathlib import Path
import bpy,sys,os,struct,time,shutil
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from stage import S,B,C,cycles,shots
HOME=Path(os.getenv('BWV_ROOT',str(D.parents[1])))
folder=D/'church';folder.mkdir(exist_ok=True)
cycles(int(os.environ.get('SPP','72')))
S.cycles.adaptive_threshold=.023
S.cycles.adaptive_min_samples=16
S.render.use_motion_blur=False
S.render.resolution_percentage=120
S.render.use_overwrite=True
S.render.image_settings.color_depth='16'
S.render.image_settings.compression=26
S.render.use_sequencer=False
original={'Pipes':'view_2.png','Nave':'view_3.png'}
def okay(f,w):
    if not f.exists() or f.stat().st_size<1000000:return False
    with f.open('rb') as stream:
        stream.seek(16)
        if struct.unpack('>IIB',stream.read(9))!=(w,w*9//16,16):return False
        stream.seek(-8,2)
        return stream.read(4)==b'IEND'
selected=[int(i) for i in os.getenv('IDS','7,8,3,5,11,13,15,18,20').split(',')]
for i in selected:
    row=shots[i-1];name=row['short']
    path=folder/f'{name}.png'
    S.frame_set(row['start'])
    assert not row['keys'] and not any(o.hide_render for o in C.objects)
    assert S.camera.name.startswith(f'{i:02d}') and abs(S.camera.data.lens-row['lens'])<1.e-4
    assert S.camera.data.shift_y==S.camera.data.shift_x==0
    if name in original:
        origin=HOME/'素材'/'教堂版_v2'/original[name]
        assert okay(origin,2208)
        if not path.exists():shutil.copyfile(origin,path)
        assert origin.read_bytes()==path.read_bytes()
        print('Verified original V2 camera',name,flush=True)
        continue
    if okay(path,2304):
        print('Already present',name,flush=True)
        continue
    print('Begin',i,name,S.camera.data.lens,'mm at',time.ctime(),flush=True)
    tmp=path.with_name(name+'_working.png')
    S.render.filepath=str(tmp)
    bpy.ops.render.render(write_still=True)
    assert okay(tmp,2304)
    tmp.replace(path)
    print('COMPLETE',name,path.stat().st_size,flush=True)
print('PLATES OK',len(selected),flush=True)
