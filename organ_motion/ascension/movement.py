"""Independent physical-action, cue and camera checks for all frames of the 3D master."""
import bpy,sys,os,json,math,collections,bisect
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from cameras import B,S,get_keys,curves,read,write,mark
from timeline import *
from sight import test as test_bench
from action import LIFT
def rig_error(keys):
    valves=[(keys['Manual_II',n],*[B.objects['%s · %03d'%(part,n)] for part in ('Pallet','Return','Pull-down')]) for n in range(36,97)]
    for k,a,b,c in valves:
        for o in [a,b,c]:
            d=o.animation_data.drivers[0].driver
            assert d.variables[0].targets[0].id==k and d.variables[0].targets[0].data_path=='["press"]'
    return valves
def valves_check(valves):
    err=0.;count=0
    for k,a,b,c in valves:
        v=float(k['press'])
        actual=[a.rotation_euler.x,b.rotation_euler.x,c.location.z]
        wanted=[v*math.asin(LIFT/.195),v*(.235-.022*v),-.034-LIFT*v]
        err=max(err,max(abs(p-q) for p,q in zip(actual,wanted)))
        count+=int(v>.997)
    assert err<.00001,(S.frame_current,err)
    return err,count
def registration(keys,events):
    onset=collections.defaultdict(list);timing=collections.defaultdict(list)
    maximum=0.;lengths={};held=collections.defaultdict(set);moving=collections.defaultdict(set)
    for a,b,n,g in events:
        a,b=a*FPS+1,b*FPS+1;k=(g,n)
        onset[k].append((a,b))
        for f in range(math.ceil(a-.0003),math.floor(b-.18+.0003)+1):held[f].add(k)
        for f in range(math.ceil(a-1.07),math.floor(b+.79)+1):moving[f].add(k)
    for k,o in keys.items():
        lengths[k]=-min(v.co.y for v in o.data.vertices)
        assert len(o.animation_data.drivers)==1 and o.get('event_count')==len(onset.get(k,())),k
        for curve in curves(o):
            assert curve.data_path=='["press"]'
            pp=curve.keyframe_points
            assert len(pp)==o['event_count']*4+2 and all(p.interpolation=='LINEAR' for p in pp)
            for i,p in enumerate(pp):
                if p.co.y>.999 and pp[i-1].co.y<.01:
                    timing[k].append((p.co.x,pp[i+1].co.x+.18))
                    assert abs(pp[i+2].co.y)<.00001 and abs(pp[i+1].co.y-1.)<.00001
                    assert pp[i+2].co.x>pp[i+1].co.x
    assert set(timing)==set(onset)
    for k,events_k in onset.items():
        for (a,b),(x,y) in zip(events_k,timing[k],strict=True):
            maximum=max(maximum,abs(a-x),abs(b-y))
    assert maximum<.00051 and sum(map(len,timing.values()))==len(events)==1798,maximum
    print('SCORE',len(events),'onsets and releases',maximum,'frames max error',flush=True)
    return lengths,maximum,held,moving
def anchors(keys,events):
    # Store the projections of fixed rest tips in both camera poses, and the actual played
    # tips in the arrival pose. These allow a later decoded-pixel test of the synchronized motion.
    last={};q=[];idx=collections.defaultdict(list);guides=collections.defaultdict(list)
    for a,b,n,g in events:
        fa=1+a*FPS;f=round(fa);end=1+b*FPS;k=(g,n);prev=last.get(k,0)
        last[k]=end
        s=select(f)
        if s['kind'] not in 'kpt':continue
        if (s['kind']=='p' and g!='Pedal') or (s['kind']=='k' and g=='Pedal'):continue
        guides[f].append(k)
        before=math.floor(fa-1.13);hit=math.ceil(fa+.06)
        if before<prev+.89 or hit>end-.19 or not raw_frame(before) or not raw_frame(hit):continue
        if before<s['start'] or hit>s['end']:continue
        o=keys[k]
        p=Vector((0,min(v.co.y for v in o.data.vertices)+(.011 if g=='Pedal' else .0036),max(v.co.z for v in o.data.vertices)))
        w=(.038 if o.get('accidental') else .061) if g=='Pedal' else (.0132 if o.get('accidental') else .0219)
        r=dict(group=g,note=n,kind=s['kind'],shot=s['i'],start=before,hit=hit)
        q.append(r)
        idx[before].append((r,o,p,w,True));idx[hit].append((r,o,p,w,False))
    return q,idx,guides
def sample_projection(cam,item):
    r,key,p,w,rest=item
    def px(pos):
        v=world_to_camera_view(S,cam,pos);return [round(v.x*1920-.5,3),round((1-v.y)*1080-.5,3)]
    actual=key.matrix_world@p
    if rest:
        assert key['press']<.01
        r['world']=list(actual);r['before']=px(actual)
        r['width']=round(math.dist(px(actual),px(actual+Vector((w,0,0)))),3)
    else:
        assert key['press']>.99
        r['contact']=px(actual);r['static']=px(Vector(r.pop('world')))
def sources(cams):
    # Test complete source travel, including both ends of each dissolve, independently of cuts.
    errors={};maxlens=0.;maxpos=0.;maxjump=0.
    for s in shots:
        cam=cams[s['i']]
        cc={c.array_index:c for c in curves(cam) if c.data_path=='location'}
        ll=next(c for c in curves(cam.data) if c.data_path=='lens')
        motion=[];pl=[];dl=[];previous=None
        for f in range(s['first'],s['last']+1):
            pos,aim,lens,focus=pose(s,f)
            pos2=tuple(cc[i].evaluate(f) for i in range(3));l2=ll.evaluate(f)
            pl.append(math.dist(pos,pos2));dl.append(abs(lens-l2))
            if previous is not None:motion.append(math.dist(previous,pos2))
            previous=pos2
        m=sum(motion);maxpos=max(maxpos,max(pl));maxlens=max(maxlens,max(dl));maxjump=max(maxjump,max(motion))
        assert m>.104 and sum(d>.000001 for d in motion)>=.94*len(motion),(s['name'],m,sum(d>.000001 for d in motion))
        assert max(pl)<(.06 if area(s) in ('square','hall') else .015),(s['i'],max(pl))
        errors[s['name']]=dict(travel_m=round(m,5),peak_step_m=round(max(motion),6),source_frames=len(pl),
             minimum_nonzero_step=round(min(v for v in motion if v>.000001),7),position_error=round(max(pl),6),lens_error=round(max(dl),5))
    print('SOURCE PATHS',len(errors),'shots',sum(v['source_frames'] for v in errors.values()),'frames',maxpos,maxlens,maxjump,flush=True)
    return errors
def check():
    assert bpy.context.scene==S and S.name.startswith('01')
    S.frame_set(1);keys=get_keys();ev=read('registration.json')
    assert len(keys)==152 and len(B.collections['Cameras'].objects)==40
    assert not any(any(w in o.name.lower() for w in ('shoe','wrist','player','cuff','foot_','ankle','hand.','jacket','sleeve','torso')) for o in B.objects)
    cams={i+1:m.camera for i,m in enumerate(sorted(S.timeline_markers,key=lambda m:m.frame))}
    lengths,error,held,moving=registration(keys,ev)
    paths=sources(cams)
    q,idx,guides=anchors(keys,ev)
    switches=B.collections['取景切换 · 各场景实例'].objects
    assert len(switches)==3
    valves=rig_error(keys)
    highest=0;maxerr=0;measurements=0;maxrig=0;open_valves=0;frames_valves=0;guide_count=0
    limit=1.;holdchecks=0
    for s in shots:
        camera=cams[s['i']]
        for f in range(s['start'],s['end']+1):
            S.frame_set(f)
            assert S.camera==camera,(f,S.camera.name)
            assert abs(S.view_settings.exposure-(-.775 if area(s)=='console' else -.985))<.000001
            for o in switches:
                hidden=o.name!='切换 · '+area(s)
                assert o.hide_render==o.hide_viewport==hidden,(f,o.name)
            for k,o in keys.items():
                press=float(o['press'])
                travel=math.sin(o.rotation_euler.x)*lengths[k]*1000.
                required=13. if k[0]=='Pedal' else 8.
                e=abs(travel-press*required)
                assert e<.18,(f,k,press,travel,e)
                maxerr=max(maxerr,e);measurements+=1
                if k in held[f]:
                    holdchecks+=1;highest=max(highest,abs(1.-press))
                    assert press>.96,(f,k,press)
                if k not in moving[f]:assert press<.005,(f,k,press)
                assert -.001<=press<=1.001
            if s['kind']=='m':
                er,ct=valves_check(valves)
                maxrig=max(maxrig,er);open_valves+=ct;frames_valves+=1
            for item in idx[f]:sample_projection(camera,item)
            for k in guides[f]:
                p=mark(keys[k],.023 if k[0]=='Pedal' else .008)
                limit=min(limit,p.x,p.y,1.-p.x,1.-p.y)
                guide_count+=1
        print('CHECKED',s['i'],s['name'],s['end'],'through',measurements,'hinge samples',flush=True)
    assert measurements==TOTAL*152 and limit>.034 and open_valves>62
    assert all('static' in a and 'before' in a for a in q)
    assert len(q)>370
    write('qa/tip_positions.json',q)
    print('GUIDES',guide_count,'on-screen, narrowest margin',limit,'samples prepared',len(q),flush=True)
    bench=test_bench(cams)
    assert all(x['hidden']==0 and not x['blocked_examples'] for x in bench.values())
    S.frame_set(1)
    return dict(frames=TOTAL,hinge_checks=measurements,onsets=len(ev),by_division=dict(collections.Counter(g for a,b,n,g in ev)),
        onsets_max_frame_error=error,travel_error_mm=maxerr,held_key_frames=holdchecks,max_hold_error=highest,action_valve_frames=frames_valves,
        maximum_rig_error=maxrig,open_pallet_checks=open_valves,played_tips_in_frame=guide_count,screen_margin=limit,tracking_pairs=len(q),
        pedal_shots_checked=len(bench),total_visible_pedal_events=sum(b['onsets'] for b in bench.values()),paths=paths)
if __name__=='__main__':
    write('qa/physical_checks.json',check())
    print('MOTION, PHYSICAL ACTION AND BENCH OK',flush=True)
