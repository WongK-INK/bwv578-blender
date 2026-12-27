"""Independently test line of sight for each played pedal. Blender BVH of the bench, window guides at actual frame times."""
from pathlib import Path
import sys,os,bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from cameras import *
def bench_mesh():
    deps=bpy.context.evaluated_depsgraph_get()
    vertices=[];faces=[]
    for ob in B.collections['Banc • 管风琴长凳'].objects:
        if ob.type!='MESH':continue
        eo=ob.evaluated_get(deps)
        mesh=eo.to_mesh()
        start=len(vertices)
        vertices.extend(eo.matrix_world @ v.co for v in mesh.vertices)
        faces.extend([start+j for j in g.vertices] for g in mesh.polygons)
        eo.to_mesh_clear()
    return BVHTree.FromPolygons(vertices,faces)
def test(cams):
    tree=bench_mesh()
    events=read('registration.json')
    keys=get_keys()
    out={}
    for s in SHOTS:
        if s['kind'] not in 'pt':continue
        i=s['i']
        cam=cams[i];S.camera=cam
        results=[];total=0;occluded=0;off=[];unclear=[]
        for a,b,n,g in events:
            if g!='Pedal':continue
            fa=frame(a);fb=frame(b)
            if fa>s['end'] or fb<s['start']:continue
            key=keys[g,n]
            A=max(fa,s['start']);t_end=min(fb,s['end'])
            if A>=t_end:continue
            total+=1
            values=[]
            for f in sorted({A,min(A+1,t_end),round((A+t_end)*.5),max(A,t_end-1)}):
                S.frame_set(f)
                assert S.camera==cam
                eye=cam.matrix_world.translation
                y=min(v.co.y for v in key.data.vertices)
                h=max(v.co.z for v in key.data.vertices)
                points=[];clear=0;cropped=0;blocked=0
                for dist in ((.013,.031,.07,.11) if key['accidental'] else (.01,.033,.069,.12,.168)):
                    X=key.matrix_world@Vector((0,y+dist,h-.0001))
                    vec=X-eye
                    coord=world_to_camera_view(S,cam,X)
                    ok=min(coord.x,coord.y,1-coord.x,1-coord.y)>.03
                    if not ok:cropped+=1
                    res=tree.ray_cast(eye,vec.normalized(),vec.length)
                    hidden=res[0]!=None
                    if hidden:blocked+=1
                    clear+=int(ok and not hidden)
                    points.append([round(coord.x,4),round(coord.y,4),hidden])
                if clear==0:off.append((f,n))
                if clear<=2:unclear.append((f,n,clear))
                values.append(dict(frame=f,note=n,visible=clear,masked=blocked,offscreen=cropped,points=points))
            if not any(w['visible'] for w in values):occluded+=1
            results.append(values)
        out[i]=dict(onsets=total,hidden=occluded,blocked_examples=off,partial=unclear,samples=results)
        print('BENCH',i,'events',total,'fully hidden',occluded,'no line of sight',len(off),'partial',len(unclear),unclear[:5],flush=True)
    write('qa/'+os.getenv('TAG','sight')+'_sight.json',out)
    return out
if __name__=='__main__':
    if not B.collections.get('Banc • 管风琴长凳'):clear();config('console')
    cams={}
    for s in SHOTS:
        if s['kind'] in 'pt':
            for old in list(B.collections['Cameras'].objects):
                if old.name.startswith('%02d  |'%s['i']):B.objects.remove(old,do_unlink=True)
            cams[s['i']]=install(s,False)
    test(cams)
