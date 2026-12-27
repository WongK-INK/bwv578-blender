"""Articulated organ hands, parametric skin lofts over finger IK.
All internal dimensions in mm; Blender objects in metres."""
from math import pi,cos,sin,tau,sqrt,exp,atan2,asin
from mathutils import Vector as V
import bpy,numpy as np
E=V((0,0,1))
def sat(x):return min(1.,max(0.,x))
def sm(x):
    v=sat(x)
    return v*v*(3-2*v)
def col(hex):return tuple((v/255.)**2.2 for v in bytes.fromhex(hex))+(1.,)
def material(label,rgb,rough,metal=0,bump=0):
    m=bpy.data.materials.new(label)
    m.diffuse_color=col(rgb)
    m.use_nodes=True
    t=m.node_tree
    p=t.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=m.diffuse_color
    p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal
    if bump:
        coord=t.nodes.new('ShaderNodeTexCoord')
        n=t.nodes.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value=1750 if label!='Twill' else 950
        n.inputs['Detail'].default_value=2
        u=t.nodes.new('ShaderNodeBump')
        u.inputs['Strength'].default_value=bump
        u.inputs['Distance'].default_value=.00008
        t.links.new(coord.outputs['Object'],n.inputs['Vector'])
        t.links.new(n.outputs['Fac'],u.inputs['Height'])
        t.links.new(u.outputs['Normal'],p.inputs['Normal'])
    return m
def new(name,d):
    o=bpy.data.objects.new(name,d);C.objects.link(o)
    return o
def mesh(name,v,f,materials,sub=1):
    me=bpy.data.meshes.new(name)
    me.from_pydata(np.array(v,dtype='f')*.001,[],f);me.update()
    for m in materials: me.materials.append(m)
    me.polygons.foreach_set('use_smooth',np.ones(len(f),dtype='bool'))
    o=new(name,me)
    if sub:
        a=o.modifiers.new('Smooth anatomy','SUBSURF')
        a.levels=a.render_levels=sub
        a.subdivision_type='CATMULL_CLARK'
    return o
def wrap(a,b,F):
    for j in range(len(a)):
        k=(j+1)%len(a)
        F.append((a[j],a[k],b[k],b[j]))
def cuff(sign,side):
    ctrl=new('Cuff.'+side,None)
    ctrl.empty_display_size=.025
    def tube(label,seq,mat,wobble=0):
        vs=[];fs=[];n=48;prev=None
        for y,rx,rz in seq:
            ids=[]
            for j in range(n):
                a=tau*j/n
                k=wobble*(1.1*sin(4*a+y*.017)+sin(7*a-y*.016)+.7*sin(2*a+.07*y))
                x=-(rx+k)*cos(a);z=(rz+k)*sin(a)
                x-=sign*max(0,-y-24)*.047
                z-=max(0,-y-30)*.102
                ids.append(len(vs));vs.append((x,y+wobble*1.8*cos(a*2+.03*y),z))
            if prev:wrap(prev,ids,fs)
            prev=ids
        a=mesh(label+'.'+side,vs,fs,[mat],2);a.parent=ctrl
        return a
    tube('Poplin',[(-87,35,29),(-40,34,26),(-19,34,26),(-11,34,26),(-10,34,26),(-10,32,24),(-12,31,23),(-48,31,23)],cotton,.22)
    tube('Cuff stitch',[(-13.6,34.3,26.2),(-13.2,34.55,26.6),(-12.7,34.4,26.3)],stitch,.22)
    tube('Dinner jacket',[(-440,64,57),(-265,56,52),(-222,54,48),(-201,56,49),(-185,51,45),(-164,54,50),(-115,46,41),(-73,45,38),(-42,43,36),(-30,42,35),(-27,42,35),(-27,39,32),(-31,38,31),(-78,40,32)],navy,1)
    tube('Hem',[(-31,42.4,35.3),(-30.2,42.6,35.6),(-29.6,42,35.2)],piping,1)
    for j in range(3):
        # dark four-hole buttons with slim welt
        a=-45-14*j
        center=V((sign*(30+.8*j),a,24-.84*j))
        normal=V((sign*.66,0,.75)).normalized()
        left=V((normal.z,0,-normal.x))
        vs=[];fs=[];prev=None
        for rad,h in [(4,-2),(5.8,.6),(5.9,2),(5.3,2.3),(4.6,2.2),(4.35,1.45),(.05,1.4)]:
            ids=[]
            for k in range(24):
                t=tau*k/24
                ids.append(len(vs))
                vs.append(center+left*(rad*cos(t))+V((0,rad*sin(t),0))+normal*h)
            if prev:wrap(prev,ids,fs)
            prev=ids
        btn=mesh('Horn button.'+side+str(j),vs,fs,[horn],1)
        btn.parent=ctrl
    return ctrl

def shape(w,sg,tips,quality=False):
    # Local coordinates are right-handed with the thumb on the radial side at -X.
    # Build the back and palm as one mesh, with four shared interdigital webs.
    vs=[];fs=[];marks=[];nails=[];nfaces=[]
    def vert(p,hot=0):
        vs.append(p);marks.append(hot)
        return len(vs)-1
    def to_world(p):
        return (w.x+sg*p[0],w.y+p[1],w.z+p[2])
    def bell(a):return exp(-a*a)
    prev=None
    for y,width,th,mid,fan in [(-31,22,16,-1,0),(-24,24,17,-1,0),(-19,25.5,17,0,0),(-5,28,18,0,0),(6,28.5,17.7,0,0),(18,31.8,17.7,.2,.09),(33,36,17.2,1.3,.20),(49,40.5,16.7,3.2,.44),(64,42.7,15.8,5.4,.61),(73,42.4,15,6.75,.84),(80,41.4,14,6.4,1),(86,41.4,12.4,5.3,1),(91,41.4,10.5,4.7,1)]:
        ids=[]
        for j in range(48):
            k=min(j,48-j)
            u=k/12-1
            a=pi*k/24
            top=1 if j<=24 else -1
            x=.966*width*((1-fan)*-cos(a)+fan*u)
            h=(1-u*u)**.36
            digit=(k-3)/6.
            stripe=sin(k*pi/6.)**2
            z=mid-4*u*u+top*th*h*.88
            # soft metacarpal ridges and wrist bones
            if top==1:
                z+=2.7*stripe*bell((y-42)/33)+3.75*stripe*bell((y-77)/9)+.89*bell((x+6-.22*y)/4)*bell((y-32)/29)
                z+=1.9*bell((y-2)/9)*bell((u-.83)/.19)
            else:
                z-=3*bell((y-42)/18)*bell((u+.52)/.28)
            if y>73:
                q=sat((y-73)/18)
                z=(1-q*q)*z+q*q*(mid-3*u*u+top*10*abs(sin(k*pi/6.)))
            yy=y-fan*(u*6+u*u*9+8)+.6*stripe*fan
            # Upper/lower surfaces meet at each finger web.
            if y==91 and j>24 and k%6==0:
                idx=ids[k]
            else: idx=vert((x,yy,z),.45*stripe*bell((y-78)/11)-.12*stripe*bell((y-46)/20)+.025*cos(2*u+y*.3))
            ids.append(idx)
        if prev:wrap(prev,ids,fs)
        prev=ids
    for finger in range(5):
        thumb=finger==0
        if thumb:
            anchor=V((-22,38,-4))
            base=None
            size=10.05
        else:
            j=(finger-1)*6
            seq=list(range(j,j+7))+[(48-j-k)%48 for k in range(5,0,-1)]
            base=[prev[i] for i in seq]
            anchor=sum((V(vs[i]) for i in base),V())/12
            size=[9.20,9.18,8.6,7.45][finger-1]
        tip=V((sg*(tips[finger][0]-w.x),tips[finger][1]-w.y,tips[finger][2]-w.z))
        d=tip-anchor
        long=d.length
        axis=d.normalized()
        side=axis.cross(E).normalized()
        up=side.cross(axis).normalized()
        # Two-link planar IK. Extend the terminal link in a separate DIP arc.
        L=[76,79,85,79,67][finger]
        a=max(long+.12,L)
        bend=sqrt(max(0.,a*a-long*long))*.46
        bend=min(bend,long*.24)
        if thumb:bend*=.44
        hip=anchor+d*.48+up*bend
        mid=anchor+d*.792+up*(bend*.605)
        def loc(q):
            if q<.48:return anchor.lerp(hip,q/.48)
            if q<.792:return hip.lerp(mid,(q-.48)/.312)
            return mid.lerp(tip,(q-.792)/.208)
        def loft(q):
            pos=loc(q)
            f=(loc(q+.094)-loc(q-.094)).normalized()
            if thumb:
                # Thumb nail rolls inward toward index.
                twist=min(1.,q*1.6)*1.0
                x=side*cos(twist)-up*sin(twist)
            else:x=side
            z=x.cross(f).normalized()
            x=f.cross(z).normalized()
            return pos,x,z
        last=base
        start=len(vs)
        lastNail=len(nails)
        for q,r in [(0,1.45),(.09,1.42),(.18,1.34),(.285,1.11),(.36,.926),(.417,.944),(.443,1.013),(.46,.998),(.48,1.058),(.50,.995),(.527,1.027),(.60,.92),(.697,.802),(.765,.854),(.782,.815),(.795,.903),(.836,.849),(.917,.81),(.971,.80),(1.015,.712),(1.06,.51),(1.082,.28),(1.09,.095)]:
            if not thumb and q<.09:continue
            if not thumb and q<=.285:r=1.014-.075*q
            p,x,z=loft(q)
            ids=[]
            for i in range(12):
                angle=i*tau/12
                height=sin(angle)*size*r*(.91 if q>.79 else .96)
                if thumb and q<.32: height*=1.19
                if height>0 and q>.8:height*=.88
                b=p-x*(cos(angle)*size*r)+z*height
                ids.append(vert(tuple(b),.23*bell((q-.48)/.074)+.18*bell((q-.792)/.055)+.27*bell((q-1.02)/.11)+.04*sin(angle*2)))
            if last:wrap(last,ids,fs)
            else:fs.append(tuple(reversed(ids)))
            last=ids
        fs.append(tuple(last))
        # Curved nail plate follows the distal phalanx.
        row=None
        for j in range(8):
            nr=[]
            for i in range(9):
                u=(i-4)/4
                v=j/7.
                q=.813+.229*v+.024*u*u*(1-1.75*v)
                p,x,z=loft(q)
                b=size*(.58 if thumb else .531)*u*(1-.13*abs(v*2-1)**3)
                h=size*(.693-.178*u*u-.124*v**4-.039*abs(v*2-1)**4)
                nr.append(len(nails))
                nails.append(tuple(p+x*b+z*(h+.36)))
            if row is not None:
                for i in range(8):nfaces.append((row[i],row[i+1],nr[i+1],nr[i]))
            row=nr
        # Fit the pad to the current moving key surface, including the slope.
        wanted=tip.z-[6.85,5.83,5.83,5.47,4.85][finger]
        gap=wanted-.18-min(v[2] for v in vs[-72:])
        for index in range(start,len(vs)):
            x,y,z=vs[index]
            alpha=sm((index-start)//12/((len(vs)-start)/12.-6))
            vs[index]=(x,y,z+gap*alpha)
        for index in range(lastNail,len(nails)):
            x,y,z=nails[index]
            nails[index]=(x,y,z+gap)
    if sg<0:
        fs=[face[::-1] for face in fs];nfaces=[face[::-1] for face in nfaces]
    return ([to_world(p) for p in vs],fs,marks,[to_world(p) for p in nails],nfaces)

def build(plan):
    global C,cotton,navy,stitch,piping,horn
    C=bpy.data.collections.new('Performer • Hands')
    bpy.context.scene.collection.children.link(C)
    skin=material('Skin • warm neutral','d19778',.49,0,.25)
    nt=skin.node_tree
    a=nt.nodes.new('ShaderNodeVertexColor');a.layer_name='Complexion'
    p=nt.nodes.get('Principled BSDF')
    nt.links.new(a.outputs['Color'],p.inputs['Base Color'])
    p.inputs['Subsurface Weight'].default_value=.037
    p.inputs['Subsurface Scale'].default_value=.0024
    p.inputs['Specular IOR Level'].default_value=.32
    nail=material('Natural nails','d58072',.356)
    edge=material('Keratin','ebc4ab',.39)
    cotton=material('Poplin','efeee6',.7,0,.14)
    stitch=material('Cuff seam','d4cbbd',.78)
    navy=material('Twill','191f2f',.67,0,.38)
    piping=material('Pressed seam','151b27',.62)
    horn=material('Horn','343339',.3,.13)
    for side,sg in [('L',-1),('R',1)]:
        ctrl=cuff(sg,side)
        for fr,(w,tips) in enumerate(plan[side],1):
            ctrl.location=V(w)*.001
            ctrl.rotation_euler=(0,sg*.033,sg*(.16+(abs(w.x)-96)*.0017))
            ctrl.keyframe_insert(data_path='location',frame=fr)
            ctrl.keyframe_insert(data_path='rotation_euler',frame=fr)
            v,f,marks,n,nf=shape(V(w),sg,tips)
            if fr==1:
                hand=mesh('Hand.'+side,v,f,[skin],2)
                paint=hand.data.color_attributes.new(name='Complexion',domain='POINT',type='FLOAT_COLOR')
                base=V(col('bf8263')[:3]);red=V(col('994733')[:3])
                for k,intensity in enumerate(marks):
                    paint.data[k].color=(*base.lerp(red,intensity),1.)
                plate=mesh('Nails.'+side,n,nf,[nail,edge],1)
                for poly in plate.data.polygons:
                    if poly.index%56>=48:poly.material_index=1
                mod=plate.modifiers.new('Nail thickness','SOLIDIFY')
                mod.thickness=.00038
            for o,verts in [(hand,v),(plate,n)]:
                if fr==1:
                    o.shape_key_add(name='Basis',from_mix=False)
                    keys=o.data.shape_keys
                    keys.use_relative=False
                else:
                    k=o.shape_key_add(name='Pose %03d'%fr,from_mix=False)
                    k.data.foreach_set('co',(np.asarray(verts,dtype='f')*.001).ravel())
                    k.interpolation='KEY_LINEAR'
                if fr==1 or fr==len(plan[side]):
                    keys=o.data.shape_keys
                    keys.eval_time=(fr-1)*10.
                    keys.keyframe_insert(data_path='eval_time',frame=fr)
        for o in [hand,plate]:
            keys=o.data.shape_keys
            for layer in keys.animation_data.action.layers:
                for strip in layer.strips:
                    for bag in strip.channelbags:
                        for fc in bag.fcurves:
                            for kp in fc.keyframe_points:kp.interpolation='LINEAR'
        print('Animated',side,flush=True)

