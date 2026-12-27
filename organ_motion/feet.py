"""Oxford shoes, tailored trousers and baked pedal contact controllers. Blender 5.x."""
from math import pi,tau,sin,cos,atan2,sqrt,asin,exp
import bpy
import numpy as np
from mathutils import Vector,Euler

def build():
    col=bpy.data.collections.new('Organ • Pedal technique')
    bpy.context.scene.collection.children.link(col)
    def node(name,data=None,parent=None):
        ob=bpy.data.objects.new(name,data)
        col.objects.link(ob)
        ob.parent=parent
        ob.empty_display_size=.03
        return ob
    def mat(name,hexcolor,rough,coat=0,sheen=0,metal=0):
        m=bpy.data.materials.new('Organ.'+name)
        c=tuple((a/255.)**2.2 for a in bytes.fromhex(hexcolor))+(1,)
        m.diffuse_color=c
        m.use_nodes=True
        p=m.node_tree.nodes.get('Principled BSDF')
        for key,val in [('Base Color',c),('Roughness',rough),('Coat Weight',coat),
                        ('Coat Roughness',.24),('Sheen Weight',sheen),('Metallic',metal)]:
            p.inputs[key].default_value=val
        return m
    leather=mat('Black calf','191b22',.295,.26)
    cap=mat('Polished toecap','151821',.243,.35)
    edge=mat('Leather piping','303038',.35,.1)
    sole=mat('Stacked leather','211a18',.44)
    rubber=mat('Sole','101014',.62)
    welt=mat('Brown welt','4e382e',.46)
    lace=mat('Waxed laces','191922',.46,0,.08)
    nickel=mat('Eyelets','797066',.33,.24,0,.74)
    sock=mat('Socks','10111a',.68,0,.09)
    wool=mat('Navy worsted','181d2a',.64,0,.095)
    thread=mat('Fine charcoal stitching','534a46',.5)
    def skin(name,arr,material,parent,sub=1,flip=False,closed=True):
        n=len(arr[0])
        vs=[tuple(a*.001 for a in v) for row in arr for v in row]
        faces=[]
        for i in range(len(arr)-1):
            for j in range(n if closed else n-1):
                k=i*n+j
                kn=i*n+(j+1)%n
                faces.append((k,kn,kn+n,k+n))
        if closed:
            faces+=[tuple(range(n-1,-1,-1)),tuple(range(len(vs)-n,len(vs)))]
        if flip: faces=[tuple(reversed(f)) for f in faces]
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(vs,[],faces)
        mesh.update()
        mesh.materials.append(material)
        for f in mesh.polygons:f.use_smooth=True
        ob=node(name,mesh,parent)
        if sub:
            md=ob.modifiers.new('Tailor smoothing','SUBSURF')
            md.levels=md.render_levels=sub
        return ob
    def piping(name,paths,material,width,parent):
        cu=bpy.data.curves.new(name,'CURVE')
        cu.dimensions='3D'
        cu.resolution_u=3
        cu.bevel_depth=width*.001
        cu.bevel_resolution=2
        cu.use_fill_caps=True
        for path in paths:
            sp=cu.splines.new('POLY')
            sp.points.add(len(path)-1)
            for point,v in zip(sp.points,path):point.co=(*[a*.001 for a in v],1)
        cu.materials.append(material)
        return node(name,cu,parent)

    # y runs from front of sole to heel. Radius, instep, medial curvature, sole height.
    table=[
       (0,.4,25,-4,10),(2,9,29,-4,9),(6,16,34,-4,7),(13,21.5,39,-4,4),
       (23,26.3,42,-3,1.8),(36,30.6,44,-2,.4),(48,36.6,45,-2,0),
       (63,42.5,46,-2,0),(80,47,48,-1,0),(94,49.5,50,0,0),
       (106,48.3,53,1,1),(116,46.5,58,2,2),(129,44,66,3.5,4),
       (146,40.5,77,5,8),(163,38,89,6,12),(180,37,100,6,15),
       (194,37,102,5,17),(209,38,100,4,18),(225,39,95,3,18),
       (245,38.5,91,1,18),(257,36,87,0,18),(267,31,84,0,18),
       (274,23,80,0,18),(279,14,77,0,18),(281,8,75,0,18),(282,.4,72,0,18)]
    def interp(y):
        for a,b in zip(table,table[1:]):
            if y<=b[0]:
                t=(y-a[0])/(b[0]-a[0])
                return [l+(r-l)*t for l,r in zip(a[1:],b[1:])]
        return table[-1][1:]
    def shoe(side,s):
        foot=node('Organ.Shoe.'+side)
        leg=node('Organ.Calf.'+side)
        def top(y,a,extra=0):
            w,h,m,b=interp(y)
            c=cos(a)
            # upper crosses its widest point low on either side
            height=b+9+(h-b-9)*max(0,c)**.78
            x=m*s+(w-1)*sin(a)*(1-.075*c if y>125 else 1)
            return (x+sin(a)*extra,-y,height+max(c,0)*extra)
        def upper(y):
            w,h,m,b=interp(y)
            return [(m*s-w*.91,-y,b+6.5)]+[top(y,-pi/2+pi*j/28) for j in range(29)]+[(m*s+w*.91,-y,b+6.5)]
        # Starting at left bottom, up and over then down. Ring normal +Y.
        upp=skin('Oxford.'+side,[upper(row[0]) for row in table[1:]],leather,foot,2,True)
        upp.data.materials.append(cap)
        for f in upp.data.polygons:
            if f.center.y>-.063:f.material_index=1
        def outsole(y,l,u,ext):
            w,h,m,b=interp(y)
            r=w+ext
            f=min(1,(u-l)/4)
            return [(m*s+x*r,-y,b+z) for x,z in [
                (-.97,u),(-1,u-.40*f),(-1,l+2.8*f),(-.93,l+2.1*f),(-.6,l+.64*f),
                (0,l),(.6,l+.64*f),(.93,l+2.1*f),(1,l+2.8*f),(1,u-.40*f),(.97,u)]]
        for label,material,l,u,ext in [('Outsole',rubber,0,4,1.4),('Welt',sole,3,10,2),('Edge',welt,7,8.65,2.45)]:
            skin(label+'.'+side,[outsole(row[0],l,u,ext) for row in table],material,foot,1)
        skin('Heel.'+side,[outsole(y,-18,2,0) for y in [204,205,209,227,245,257,267,274,279,281,282]],rubber,foot,1)
        # Crisp toe brogue and twin rows of contrasting stitches.
        def toe(y,a):return top(y+2*cos(a),a,.32)
        piping('Cap seam.'+side,[[toe(y,-1.52+3.04*j/48) for j in range(49)] for y in (61.5,64)],edge,.56,foot)
        piping('Toe stitches.'+side,[[toe(66,a),toe(66,a+.042)] for a in (-1.45+i*.083 for i in range(36))],thread,.28,foot)
        def hole(y,x,d=0):
            w,h,m,b=interp(y)
            a=asin(x/((w-1)*(.93 if y>125 else 1)))
            return top(y,a,1.15+d)
        paths=[];holes=[]
        for j in range(5):
            y=128+j*11
            x=12+j*1.35
            for t in (-1,1):
                holes.append([hole(y+2.9*sin(i*tau/16),t*x+2.9*cos(i*tau/16),.25) for i in range(17)])
                if j<4:
                    paths.append([hole(y+11*i/16,t*(x-(2*x+1.35)*i/16),.4+(2+.9*t)*sin(i*pi/16)) for i in range(17)])
        paths.append([hole(128,x) for x in range(-12,13)])
        piping('Blind eyelets.'+side,holes,nickel,.53,foot)
        piping('Cross lacing.'+side,paths,lace,1.18,foot)
        piping('Facing.'+side,[[hole(y,t*(1+(y-125)*.044),-.8) for y in range(125,193,2)] for t in (-1,1)],edge,.55,foot)
        piping('Quarters.'+side,[[top(118+54*(i/28)**1.66,t*(.025+i*.054),.3) for i in range(29)] for t in (-1,1)],edge,.6,foot)
        bow=[]
        for t in (-1,1):
            bow.append([(s*6+t*(3+34*(1-cos(a))/2),-175+10*sin(a)+t*4*(1-cos(a)),99+5*sin(a)-11*(1-cos(a))/2) for a in [tau*i/34 for i in range(35)]])
            bow.append([(s*6+t*(4+31*sin(i*pi/44)), -174+40*i/24,99-41*i/24+7*sin(i*pi/24)) for i in range(25)])
        piping('Bow.'+side,bow,lace,1.3,foot)
        # Ankle socket faces +Z, local origin of shin is 92 mm above heel.
        rim=[(s*4+31*cos(i*tau/56),-223+44*sin(i*tau/56),91+8*sin(i*tau/56)-5*cos(i*tau/56)**2) for i in range(57)]
        piping('Collar.'+side,[rim],leather,3,foot)
        def sockring(z,w,r):return [(w*cos(i*tau/32),r*sin(i*tau/32),z) for i in range(32)]
        skin('Sock.'+side,[sockring(z,w,r) for z,w,r in [(-48,26,33),(-23,33,41),(8,34,43),(35,32,40),(97,34,40),(142,45,52)]],sock,leg)
        def fold(z,w,dy):
            arr=[]
            for i in range(48):
                a=i*tau/48
                k=exp(-max(0,z-64)/86)
                r=w+2*sin(3*a+.013*z)+1.6*cos(6*a+.003*z)+k*(3.2*sin(2*a+.05*z)+1.8*sin(5*a-.024*z))
                r+=3.5*abs(sin(a))**45
                arr.append((r*cos(a),dy+(r+5)*sin(a),z+k*(6*sin(2*a+.01*z)+4*cos(a+.04*z))))
            return arr
        rings=[(28,55,1),(30,57,1),(36,58,2),(52,57,4),(58,54,1),(66,61,-2),
               (72,63,-3),(84,56,1),(102,58,5),(122,56,4),(150,57,0),
               (194,61,-2),(227,64,-2),(268,63,0),(325,62,4),(395,65,5),(463,69,5),(510,68,-6)]
        skin('Trousers.'+side,[fold(*row) for row in rings],wool,leg,2)
        piping('Turn-up seam.'+side,[fold(36,58.6,2)+[fold(36,58.6,2)[0]]],wool,.65,leg)
        return foot,leg

    def smooth(t):
        t=max(0,min(1,t))
        return t*t*(3-2*t)
    # Public-domain BWV 578, Bach Gesellschaft Vol. 38 (1891), m.17 beat 3 onward.
    # 100 bpm, start 100 ms after picture. Durations in sixteenths.
    score=[(50,4),(57,4),(53,6),(52,2),(50,2),(53,2),(52,2),(50,2),(49,2),(52,2),
           (45,4),(50,2),(45,2),(52,2),(45,2),(53,2),(52,1),(50,1),(52,2),(45,2),
           (50,2),(45,1),(50,1),(52,2),(45,1),(52,1),(53,2),(52,1),(50,1),(52,2),(45,2)]
    pedals={n:bpy.data.objects[f'Pedal_{n:03}'] for n,d in score}
    controls={}
    for side in 'LR':
        foot,calf=shoe(side,1 if side=='R' else -1)
        dg=bpy.context.evaluated_depsgraph_get()
        sole_v=np.array([list(v.co) for v in bpy.data.objects['Outsole.'+side].evaluated_get(dg).data.vertices])
        controls[side]=(foot,calf,sole_v)
    patterns={'L':[],'R':[]}
    frame=4
    for i,(n,d) in enumerate(score):
        side='L' if n<50 or i in (0,4,7,17,28) else 'R'
        end=frame+4.5*d
        patterns[side].append([frame,end+.25,n])
        frame=end
    for side,pattern in patterns.items():
        for p,q in zip(pattern,pattern[1:]):
            if p[1]>q[0]-2:
                p[1]=max(p[0]+1.1,q[0]-(4.5 if abs(q[2]-p[2])>2 or p[2]==50 and q[2]==49 else 3.25))
    def position(n,p):
        k=pedals[n]
        black=k['accidental']
        y=-.123 if black else -.21-(n%3)*.008
        angle=asin(.013/(.282 if black else .659))*p
        h=k.location.z+(.037 if black else .014)/cos(angle)+(y-.126)*sin(angle)/cos(angle)
        return Vector((k.location.x,y,h)),angle
    def pose(pattern,frame,s):
        point=lambda n:position(n,presses[n])
        if frame<pattern[0][0]-1:
            f,_,n=pattern[0]; t=smooth((f-1-frame)/15)
            loc,a=point(n)
            loc.x-=s*.042*t
            loc.z+=.021*t
            return loc,a,t
        if frame>pattern[-1][1]:
            _,g,m=pattern[-1]; t=smooth((frame-g)/8)
            loc,a=point(m)
            loc.z+=.011*t
            return loc,a,t*.3
        for i,(f,end,n) in enumerate(pattern):
            if frame<=end:
                loc,a=point(n)
                return loc,a,0
            g,_,m=pattern[i+1]
            if frame>=g-1:continue
            t=(frame-end)/(g-1-end)
            blend=smooth((t-.10)/.80)
            loc=point(n)[0].lerp(point(m)[0],blend)
            wave=sin(pi*t)**1.5
            black=pedals[n]['accidental'] or pedals[m]['accidental']
            loc.x+=s*wave*(.053 if n==m and abs(loc.x)<.15 else .014 if g-end>12 else 0)
            loc.y-=(.014 if g-end>8 else .004)*wave
            loc.z+=(.052 if black else .015 if g-end<6 else .025)*wave
            return loc,0,wave
    for tick in range(2,601):
        frame=tick/2
        presses={n:0. for n in pedals}
        for pattern in patterns.values():
            for f,end,n in pattern:
                presses[n]=max(presses[n],smooth(frame-f+1)*smooth(end-frame))
        for n,key in pedals.items():
            key['press']=float(presses[n])
            key.keyframe_insert(data_path='["press"]',frame=frame)
        left=pose(patterns['L'],frame,-1)
        right=pose(patterns['R'],frame,1)
        gap=right[0].x-left[0].x
        for side,s,(loc,slope,wave) in [('L',-1,left),('R',1,right)]:
            foot,calf,sole_v=controls[side]
            yaw=s*(.024+.41*smooth((.197-gap)/.14))-.40*loc.x
            rot=Euler((-.401+.104*wave,s*(.024+.038*wave),yaw),'XYZ')
            mat=rot.to_matrix()
            # Find the support extremum on the evaluated sole including the pedal slope.
            points=sole_v@np.array(mat).T
            support=Vector((-.003*s+.016*yaw,-.013,float((points[:,2]-(points[:,1]+.013)*np.tan(slope)).min())))
            foot.rotation_euler=rot
            foot.location=loc-support
            ankle=foot.location+mat@Vector((s*.004,-.221,.092))
            calf.location=ankle
            calf.rotation_euler=(.399+.17*(ankle.y+.43),(.118*s-ankle.x)*1.61,yaw*.43)
            for control in (foot,calf):
                control.keyframe_insert(data_path='location',frame=frame)
                control.keyframe_insert(data_path='rotation_euler',frame=frame)
    print('Baked pedal movement:',len(score),'BWV 578 pedal events')
    bpy.context.scene.frame_set(1)
