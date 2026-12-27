import os,bpy
from pathlib import Path
D=Path(__file__).resolve().parent
S=bpy.context.scene
S.render.use_sequencer=False
S.render.use_persistent_data=True
S.eevee.taa_render_samples=int(os.getenv('NS','16'))
S.eevee.shadow_ray_count=3
S.eevee.shadow_step_count=8
S.render.use_overwrite=False
S.render.image_settings.file_format='PNG'
S.render.image_settings.compression=12
S.render.filepath=str(D/os.getenv('FRAME_FOLDER','church_frames')/'B_')
S.frame_start=int(os.getenv('START','1'));S.frame_end=int(os.getenv('END','300'))
print('START',S.render.filepath,flush=True)
bpy.ops.render.render(animation=True)

