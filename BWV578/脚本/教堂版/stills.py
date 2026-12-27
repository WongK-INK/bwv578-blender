import bpy,os
from pathlib import Path
D=Path(__file__).resolve().parent
S=bpy.context.scene
S.render.resolution_percentage=int(os.getenv('PCT','80'))
S.eevee.taa_render_samples=12
S.render.use_sequencer=False
S.render.use_overwrite=True
for f in [int(v) for v in os.getenv('CHECK','1,53,107,153,215,270').split(',')]:
    S.frame_set(f)
    S.render.filepath=str(D/('proof%03d.png'%f))
    print(f,S.camera.name,flush=True)
    bpy.ops.render.render(write_still=True)
