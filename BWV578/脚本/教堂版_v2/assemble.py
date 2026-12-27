"""Build the editable animation and the matching edit. Run in Blender on a copy of BWV578_教堂版.blend."""
import os,bpy,runpy,json
from pathlib import Path
D=Path(__file__).resolve().parent
MEDIA=Path(os.getenv('BWV_MEDIA',str(D)))
A=runpy.run_path(str(D/'set_stage.py'))
E=runpy.run_path(str(D/'edit_suite.py'))
B=bpy.data
S=bpy.context.scene
A['stage']()
S.name='01  |  Maestoso · 三维场景'
S.frame_set(1)
S.sequence_editor_clear()
for a in list(B.sounds):
    if not a.users:B.sounds.remove(a)
R=S.render
A['cycles'](32)
R.resolution_percentage=100
R.filepath='//../渲染/教堂版_v2_模型帧/B_'
S.sync_mode='FRAME_DROP'
R.use_sequencer=False
R.use_motion_blur=True;R.motion_blur_shutter=.28
R.motion_blur_position='CENTER'
sound=E['new_music'](S,MEDIA/'BWV578_v2.wav','BWV 578 | 159 次起音')
S['stops']='Pedal 32′, 16′, 8′ | Mans. 16′, 8′, 4′, 2′ | GrandOrgue, octave transpositions and room response'
S['音频']='GrandOrgue Demo v1. Lars Palo • CC BY-SA 2.5 SE • 自编配器与混响，详见音源说明'
S['分镜']='1 双层键盘 · 148 银管仰拍 · 220 中殿正面，镜头朝向固定，默认使用场景 02 查看剪辑过渡'
S['工作流']='01 提供可编辑三维场景与乐谱同步，02 提供使用分镜素材的剪辑、叠化及同步音轨'
edit=E['scene_edit']()
edit['说明']='第 139 至 157 帧从键盘叠化至银管。第 220 帧切教堂全景。音轨用同一份 GrandOrgue 混音。'
mix=next(s for s in edit.sequence_editor.strips if s.type=='SOUND')
if mix.sound!=sound.sound:
    old=mix.sound
    try:
        mix.sound=sound.sound
        if old.users==0:B.sounds.remove(old)
    except (AttributeError,TypeError):pass
for scene in [S,edit]:
    scene.frame_set(1)
    scene.render.use_overwrite=False
for screen in B.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.camera=S.camera
            space.region_3d.view_perspective='CAMERA'
            space.overlay.show_overlays=False
            space.shading.type='SOLID'
            space.shading.color_type='MATERIAL'
# Pack every non-sequence dependency; keep the frame strips as lossless media on the D drive.
for image in B.images:
    if image.filepath:
        assert image.packed_file
        image.filepath=str(MEDIA/'score'/Path(image.filepath).name)
        assert Path(image.filepath).read_bytes()==image.packed_file.data
for snd in B.sounds:
    assert snd.packed_file and snd.packed_file.data==(MEDIA/'BWV578_v2.wav').read_bytes()
    snd.filepath=str(MEDIA/'BWV578_v2.wav')
bpy.context.window.scene=S
S.frame_set(1)
assert S.camera.name.startswith('I ')
bpy.context.preferences.filepaths.save_version=0
target=D/os.environ.get('OUTBLEND','Maestoso.blend')
assert not target.exists(),target
bpy.ops.wm.save_as_mainfile(filepath=str(target),relative_remap=False,compress=True)
print('Saved editable 3D and conform',target,flush=True)

