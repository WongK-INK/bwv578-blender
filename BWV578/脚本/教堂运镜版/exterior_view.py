"""Verify that the moving cameras stay clear of foreground trees, roofs, lampposts and the flying buttresses."""
import math,sys,bpy,os,json
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from cut import *
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import defaultdict
def test(group):
    meshes=[]
    for o in group.objects:
        if o.type!='MESH' or o.name.startswith(('天际','圣堂')):continue
        if o.name.startswith('广场') and '路灯' not in o.name:continue
        m=o.data
        if not m.polygons:continue
        t=BVHTree.FromPolygons([o.matrix_world @ v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons])
        meshes.append((o.name,t))
    out={}
    for s in SHOTS:
        if area(s)!='square':continue
        err=[];cnt=defaultdict(int);maxblock=0;spot=[]
        for f in range(s['first'],s['last']+1):
            pos,at,lens,focus=pose(s,f)
            eye=Vector(pos);ray=Vector(at)-eye;radius=ray.length
            q=ray.to_track_quat('-Z','Y')
            crossed=0
            for row in (-.4,-.22,0,.22,.4):
                for x in (-.42,-.23,0,.23,.42):
                    direction=q@Vector((x*36/lens,row*20.25/lens,-1.)).normalized()
                    for label,bvh in meshes:
                        loc,n,idx,d=bvh.ray_cast(eye,direction,radius*.76)
                        if loc is not None:
                            crossed+=1
                            if x==0. and row==0.:spot.append((f,label,d))
                            if abs(x)<=.23 and abs(row)<=.22 or d<1.6:err.append((f,label,x,row,d))
                            cnt[label]+=1
                            break
            maxblock=max(maxblock,crossed)
        out[s['name']]=dict(from_frame=s['first'],to_frame=s['last'],centre=spot,maximum_masked=maxblock,problems=err,seen=dict(cnt))
        print('SIGHT',s['name'],s['last']-s['first']+1,'frames',len(spot),'central obstructions',len(err),'inner frame crossings',maxblock,'/25 max.',err[:2],flush=True)
    (D/'qa'/('sight_'+os.getenv('TAG','exterior')+'.json')).write_text(json.dumps(out,indent=1,ensure_ascii=False),encoding='utf8')
if __name__=='__main__':test(bpy.data.collections['Vespers • 暮色广场'])
