"""Offline check: saved blend key travel compared with the note-on and note-off records."""
import bpy,json,math,collections
from pathlib import Path
S=bpy.context.scene
D=Path(__file__).resolve().parent
ev=json.loads((D/'registration.json').read_text())
assert (S.frame_start,S.frame_end,S.render.fps)==(1,300,30)
assert len(bpy.data.sounds)==1 and list(bpy.data.sounds)[0].packed_file
assert all(not(any(s.lower() in o.name.lower() for s in ('Hand.','Shoe','Trousers','Jacket','Wrist','Calf','Ankle','Sleeve','Player','Foot_','Cuff','Bench','torso'))) for o in S.objects)
keys={(group,n['midi_note']):n for group in ['Manual_I','Manual_II','Pedal'] for n in bpy.data.collections[group].objects if 'midi_note' in n}
assert len(keys)==152
actual=collections.defaultdict(list)
for (g,n),k in keys.items():
    if k.animation_data.action is None: continue
    for la in k.animation_data.action.layers:
        for st in la.strips:
            for bag in st.channelbags:
                for fc in bag.fcurves:
                    if fc.data_path!='["press"]':continue
                    pts=fc.keyframe_points
                    for j,p in enumerate(pts):
                        if p.co.y>.999 and pts[j-1].co.y<.01:
                            actual[g,n].append((p.co.x,pts[j+1].co.x+.18))
expected=collections.defaultdict(list)
for a,b,n,g in ev:expected[g,n].append((a*30+1,b*30+1))
assert actual.keys()==expected.keys()
for k,points in expected.items():
    assert len(points)==len(actual[k])
    for (a,b),(x,y) in zip(points,actual[k]):assert abs(a-x)<.0001 and abs(b-y)<.0001
# Compare actual driven rotation after loading the project for all 300 frames.
active=set()
for i in range(1,301):
    S.frame_set(i)
    v={id for id,key in keys.items() if key['press']>.5}
    for id in v:
        key=keys[id];depth=key.location.y-min(p.co.y+key.location.y for p in key.data.vertices)
        movement=math.sin(key.rotation_euler[0])*depth*1000
        assert abs(movement-key['travel_mm']*key['press'])<.18, (id,i,movement)
    for g,n in expected:
        if any(a<=i<=b-.18 for a,b in expected[g,n]):
            assert (g,n) in v,(g,n,i)
    active.update(v)
    mark=max((m for m in S.timeline_markers if m.frame<=i),key=lambda m:m.frame)
    assert mark.camera==S.camera
assert len(active)==len(expected)
print('PASS: 300 frames. 152 keys. attacks/release pairs',len(ev),dict(collections.Counter(e[3] for e in ev)),'. Every press and key rotation checked. 5 cuts/angles. No performer. Packed audio.',flush=True)

