"""Stone west gallery and doors, built in metres."""
from math import pi,sin,cos,tau
import bpy

def build():
    C=bpy.data.collections['Cathedral']
    batches={}
    def material(name,h,rough=.64,metal=0):
        m=bpy.data.materials.new('Gallery • '+name)
        col=tuple((v/255.)**2.2 for v in bytes.fromhex(h))+(1.,)
        m.diffuse_color=col;m.use_nodes=True
        t=m.node_tree
        p=t.nodes.get('Principled BSDF')
        p.inputs['Base Color'].default_value=col
        p.inputs['Roughness'].default_value=rough
        p.inputs['Metallic'].default_value=metal
        if rough>.5:
            co=t.nodes.new('ShaderNodeTexCoord')
            noise=t.nodes.new('ShaderNodeTexNoise')
            noise.inputs['Scale'].default_value=4.5
            noise.inputs['Detail'].default_value=5.
            ramp=t.nodes.new('ShaderNodeValToRGB')
            for e,b in zip(ramp.color_ramp.elements,[.68,1.14]):
                e.color=tuple(v*b for v in col[:3])+(1,)
            t.links.new(co.outputs['Object'],noise.inputs[0])
            t.links.new(noise.outputs['Fac'],ramp.inputs[0])
            t.links.new(ramp.outputs[0],p.inputs['Base Color'])
        batches[m]=([],[],[])
        return m
    stone=material('Caen stone','daccb1')
    bro=material('Honed limestone','f2e9d8')
    low=material('Aged limestone','af9c7f')
    gold=material('Warm brass','b18546',.32,.65)
    oak=material('Dark oak','45271b')
    grain=material('Honey oak','75472d')
    soot=material('Recess','261812')
    def loft(m,x,y,rows,smooth):
        v,f,s=batches[m]
        n=len(rows[0])
        a=len(v)
        for row in rows:
            v.extend((x+u,y+w,z) for u,w,z in row)
        for i in range(len(rows)-1):
            for j in range(n):
                l=a+i*n+j;r=a+i*n+(j+1)%n
                f.append((l,r,r+n,l+n));s.append(smooth)
        f.extend([tuple(reversed(range(a,a+n))),tuple(range(len(v)-n,len(v)))])
        s.extend([False,False])
    def box(m,x,y,z,w,d,h):
        e=min(.009,min(w,d,h)*.155)
        rows=[]
        for dz,b in [(-h/2,e),(-h/2+e,0),(h/2-e,0),(h/2,e)]:
            l=w/2-b;r=d/2-b
            rows.append([(x1,y1,z+dz) for x1,y1 in [(-l+e,-r),(l-e,-r),(l,-r+e),(l,r-e),(l-e,r),(-l+e,r),(-l,r-e),(-l,-r+e)]])
        loft(m,x,y,rows,False)
    def turn(m,x,y,z,profile,n=28):
        loft(m,x,y,[[(r*cos(i*tau/n),r*sin(i*tau/n),h+z) for i in range(n)] for h,r in profile],True)
    # Gallery foundation, soffit fields, string courses and closely spaced dentils.
    box(stone,0,-1.775,4.75,12,3.55,.48)
    for z,d,h,m in [(4.43,3.48,.12,stone),(4.51,3.58,.06,bro),(4.568,3.57,.06,low),
                    (4.633,3.60,.08,bro),(4.75,3.56,.17,stone),(4.86,3.64,.052,bro),
                    (4.92,3.69,.07,stone),(4.977,3.71,.046,bro)]:
        box(m,0,-.05-d*.5,z,12,d,h)
    for i in range(-31,32):box(bro,i*.19,-3.635,4.808,.108,.112,.099)
    for x in [-4.9,-2.45,0,2.45,4.9]:
        box(low,x,-3.62,4.72,2.22,.035,.087)
        box(stone,x,-3.642,4.72,2.15,.024,.059)
        box(bro,x,-1.72,4.341,.17,3.28,.09)
    # Balustrade with engaged piers on the supporting column axes.
    y=-3.457
    for z,w,h,m in [(5.048,.32,.096,stone),(5.115,.29,.043,bro),
                    (5.75,.232,.063,stone),(5.794,.278,.037,bro),
                    (5.837,.30,.056,stone),(5.883,.34,.034,bro)]:
        box(m,0,y,z,12,w,h)
    piers=[-5.78,-4.13,-2.45,0,2.45,4.13,5.78]
    for x in piers:
        for z,w,h,m in [(5.11,.413,.22,stone),(5.234,.37,.036,bro),
                         (5.481,.319,.46,stone),(5.718,.377,.055,bro),
                         (5.768,.406,.054,stone),(5.853,.44,.113,bro)]:
            box(m,x,y,z,w,w,h)
        box(low,x,y-.16,5.47,.213,.018,.336)
        box(bro,x,y-.172,5.47,.185,.018,.308)
    for a,b in zip(piers,piers[1:]):
        N=8 if b-a>2 else 5
        for i in range(N):
            x=a+.194+(i+.5)*(b-a-.388)/N
            box(bro,x,y,5.155,.172,.176,.052)
            turn(bro,x,y,5.17,[(0,.077),(.018,.075),(.027,.08),(.038,.077),(.049,.051),
                 (.067,.048),(.086,.06),(.134,.089),(.166,.092),(.198,.085),(.229,.068),
                 (.265,.053),(.31,.041),(.35,.036),(.39,.036),(.41,.042),(.416,.051),
                 (.433,.052),(.439,.046),(.46,.059),(.481,.08),(.5,.081)],20)
            box(bro,x,y,5.692,.171,.17,.056)
    # Main shafts, torus bases, capitals and abaci.
    for x in [-2.45,2.45]:
        y=-3.05
        for z,w,h,m in [(.093,1.074,.186,low),(.214,1.007,.065,bro),(.365,.89,.25,stone),
                         (.53,.96,.082,bro),(4.102,1.02,.102,bro),(4.235,1.147,.19,stone),(4.351,1.22,.071,bro)]:
            box(m,x,y,z,w,w,h)
        turn(bro,x,y,.566,[(0,.45),(.033,.451),(.064,.403),(.099,.393),(.117,.408),
             (.14,.412),(.175,.393),(.2,.35),(.243,.336)],48)
        turn(stone,x,y,.80,[(0,.344),(.05,.332),(.44,.331),(1.1,.327),(1.88,.311),(2.74,.284),(2.8,.303)],64)
        turn(bro,x,y,3.57,[(0,.299),(.02,.326),(.052,.329),(.083,.298),(.14,.295),(.16,.314),
             (.20,.325),(.24,.347),(.28,.398),(.34,.45),(.39,.468),(.412,.476),(.429,.451),(.49,.478)],48)
        for i in range(20):
            a=i*tau/20
            turn(stone,x+.335*cos(a),y+.335*sin(a),3.73,[(0,.003),(.08,.03),(.172,.047),(.23,.02)],10)
    # Recessed doors with fielded panels.
    box(soot,0,-.106,1.707,3.05,.14,3.415)
    for sign in [-1,1]:
        box(stone,sign*1.555,-.176,1.763,.229,.368,3.525)
        box(bro,sign*1.413,-.228,1.733,.067,.312,3.452)
        box(oak,sign*.686,-.185,1.68,1.355,.095,3.36)
        for u in [.353,1.012]:
            for z,h in [(.53,.696),(1.36,.714),(2.481,1.29)]:
                for m,w,d,q in [(grain,.556,.24,0),(soot,.501,.25,.055),(grain,.46,.26,.096),(oak,.42,.27,.136)]:
                    box(m,sign*u,-d,z,w,.025,h-q)
        box(gold,sign*.109,-.298,1.117,.062,.03,.224)
        turn(gold,sign*.109,-.331,1.106,[(0,.015),(.021,.043),(.044,.04),(.066,.012)],18)
    for z,w,d,h,m in [(3.477,3.49,.403,.155,bro),(3.62,3.35,.364,.165,stone),
                        (3.724,3.568,.45,.066,bro),(3.8,3.71,.512,.091,stone)]:
        box(m,0,-d/2,z,w,d,h)
    for m,(v,f,s) in batches.items():
        d=bpy.data.meshes.new(m.name)
        d.from_pydata(v,[],f)
        d.materials.append(m)
        d.polygons.foreach_set('use_smooth',s)
        d.update()
        o=bpy.data.objects.new(m.name,d)
        C.objects.link(o)
        o.location=(50,0,0)
