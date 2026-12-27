"""Relink the file to the final assets by paths relative to the Blender file itself."""
import bpy,os
from pathlib import Path
D=Path(__file__).resolve().parent
B=bpy.data
dest='//../素材/教堂版_v2/'
for sc in B.scenes:
    if not sc.sequence_editor: continue
    for strip in sc.sequence_editor.strips:
        if strip.type!='IMAGE':continue
        is_keys=len(strip.elements)>1
        strip.directory=dest+('manuels/' if is_keys else '')
for image in B.images:
    if image.filepath:
        assert image.packed_file
        image.filepath=dest+'score/'+Path(image.filepath).name
for sound in B.sounds:
    assert sound.packed_file
    sound.filepath=dest+'BWV578_v2.wav'
bpy.context.window.scene=next(s for s in B.scenes if s.name.startswith('01'))
bpy.context.scene.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
dest=D/'BWV578_教堂版_v2.blend'
assert not dest.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(dest),relative_remap=False,compress=True)
print('Portable',dest,flush=True)
