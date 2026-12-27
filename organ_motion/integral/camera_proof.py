"""Non-destructive look development: one small proof per camera with the full performance in place."""
import os,sys,bpy
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from stage import shots,S,C,B,keys_engine,cycles,keymap,events,FPS
folder=D/'proofs';folder.mkdir(exist_ok=True)
prefix=os.getenv('PREFIX','test')
wanted=[int(s) for s in os.environ['TEST'].split(',')]
markers=sorted(S.timeline_markers,key=lambda m:m.frame)
cams=[m.camera for m in markers]
S.render.use_sequencer=False;S.render.use_overwrite=True
S.render.image_settings.compression=12
S.render.resolution_percentage=int(os.environ.get('PCT','45'))
S.render.image_settings.color_depth='8'
engine=os.getenv('ENGINE','E')
if engine=='C':
    cycles(int(os.getenv('NS','5')));S.render.use_motion_blur=False
else:keys_engine(int(os.getenv('NS','12')))
for idx in wanted:
    s=shots[idx-1]
    # Select a good check frame carrying at least one active note.
    funcs={'Solo':121,'Answer':471,'Tenor':915,'Manuels':1321,'Fugue':1781,'Room':2167,
           'Voice':2548,'Trill':3001,'Lower':3535,'Console':3815,'Invert':4140,'Ritorno':4663,'Cadence':4872}
    f=int(os.getenv('FRAME',str((s['start']+s['end'])//2 if not s['keys'] else round(25+(funcs[s['short']]-25)*100/70))))
    S.frame_set(f)
    assert S.camera==cams[idx-1],(idx,S.camera)
    if os.getenv('ALTER'):
        from mathutils import Vector
        import json
        q=json.loads(os.getenv('ALTER')).get(str(idx))
        if q:
            v=S.camera
            v.location=q[0]
            v.rotation_euler=(Vector(q[1])-v.location).to_track_quat('-Z','Y').to_euler()
            v.data.animation_data_clear()
            v.data.lens=q[2]
            v.data.dof.use_dof=bool(q[3])
            if q[3]:
                v.data.dof.aperture_fstop=q[3];v.data.dof.aperture_blades=9
                v.data.dof.focus_distance=(Vector(q[1])-v.location).length+q[4]
    print('PROOF',idx,f,s['short'],round(S.camera.data.lens,3),[k.name for k in keymap.values() if k.get('press',0)>.95],flush=True)
    S.render.filepath=str(folder/f'{prefix}_{idx:02d}.png')
    bpy.ops.render.render(write_still=True)

