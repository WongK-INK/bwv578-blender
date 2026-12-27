"""Serialize portable references against the 工程 / 素材 folders of the delivered project."""
from pathlib import Path
import os,sys,bpy
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from timeline import shots,TRACK,relative,TOTAL
B=bpy.data
prefix='//../素材/教堂完整版/'
target=D/'BWV578_教堂完整版.blend'
assert len(B.scenes)==2
S=next(s for s in B.scenes if s.name.startswith('01'))
E=next(s for s in B.scenes if s.name.startswith('02'))
assert S.render.use_sequencer==False and E.render.use_sequencer
links=0
for st in E.sequence_editor.strips:
    if st.type!='IMAGE':continue
    s=shots[int(st.name[:2])-1]
    for index,item in enumerate(st.elements):
        assert item.filename==Path(relative(s,s['first']+index)).name
        links+=1
    st.directory=prefix+('manuals/' if s['keys'] else 'church/')
assert links==4787
for im in B.images:
    if not im.filepath:continue
    assert im.packed_file
    file=Path(bpy.path.abspath(im.filepath)).name
    assert file in {f'page-{p}.png' for p in range(1,6)},(file,im.filepath)
    assert im.packed_file.data==(D/'score'/file).read_bytes()
    im.filepath=prefix+'score/'+file
for snd in B.sounds:
    assert snd.packed_file and snd.packed_file.data==(D/TRACK).read_bytes()
    snd.filepath=prefix+TRACK
for scene in (S,E):
    scene.frame_start=1;scene.frame_end=TOTAL
    scene.frame_set(1)
    scene.render.use_overwrite=False
    assert scene.render.filepath.replace('\\','/').startswith('//../渲染/')
bpy.context.window.scene=S;S.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
assert not target.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(target),relative_remap=False,compress=True)
print('PORTABLE PROJECT',target,links,'links, 5 packed pages, soundtrack packed.',flush=True)
