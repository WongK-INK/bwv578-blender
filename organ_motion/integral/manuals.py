"""Resume full-quality Blender renders of all playable shots, including handles.
Blender 5.3, e.g. blender -b Stage.blend --python-exit-code 1 -P manuals.py
Optional environment: IDS=1,2,4 FIRST=1 LAST=7266 OUTKEYS=... SAMPLES=40
"""
import bpy,sys,os,time,struct,json
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from stage import S,B,C,shots,keys_engine,FPS,TOTAL,keymap
out=Path(os.getenv('OUTKEYS',str(D/'manuals')))
out.mkdir(parents=True,exist_ok=True)
keys_engine(int(os.getenv('SAMPLES','40')))
S.render.resolution_percentage=100
S.render.use_sequencer=False; S.render.use_overwrite=True
S.render.image_settings.file_format='PNG'; S.render.image_settings.color_depth='8'
S.render.image_settings.color_mode='RGB'; S.render.image_settings.compression=20
S.render.filepath=str(out/'K_')
S.render.use_placeholder=False
S.frame_set(1)
cameras=[m.camera for m in sorted(S.timeline_markers,key=lambda m:m.frame)]
assert len(cameras)==23 and len(keymap)==152
for marker in list(S.timeline_markers):S.timeline_markers.remove(marker)
for obj in C.objects:
    obj.animation_data_clear(); obj.hide_render=True
lenses=json.loads((D/'lens.json').read_text(encoding='utf8'))
def good(f):
    p=out/f'K_{f:04d}.png'
    if not p.is_file() or p.stat().st_size<100000:return False
    with p.open('rb') as s:
        s.seek(16)
        if struct.unpack('>IIBB',s.read(10))!=(1920,1080,8,2):return False
        s.seek(-8,2)
        return s.read(8)==b'IEND\xaeB\x60\x82'
ids=[int(i) for i in os.environ['IDS'].split(',')] if os.environ.get('IDS') else [s['i'] for s in shots if s['keys']]
first=int(os.getenv('FIRST',1));last=int(os.getenv('LAST',TOTAL))
print('Render settings',S.render.engine,S.eevee.taa_render_samples,'range',first,last,ids,flush=True)
for i in ids:
    shot=shots[i-1]
    assert shot['keys']
    a=max(first,shot['first']);b=min(last,shot['last'])
    if a>b:continue
    camera=cameras[i-1]
    assert camera.name.startswith(f'{i:02d}')
    S.camera=camera
    for f in (a,b,(a+b)//2):
        S.frame_set(f)
        assert S.camera==camera and all(obj.hide_render for obj in C.objects)
        assert abs(camera.data.lens-lenses[shot['short']+str(i)][f-shot['first']])<.0001
    print('SHOT',i,shot['short'],a,b,time.ctime(),flush=True)
    f=a
    while f<=b:
        if good(f):f+=1;continue
        end=f
        while end<b and not good(end+1):end+=1
        S.frame_start=f;S.frame_end=end;S.frame_step=1;S.frame_set(f)
        assert S.frame_start==f and S.frame_end==end and S.camera==camera
        print('RENDER',i,'frames',f,end,time.ctime(),flush=True)
        result=bpy.ops.render.render(animation=True)
        assert 'FINISHED' in result
        assert all(good(x) for x in range(f,end+1)),(i,f,end)
        f=end+1
    print('COMPLETE',i,a,b,time.ctime(),flush=True)
print('MANUALS COMPLETE',time.ctime(),flush=True)
