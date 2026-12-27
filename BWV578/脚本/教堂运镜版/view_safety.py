"""Check the lines of sight to the active keys throughout the 26 organ shots.
Open the saved 03 instrument or 01 overview, or run from Stage.blend to build it.
The test never modifies the input .blend. Static occluders include evaluated bevels.
"""
from pathlib import Path
import bpy,sys,os,bisect
from collections import defaultdict,Counter
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from cameras import B,S,get_keys,config,clear,install,settings,read,write,world_to_camera_view
from cut import *
def occluders(keys):
    dg=bpy.context.evaluated_depsgraph_get()
    key_objs=set(keys.values())
    def relevant(o):
        if o.type not in ('MESH','CURVE','FONT','SURFACE') or o.hide_render or o in key_objs:return False
        if all(c.hide_render for c in o.users_collection):return False
        if 'Cathedral' in [c.name for c in o.users_collection]:return False
        corners=[o.matrix_world@Vector(p) for p in o.bound_box]
        return all(min(v[j] for v in corners)<b and max(v[j] for v in corners)>a
                   for j,(a,b) in enumerate(((-1.9,1.9),(-2.9,.31),(.02,1.85))))
    verts=[];index=[];labels=[];faces=[]
    for obj in S.objects:
        if not relevant(obj):continue
        item=obj.evaluated_get(dg)
        mesh=item.to_mesh()
        if not mesh:continue
        k=len(verts)
        verts.extend(item.matrix_world@p.co for p in mesh.vertices)
        faces.extend(tuple(j+k for j in p.vertices) for p in mesh.polygons)
        item.to_mesh_clear()
        labels.append(obj.name);index.append(len(faces))
    print('STATIC',len(labels),'objects',len(verts),'vertices',len(faces),'faces',flush=True)
    tree=BVHTree.FromPolygons(verts,faces)
    def first(eye,pos,clip):
        ray=pos-eye
        start=eye+ray.normalized()*clip
        loc,n,i,d=tree.ray_cast(start,ray.normalized(),ray.length-clip-.0002)
        return None if loc is None else labels[bisect.bisect_right(index,i)]
    return first
def spots(k,o):
    y=min(v.co.y for v in o.data.vertices)
    z=max(v.co.z for v in o.data.vertices)+.0001
    if k[0]=='Pedal':
        ds=(.018,.033,.062,.10) if o['accidental'] else (.012,.036,.072,.119)
    else:ds=(.005,.011,.017,.025)
    return [Vector((0,y+d,z)) for d in ds]
def check(cams):
    S.frame_set(1)
    keys=get_keys()
    assert len(keys)==152
    mask=occluders(keys)
    events=read('registration.json')
    down=defaultdict(set)
    for a,b,n,g in events:
        for f in range(frame(a),frame(b)+1):down[f].add((g,n))
    samples={k:spots(k,o) for k,o in keys.items()}
    report={}
    for s in SHOTS:
        if area(s)!='console':continue
        i=s['i'];cam=cams[i]
        block=[];outside=[];parts=Counter();all_tips=0;seen=0
        S.camera=cam
        for f in range(s['first'],s['last']+1):
            S.frame_set(f)
            assert S.camera==cam
            eye=cam.matrix_world.translation
            for k in sorted(down[f]):
                if s['kind']=='k' and k[0]=='Pedal' or s['kind']=='p' and k[0]!='Pedal':continue
                key=keys[k]
                if key['press']<.02:continue
                visible=0;inside=0;occl=[]
                all_tips+=1
                for p in samples[k]:
                    world=key.matrix_world@p
                    v=world_to_camera_view(S,cam,world)
                    edge=min(v.x,1-v.x,v.y,1-v.y)
                    if edge<0 or v.z<cam.data.clip_start:continue
                    inside+=1
                    label=mask(eye,world,cam.data.clip_start)
                    if label:occl.append(label);parts[label]+=1
                    else:visible+=1
                seen+=int(visible>0)
                if not inside:outside.append([f,k])
                elif not visible:block.append([f,k,occl[0]])
        report[i]=dict(frames=s['last']-s['first']+1,total=all_tips,seen=seen,obstructions=block,
                      offscreen=outside,partial_hits=dict(parts))
        print('VIEW',i,'seen',seen,'/',all_tips,'blocked',len(block),block[:2],'off',len(outside),outside[:2],
              'partial',parts.most_common(2),flush=True)
    assert len(report)==26 and sum(r['frames'] for r in report.values())==4707
    write(os.getenv('VIS_REPORT','qa/console_views.json'),report)
    print('CHECKED',sum(r['total'] for r in report.values()),'active key-frame pairs',
          'blocked',sum(len(r['obstructions']) for r in report.values()),
          'outside',sum(len(r['offscreen']) for r in report.values()),flush=True)
    for n,r in report.items():
        s=SHOTS[n-1]
        assert not r['obstructions'],(n,r['obstructions'][:3])
        # An onset in the next shot can fall outside the outgoing shot's
        # trailing dissolve handle. Check the actual edit interval separately.
        assert not any(s['start']<=f<=s['end'] for f,k in r['offscreen']),(n,r['offscreen'][:3])
    return report
if __name__=='__main__':
    if not B.collections.get('Banc • 管风琴长凳'):
        clear();config('console');settings(100,40,'console')
        cams={s['i']:install(s,False) for s in SHOTS if area(s)=='console'}
    else:
        for m in list(S.timeline_markers):S.timeline_markers.remove(m)
        cams={int(o.name[:2]):o for o in B.collections['Cameras'].objects if o.type=='CAMERA'}
    check(cams)
