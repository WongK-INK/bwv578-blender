import bpy,runpy
from pathlib import Path
from mathutils import Vector
R=Path(__file__).parent
s=bpy.context.scene
s.render.engine='BLENDER_EEVEE'
s.eevee.taa_render_samples=16
s.eevee.shadow_ray_count=4
s.eevee.shadow_step_count=10
s.render.resolution_percentage=30
s.render.use_overwrite=True
s.frame_end=300
s.render.fps=30
s.camera=bpy.data.objects['03_Pedals']
s.camera.location=(-.038,-.21,.68)
s.camera.rotation_euler=(Vector((0,-.286,.084))-s.camera.location).to_track_quat('-Z','Y').to_euler()
s.camera.data.lens=26
for l in bpy.data.lights:
    l.use_shadow_jitter=False
runpy.run_path(str(R/'feet.py'))['build']()
s.frame_set(146)
s.render.filepath=str(R/'shoetestB.png')
bpy.ops.render.render(write_still=True)

