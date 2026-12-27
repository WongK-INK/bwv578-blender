"""Apply paths only to this Blender session. Do not save global preferences."""
import bpy
from pathlib import Path
home=Path(__file__).resolve().parents[1]
p=bpy.context.preferences.filepaths
for prop,subdir in [('temporary_directory','临时文件'),('render_cache_directory','缓存/渲染'),
                   ('texture_cache_directory','缓存/纹理'),('render_output_directory','渲染')]:
    path=home/subdir
    path.mkdir(parents=True,exist_ok=True)
    if hasattr(p,prop):
        setattr(p,prop,str(path)+'\\')
