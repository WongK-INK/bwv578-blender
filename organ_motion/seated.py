"""Complete seated silhouette from the animated cuffs and ankle controllers."""
import bpy
import numpy as np
from mathutils import Euler
from math import tau, sin, cos

def build():
    scene=bpy.context.scene
    c=bpy.data.collections.new('Performer • Seated')
    scene.collection.children.link(c)
    O=bpy.data.objects
    cloth=O['Trousers.L'].data.materials[0]
    jacket=O['Dinner jacket.L'].data.materials[0]
    def mesh(name,v,fs,m):
        d=bpy.data.meshes.new(name)
        d.from_pydata(v,[],fs)
        d.update()
        d.materials.append(m)
        for f in d.polygons:f.use_smooth=True
        o=O.new(name,d); c.objects.link(o)
        return o
    def loft(name,arr,m):
        n=len(arr[0]); k=len(arr)
        faces=[]
        for i in range(k-1):
            for j in range(n):
                a=i*n+j;b=i*n+(j+1)%n
                faces.append((a,b,b+n,a+n))
        faces.extend([tuple(reversed(range(n))),tuple(range((k-1)*n,k*n))])
        o=mesh(name,np.array(arr).reshape(-1,3),faces,m)
        md=o.modifiers.new('Cut and drape','SUBSURF')
        md.levels=md.render_levels=2
        return o
    def block(name,x,y,z,w,d,h,m,r=.006):
        v=[(x+i*w/2,y+j*d/2,z+k*h/2) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        o=mesh(name,v,[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],bpy.data.materials[m])
        md=o.modifiers.new('Joinery','BEVEL');md.width=r;md.segments=4
        md.harden_normals=True
        return o
    block('Bench • seat',0,-.782,.532,.98,.304,.036,'Walnut',.010)
    block('Bench • apron',0,-.782,.485,.905,.25,.064,'Edge')
    block('Bench • rail',0,-.83,.157,.83,.045,.077,'Walnut')
    for x in [-.416,.416]:
        block('Bench • upright',x,-.782,.251,.048,.237,.448,'Walnut')
        block('Bench • shoe',x,-.782,.024,.074,.31,.048,'Edge')
        block('Bench • inlay',x*1.058,-.782,.274,.002,.185,.32,'Panel',.001)
    u=np.arange(48)*tau/48
    def ring(x,y,z,w,d,a=0,b=0):
        # Roll cross section around X for the bends in the cloth.
        p=u+b
        ripple=.0019*np.sin(p*5+y*31+z*17)+.0012*np.sin(p*7+z*20)
        return np.array([x+np.cos(p)*(w+ripple),y+np.sin(p)*(d+ripple)*cos(a),z+np.sin(p)*(d+ripple)*sin(a)]).T
    def torso(name,d,m):
        return loft(name,[ring(0,y,z,x,r) for z,x,y,r in d],m)
    torso('Seat of trousers',[(.552,.109,-.761,.066),(.56,.146,-.77,.11),(.612,.174,-.766,.134),
                              (.684,.169,-.76,.129),(.737,.15,-.75,.116),(.775,.136,-.74,.101)],cloth)
    torso('Fitted evening coat',[(.640,.158,-.814,.080),(.645,.178,-.804,.109),(.663,.182,-.795,.116),
                                 (.720,.18,-.757,.143),(.771,.166,-.741,.134),(.805,.157,-.729,.116),
                                 (.851,.149,-.719,.119),(.901,.157,-.713,.121),(.967,.167,-.707,.12),
                                 (1.043,.185,-.692,.137),(1.104,.202,-.683,.125),(1.151,.204,-.68,.112),
                                 (1.19,.122,-.68,.095),(1.214,.063,-.69,.072)],jacket)
    def tracks(ctrl):
        action=ctrl.animation_data.action
        return {(fc.data_path,fc.array_index):fc for l in action.layers for s in l.strips for b in s.channelbags for fc in b.fcurves}
    def bake(side,arm):
        s=1 if side=='R' else -1
        base=O[('Dinner jacket.' if arm else 'Trousers.')+side]
        ctrl=base.parent
        tr=tracks(ctrl)
        if not arm:
            fc=tr['rotation_euler',0]
            for p in fc.keyframe_points:
                p.co.y=-.118+(p.co.y-.399)*.6
            fc.update()
        raw=np.array([list(v.co) for v in base.data.vertices]).reshape(-1,48,3)
        base.hide_render=True
        base.hide_set(True)
        # Original jacket winds from the inner elbow out to the wrist.
        if arm:raw=raw[:1:-1,::-1,:]
        else:raw=raw[:13]
        for f in list(range(1,301,2))+[300]:
            vec=lambda name:np.array([tr[name,i].evaluate(f) for i in range(3)])
            pos=vec('location')
            rot=np.array(Euler(vec('rotation_euler')).to_matrix())
            arr=list(raw@rot.T+pos)
            if arm:
                # Last retained row follows the forearm, sewn onto elbow and upper arm.
                start=np.mean(arr[-1],axis=0)
                x=.215*s+(start[0]-.215*s)*.24
                y=-.546+(start[1]+.363)*.4
                z=.837+(start[2]-.835)*.54
                extra=[((start[0]+x)/2,(start[1]+y)/2,z,.057,.054,1.55),
                       (x,y+.029,z-.003,.059,.055,1.37),(x,y,z+.003,.062,.057,1.01),
                       (x,y-.022,z+.022,.064,.064,.62),(x,y-.034,z+.039,.058,.055,.43),
                       (x,y-.038,z+.056,.063,.062,.41),(x,y-.052,z+.097,.061,.061,.39),
                       (.213*s,-.638,1.04,.066,.068,.33),(.206*s,-.674,1.122,.071,.077,.24),
                       (.198*s,-.68,1.171,.065,.075,.13),(.19*s,-.681,1.197,.041,.058,0),
                       (.185*s,-.681,1.201,.02,.027,0)]
                # Reversed indices now follow (+X, +Z) with the original half-turn.
                arr.extend(ring(*row,b=tau/48+3.14159265) for row in extra)
            else:
                x=.111*s+(pos[0]-.111*s)*.23
                y=-.342+(pos[1]+.407)*.37
                z=.593+(pos[2]-.235)*.32
                extra=[(x,y-.014,z-.075,.061,.065,.04),(x,y-.003,z-.052,.064,.071,.17),
                       (x,y+.004,z-.018,.066,.074,.49),(x,y,z+.005,.068,.078,.88),
                       (x,y-.018,z+.02,.068,.078,1.24),(x,y-.058,z+.026,.066,.072,1.47),
                       (x,y-.089,z+.029,.07,.077,1.51),(x*.95,-.504,.634,.073,.078,1.52),
                       (.096*s,-.609,.642,.084,.083,1.57),(.089*s,-.72,.642,.093,.093,1.57),
                       (.087*s,-.803,.638,.089,.084,1.57),(.084*s,-.855,.637,.058,.059,1.57)]
                arr.extend(ring(*row) for row in extra)
            if f==1:
                ob=loft(('Sleeve.' if arm else 'Leg.')+side,arr,jacket if arm else cloth)
                ob.shape_key_add(name='Basis',from_mix=False)
                ob.data.shape_keys.use_relative=False
            else:
                shape=ob.shape_key_add(name=f'Pose {f:03}',from_mix=False)
                shape.data.foreach_set('co',np.array(arr,dtype='f').ravel())
                shape.interpolation='KEY_LINEAR'
            keys=ob.data.shape_keys
            keys.eval_time=(len(keys.key_blocks)-1)*10
            keys.keyframe_insert(data_path='eval_time',frame=f)
    for side in 'LR':
        bake(side,False);bake(side,True)
    scene.frame_set(1)
