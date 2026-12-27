import os,bpy
from pathlib import Path
D=Path(__file__).resolve().parent
sc=next(s for s in bpy.data.scenes if s.name.startswith('02'))
bpy.context.window.scene=sc
sc.render.filepath=str(D/os.getenv('FOLDER','complete')/'B_')
sc.render.use_sequencer=True
sc.render.use_compositing=False
sc.render.use_overwrite=False
sc.frame_start=int(os.getenv('FIRST','1'));sc.frame_end=int(os.getenv('LAST','300'))
sc.frame_set(sc.frame_start)
if os.getenv('PROBE'):
    for f in os.getenv('PROBE').split(','):
        sc.frame_set(int(f))
        sc.render.filepath=str(D/('ref_%03d.png'%int(f)))
        sc.render.use_overwrite=True
        bpy.ops.render.render(write_still=True,scene=sc.name)
else:
    bpy.ops.render.render(animation=True,scene=sc.name)
print('Finished compositing',flush=True)

