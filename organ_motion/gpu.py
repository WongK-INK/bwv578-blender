import bpy,os,time
from pathlib import Path
root=Path(__file__).resolve().parent
s=bpy.context.scene
p=bpy.context.preferences.addons['cycles'].preferences
p.compute_device_type='CUDA'
p.get_devices_for_type('CUDA')
for d in p.devices:
    d.use=(d.type=='CUDA')
print([(d.name,d.type,d.use) for d in p.devices],flush=True)
s.cycles.device='GPU'
s.cycles.samples=int(os.getenv('NS','5'))
s.cycles.max_bounces=2
s.cycles.diffuse_bounces=1
s.cycles.glossy_bounces=1
s.cycles.use_adaptive_sampling=False
s.cycles.use_denoising=True
s.cycles.denoiser='OPENIMAGEDENOISE'
s.render.use_persistent_data=True
s.render.resolution_x=int(os.getenv('WIDTH','1280'))
s.render.resolution_y=s.render.resolution_x*9//16
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.render.image_settings.compression=15
s.render.use_overwrite=True
if os.getenv('BENCH'):
    s.camera=bpy.data.objects['02_Manuals']
    s.render.filepath=str(root/'gpu_')
    s.frame_end=4
    bpy.ops.render.render(animation=True)
