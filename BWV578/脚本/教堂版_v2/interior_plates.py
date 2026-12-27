"""Render the widest gate of the two fixed-position cathedral cameras. No independent object motion here.
The delivery sequence uses the exact angle of view evaluated on every frame, with extra resolution for overscan."""
from pathlib import Path
import bpy,runpy,os,json
D=Path(__file__).resolve().parent
A=runpy.run_path(str(D/'set_stage.py'))
S=bpy.context.scene
if 'Maestoso' not in S.name:A['stage']()
A['cycles'](int(os.getenv('SPP','40')))
first,second=A['CUT1'],A['CUT2']
S.render.use_motion_blur=False
S.render.resolution_percentage=115
S.render.use_overwrite=True
S.render.image_settings.color_depth='16'
S.render.image_settings.compression=19
S.render.use_sequencer=False
cams=[m.camera for m in sorted(S.timeline_markers,key=lambda m:m.frame)]
traces=[]
for f in range(1,301):
    S.frame_set(f)
    traces.append([round(float(c.data.lens),8) for c in cams])
(D/'lens.json').write_text(json.dumps(traces,indent=1))
for idx,f in enumerate([first,second],2):
    if str(idx) not in os.getenv('PLATES','23'):continue
    S.frame_set(f)
    S.render.filepath=str(D/f'view_{idx}.png')
    assert S.camera==cams[idx-1] and S.camera.data.shift_y==0
    print('Begin',S.camera.name, S.camera.data.lens,S.render.filepath,flush=True)
    bpy.ops.render.render(write_still=True)
    print('Saved overscan',idx,flush=True)

