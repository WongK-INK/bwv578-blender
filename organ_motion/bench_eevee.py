import bpy,os
from pathlib import Path
s=bpy.context.scene
s.render.engine='BLENDER_EEVEE'
s.eevee.taa_render_samples=8
s.render.resolution_percentage=33
s.render.image_settings.compression=15
s.render.use_overwrite=True
s.frame_end=5
s.camera=bpy.data.objects['02_Manuals']
s.render.filepath=str(Path(__file__).parent/'eevee_')
bpy.ops.render.render(animation=True)
