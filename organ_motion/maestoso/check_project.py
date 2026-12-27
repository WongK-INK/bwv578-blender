"""Run on the staged project, and again after relinking the D drive package."""
import os,bpy,json,math,collections
from pathlib import Path
D=Path(__file__).resolve().parent
S=bpy.context.scene
B=bpy.data
assert len(B.scenes)==2 and S.name.startswith('01'),S.name
E=next(s for s in B.scenes if s.name.startswith('02'))
assert len(B.collections['Cameras'].objects)==3
cam0,cam1,cam2=[m.camera for m in sorted(S.timeline_markers,key=lambda k:k.frame)]
keymap={(group,k['midi_note']):k for group in ('Manual_I','Manual_II','Pedal') for k in B.collections[group].objects if 'midi_note' in k}
assert len(keymap)==152
assert all(not any(w in o.name.casefold() for w in ['wrist','ankle','trousers','player','foot_','body','hand.','shoe','bench','cuff','torso','calf','jacket','sleeve']) for o in S.objects)
root=Path(os.getenv('BWV_MEDIA',str(D))).resolve()
def local(name):
    p=Path(bpy.path.abspath(name)).resolve()
    assert p.is_relative_to(root) and p.is_file(),(name,p,root)
    return p
for sound in B.sounds:
    assert sound.packed_file and sound.packed_file.data==local(sound.filepath).read_bytes()
for im in B.images:
    if im.filepath:assert im.packed_file and im.packed_file.data==local(im.filepath).read_bytes()
for sc in (S,E):
    assert sc.frame_start==1 and sc.frame_end==300 and sc.render.fps==30 and sc.render.fps_base==1
    assert (sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage)==(1920,1080,100)
    audio=[a for a in sc.sequence_editor.strips if a.type=='SOUND']
    assert sc.use_audio and len(audio)==1 and not audio[0].mute and audio[0].left_handle==1 and audio[0].right_handle==301
    assert audio[0].sound.packed_file.data==(root/'BWV578_v2.wav').read_bytes()
    if os.getenv('FINAL'):
        assert Path(bpy.path.abspath(sc.render.filepath)).resolve().is_relative_to(Path(bpy.data.filepath).resolve().parents[1]/'渲染')
rows=sorted((st for st in E.sequence_editor.strips if st.type=='IMAGE'),key=lambda st:st.channel)
assert [(s.left_handle,s.right_handle) for s in rows]==[(1,157),(139,220),(220,301)]
assert [len(st.elements) for st in rows]==[156,1,1]
for st in rows:
    for item in st.elements:
        path=local(str(Path(bpy.path.abspath(st.directory))/item.filename))
        assert path.stat().st_size>100000
events=json.loads((D/'registration.json').read_text())
expected=collections.defaultdict(list)
for a,b,n,g in events:expected[g,n].append((a*30+1,b*30+1))
real=collections.defaultdict(list)
for k,key in keymap.items():
    if not key.animation_data.action:continue
    for layer in key.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    if curve.data_path!='["press"]':continue
                    ps=curve.keyframe_points
                    for i,p in enumerate(ps):
                        if p.co.y>.999 and ps[i-1].co.y<.01:
                            real[k].append((p.co.x,ps[i+1].co.x+.18))
assert expected.keys()==real.keys()
for k in expected:
    assert len(expected[k])==len(real[k])
    for (a,b),(x,y) in zip(expected[k],real[k]):assert abs(x-a)<.0001 and abs(y-b)<.0001
orient={ob.name:ob.matrix_world.copy() for ob in (cam0,cam1,cam2)}
lens=json.loads((root/'lens.json').read_text())
travel={k:-min(v.co.y for v in key.data.vertices) for k,key in keymap.items()}
for f in range(1,301):
    S.frame_set(f)
    cam=cam0 if f<148 else cam1 if f<220 else cam2
    assert cam==S.camera
    assert cam.matrix_world==orient[cam.name]
    assert all(abs(c.data.lens-l)<.00002 for c,l in zip((cam0,cam1,cam2),lens[f-1]))
    for k,key in keymap.items():
        assert abs(math.sin(key.rotation_euler.x)*travel[k]*1000-key.get('press')*key['travel_mm'])<.18,(f,k)
        if any(a<=f<=b-.18 for a,b in expected.get(k,())):assert key['press']>.96
        if not any(a-1.08<=f<=b+.81 for a,b in expected.get(k,())):assert key['press']<.005
bpy.context.window.scene=E
for f in range(1,301):
    E.frame_set(f)
    if 139<=f<220:
        a=.5*(1-math.cos(math.pi*min(18,f-139)/18.))
        assert abs(rows[1].blend_alpha-a)<.0001
    if f>=139:
        i=1 if f<220 else 2
        st=rows[i]
        ref=lens[f-1][i]/lens[147 if i==1 else 219][i]/1.15
        assert abs(st.transform.scale_x-ref)<.0001 and abs(st.transform.scale_y-ref)<.0001
print('PASS | rotation lock on 3 cameras, 300 frames of travel and lens/opacity curves, all 159 onsets and releases, sound packed and all 158 media references verified.',flush=True)

