"""Keep the editable project portable. Relink packed pages and audio to the D-drive project."""
import bpy
from pathlib import Path
import os
D=Path(__file__).resolve().parent
S=bpy.context.scene
root=Path(os.environ["BACH_HOME"]).resolve()
target=root/'工程'/'BWV578_教堂版.blend'
assert not target.exists()
for item in [*bpy.data.sounds,*bpy.data.images]:
    if not item.filepath:continue
    name=Path(item.filepath).name
    rel=Path("脚本/教堂版")/('score' if name.endswith('.png') else '')/name
    new=root/rel
    assert new.is_file() and item.packed_file and new.read_bytes()==item.packed_file.data
    item.filepath='//../'+rel.as_posix()
S.frame_set(1)
S.render.filepath='//../渲染/教堂版帧/B_'
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active
            v.shading.color_type='MATERIAL'
            v.shading.light='STUDIO'
            v.shading.show_cavity=True
            v.shading.cavity_type='WORLD'
            v.shading.show_specular_highlight=True
            v.shading.show_shadows=True
S['分镜']='1 琴台全景 · 40 双层手键 · 112 管列仰拍 · 166 键盘斜侧 · 238 中殿全景'
S['音频']='GrandOrgue demo sampleset V1 • Lars Palo • see 音源/GrandOrgue/音源说明.txt'
S['谱源']='Bach-Gesellschaft Ausgabe, vol. 38 (1891), p. 117'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(target),relative_remap=False,compress=True)
print('Project ready',target)
