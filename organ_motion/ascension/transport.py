"""Write the relative paths used in the D-drive delivery. Run on the final assembly in background Blender."""
import os,bpy,sys
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from timeline import *
B=bpy.data
M=Path(os.getenv('BWV_MEDIA',str(D))).resolve()
prefix='//../素材/教堂运镜版/'
test=os.getenv('BWV_MODE','final')=='prefit'
target=D/('PortableTest.blend' if test else 'BWV578_教堂运镜版.blend')
assert len(B.scenes)==6 and len(B.sounds)==1
S=next(sc for sc in B.scenes if sc.name.startswith('01'))
E=next(sc for sc in B.scenes if sc.name.startswith('02'))
assert not S.render.use_sequencer and E.render.use_sequencer
links=set()
for st in E.sequence_editor.strips:
    if st.type!='IMAGE':continue
    s=shots[int(st.name[:2])-1]
    assert len(st.elements)==s['last']-s['first']+1
    folder=Path(bpy.path.abspath(st.directory)).resolve()
    for j,el in enumerate(st.elements):
        f=s['first']+j;rel=relative(s,f)
        assert folder/el.filename==M/rel
        if not test:assert dimensions(M/rel)==(1920,1080,8,2)
        links.add(rel)
    st.directory=prefix+'frames/S%02d/'%s['i']
assert len(links)==7512
assert len([im for im in B.images if im.filepath])==5
for im in B.images:
    if not im.filepath:continue
    file=Path(bpy.path.abspath(im.filepath)).name
    assert file in {f'page-{p}.png' for p in range(1,6)}
    assert im.packed_file and im.packed_file.data==(M/'score'/file).read_bytes()
    im.filepath=prefix+'score/'+file
snd=B.sounds[0];assert snd.packed_file and snd.packed_file.data==(M/TRACK).read_bytes()
snd.filepath=prefix+TRACK
for sc in B.scenes:
    sc.frame_start=1;sc.frame_end=TOTAL;sc.frame_step=1;sc.render.use_overwrite=False
    assert sc.render.filepath.replace('\\','/').startswith('//../渲染/教堂运镜版_工作帧/')
    sc.frame_set(min(m.frame for m in sc.timeline_markers))
bpy.context.window.scene=S;S.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
bpy.context.preferences.filepaths.file_preview_type='NONE'
assert not target.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(target),relative_remap=False,compress=True)
print('PORTABLE BLEND',target,len(links),'image links, 5 packed pages, packed WAV, 6 linked scenes',flush=True)
