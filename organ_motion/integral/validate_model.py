"""Physical action QA over every frame of the Blender performance, including holds outside edit clips."""
import bpy,sys,os,math,collections,json,bisect
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from stage import B,S,C,shots,events,keymap,curves,FPS,TOTAL,DURATION,read,write
from music import time
def check_model():
    assert S.name.startswith('01')
    assert S.frame_start==1 and S.frame_end==TOTAL and S.render.fps==FPS and S.render.fps_base==1.
    assert len(B.collections['Cameras'].objects)==len(shots)
    assert len(keymap)==152
    assert all(not any(w in o.name.casefold() for w in ['wrist','ankle','trousers','player','foot_','body','hand.','shoe','bench','cuff','torso','calf','jacket','sleeve']) for o in S.objects)
    table=read('lens.json')
    inputs=collections.defaultdict(list)
    for a,b,n,g in events:inputs[g,n].append((a*FPS+1,b*FPS+1))
    measured=collections.defaultdict(list)
    precision=0.;straight={}
    for k,key in keymap.items():
        assert len(key.animation_data.drivers)==1
        assert len(inputs.get(k,()))==key.get('event_count'),k
        for fc in curves(key):
            assert fc.data_path=='["press"]'
            ps=fc.keyframe_points
            assert all(p.interpolation=='LINEAR' for p in ps)
            assert len(ps)==key.get('event_count')*4+2
            for i,p in enumerate(ps):
                if p.co.y>.999 and ps[i-1].co.y<.01:
                    measured[k].append((p.co.x,ps[i+1].co.x+.18))
                    assert abs(ps[i+2].co.y)<1.e-5 and abs(ps[i+1].co.y-1.)<1.e-5
                    assert ps[i+2].co.x>ps[i+1].co.x
    assert set(inputs)==set(measured)
    for k,r in inputs.items():
        assert len(r)==len(measured[k])
        for (a,b),(x,y) in zip(r,measured[k]):precision=max(precision,max(abs(a-x),abs(b-y)))
    assert precision<.00051,precision
    print('Measured all',sum(map(len,measured.values())),'attacks and releases, largest error',precision,'frames.',flush=True)
    orientations={o.name:o.matrix_world.copy() for o in B.collections['Cameras'].objects}
    wheels={k:-min(v.co.y for v in ob.data.vertices) for k,ob in keymap.items()}
    cams=[m.camera for m in sorted(S.timeline_markers,key=lambda m:m.frame)]
    for shot,cam in zip(shots,cams):
        samples=table[shot['short']+str(shot['i'])]
        assert len(samples)==shot['last']-shot['first']+1
        assert all(samples[j+1]+.00004>=samples[j] for j in range(len(samples)-1))
        assert abs(samples[0]-shot['lens'])<.00004
        assert abs(samples[-1]/samples[0]-shot['ratio'])<5.e-6
        assert not cam.animation_data
    guides=read('framing.json')
    assert all(not c['outliers'] for c in guides.values())
    print('Locked cameras and all key contact positions checked against 5% frame guides.',flush=True)
    held=collections.defaultdict(set);moving=collections.defaultdict(set)
    for k,r in inputs.items():
        for a,b in r:
            assert 1<a<b<TOTAL
            for f in range(math.ceil(a-.0003),math.floor(b-.18+.0003)+1):held[f].add(k)
            for f in range(math.ceil(a-1.07),math.floor(b+.79)+1):moving[f].add(k)
    err=0.;lens_err=0.;collapse=0.;press_total=0
    world_checks=0
    pages=[B.materials['BGA 1891 | '+s].node_tree for s in ['左页 116 / 118 / 119','右页 117 / 119 / 120']]
    for shot,cam in zip(shots,cams):
        print('Model QA',shot['i'],shot['short'],flush=True)
        for f in range(shot['start'],shot['end']+1):
            S.frame_set(f)
            assert S.camera==cam,(f,S.camera.name,cam.name)
            assert cam.matrix_world==orientations[cam.name]
            lens=table[shot['short']+str(shot['i'])][f-shot['first']]
            lens_err=max(lens_err,abs(cam.data.lens-lens))
            if f in [shot['start'],shot['end']]:
                assert all(o.hide_render==shot['keys'] for o in C.objects),(f,shot)
                if shot['keys']:
                    for nt in pages:
                        states=[n.inputs[0].default_value for n in nt.nodes if n.type=='MIX_RGB' and n.label.startswith('BGA p.')]
                        assert states==[float(shot['i']>11),float(shot['i']>15)],(f,states)
            for k,ob in keymap.items():
                p=float(ob['press'])
                actual=math.sin(ob.rotation_euler.x)*wheels[k]*1000.
                d=abs(actual-p*ob['travel_mm'])
                assert d<.18,(f,k,p,d)
                err=max(err,d);world_checks+=1
                if k in held[f]:
                    collapse=max(collapse,abs(p-1.))
                    assert p>.96,(f,k,p)
                    press_total+=1
                if k not in moving[f]:assert p<.005,(f,k,p)
                assert -.001<=p<=1.001
        assert lens_err<.00005
    assert world_checks==TOTAL*len(keymap)
    result=dict(frames=TOTAL,cameras=len(cams),keys=len(keymap),onsets=len(events),
        by_division=dict(collections.Counter(g for a,b,n,g in events)),hinge_checks=world_checks,
        max_action_error_frames=precision,max_travel_error_mm=err,max_held_error=collapse,
        max_lens_error_mm=lens_err,held_key_frames=press_total,animated_keys=len(measured))
    S.frame_set(1);return result
if __name__=='__main__':
    result=check_model()
    print('PASSED MODEL',result,flush=True)
    write('validation_model.json',result)
