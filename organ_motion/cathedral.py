"""Gothic west gallery, autonomous geometry at +50 m. Camera only, no scene switches."""
from math import sin,cos,pi,sqrt,tau
from mathutils import Vector
import bpy, random

def build():
    C=bpy.data.collections.new('Cathedral')
    bpy.context.scene.collection.children.link(C)
    rand=random.Random(578)
    def new(name,data,p=(0,0,0)):
        o=bpy.data.objects.new('West.'+name,data)
        C.objects.link(o)
        o.location=Vector(p)+Vector((50,0,0))
        return o
    def mat(n,rgb,met=0,rough=.55,emit=0):
        m=bpy.data.materials.new('West.'+n)
        m.use_nodes=True
        sh=m.node_tree.nodes.get('Principled BSDF')
        m.diffuse_color=(*rgb,1)
        for key,val in [('Base Color',(*rgb,1)),('Roughness',rough),('Metallic',met),('Emission Color',(*rgb,1)),('Emission Strength',emit)]:
            sh.inputs[key].default_value=val
        return m
    stone=mat('Limestone',(.39,.309,.215))
    shade=mat('Sandstone',(.21,.15,.105))
    ivory=mat('Carving',(.54,.43,.29))
    oak=mat('Oak',(.135,.045,.016),0,.37)
    dark=mat('Walnut',(.051,.018,.009),0,.44)
    gilt=mat('Burnished gold',(.89,.44,.095),.54,.26,.075)
    pl=mat('Tin',(.52,.54,.57),.68,.215)
    soot=mat('Recess',(.009,.006,.005))
    lead=mat('Lead',(.026,.025,.024),.52)
    tile=mat('Slate',(.087,.084,.079),.22,.26)
    glass=[mat('Vitreous'+str(i),co,.05,.33,2.4) for i,co in enumerate(
        [(.008,.04,.62),(.013,.20,.6),(.016,.25,.42),(.55,.018,.018),(.96,.34,.022),(.87,.68,.39),(.28,.032,.10)])]
    fire=mat('Candle',(.98,.53,.17),0,.55,6)
    # Continuous reflected stripes on the cylindrical pipes model tall clerestory windows.
    tree=pl.node_tree
    def nod(kind):return tree.nodes.new('ShaderNode'+kind)
    g=nod('NewGeometry'); sep=nod('SeparateXYZ'); ramp=nod('ValToRGB')
    v=nod('Math'); v.operation='MULTIPLY_ADD';v.inputs[1].default_value=.5;v.inputs[2].default_value=.5
    tree.links.new(g.outputs['Normal'],sep.inputs[0])
    tree.links.new(sep.outputs[0],v.inputs[0]);tree.links.new(v.outputs[0],ramp.inputs[0])
    for e in ramp.color_ramp.elements:e.color=(.035,.026,.022,1)
    for p,x in [(.09,.13),(.13,.8),(.155,.17),(.18,.52),(.28,.09),(.36,.044),(.5,.028),(.585,.08),(.61,.7),(.63,.075),(.68,.095),(.8,.49),(.86,.066),(.92,.31)]:
        e=ramp.color_ramp.elements.new(p);e.color=(x,x*.945,x*.81,1)
    tree.links.new(ramp.outputs[0],tree.nodes.get('Principled BSDF').inputs['Emission Color'])
    tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=.62
    batches={}; lines={}
    def mesh(m,vs,fs,smooth=False):
        a,b,c=batches.setdefault(m,([],[],[]))
        n=len(a);a.extend(vs)
        for f in fs:b.append(tuple(n+i for i in f));c.append(smooth)
    def panel(m,vs):
        mesh(m,vs,[tuple(range(len(vs)))])
    def box(m,x,y,z,w,d,h):
        mesh(m,[(x+i*w*.5,y+j*d*.5,z+k*h*.5) for k in [-1,1] for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],
             [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    def lathe(m,x,y,rz,n=16):
        vs=[(x+r*cos(k*tau/n),y+r*sin(k*tau/n),z) for z,r in rz for k in range(n)]
        fs=[(i+k,i+(k+1)%n,i+(k+1)%n+n,i+k+n) for i in range(0,len(vs)-n,n) for k in range(n)]
        mesh(m,vs,fs,True)
    def line(m,r,pts,closed=False):
        key=(m,r)
        if key not in lines:
            d=bpy.data.curves.new(m.name+' moulding','CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=1
            new('Tracery',d);lines[key]=d
        sp=lines[key].splines.new('POLY');sp.points.add(len(pts)-1)
        sp.points.foreach_set('co',[v for p in pts for v in (*p,1.)])
        sp.use_cyclic_u=closed
    def ring(m,r,x,y,z,R):
        line(m,r,[(x+R*cos(k*tau/56),y,z+R*sin(k*tau/56)) for k in range(56)],True)
    def ogive(w,h,n=32):
        return [(i*w/(n/2),h*sqrt(max(0.,1-((abs(i)/(n/2)+.48)/1.48)**2))/sqrt(1-(.48/1.48)**2)) for i in range(-n//2,n//2+1)]
    def arch(x,y,z,w,h,side=False):
        for offset,thick,m in [(0,.105,shade),(.093,.078,ivory),(.192,.096,stone),(.3,.054,ivory),(.375,.085,shade)]:
            pts=[(x,y+a,z+b) if side else (x+a,y,z+b) for a,b in ogive(w+offset,h+offset)]
            line(m,thick,pts)
    def lancet(x,y,base,top,width,side=False):
        def xyz(a,b,f=0):return (x-f*(1 if x>0 else -1),y+a,b) if side else (x+a,y-f,b)
        h=width*1.5; b=top-h
        for s in [-1,1]:line(ivory,.075,[xyz(width*s,base),xyz(width*s,b)])
        line(ivory,.086,[xyz(a,b+d) for a,d in ogive(width,h)])
        for col in range(6):
            a=width*(col/3-1); q=width/3
            for row in range(14):
                vs=[]
                for di,dj in [(0,0),(1,0),(1,1),(0,1)]:
                    u=a+q*di
                    t=h*sqrt(max(0.,1-((abs(u)/width+.48)/1.48)**2))/sqrt(1-(.48/1.48)**2)
                    vs.append(xyz(u,base+(b+t-base)*(row+dj)/14))
                color=rand.choice([0,1,2,0,3,6]) if col not in (0,5) else [4,0,5][row%3]
                panel(glass[color],vs);line(lead,.014,vs,True)
        for col in [-1,1]:
            a=width/3*col
            line(stone,.043,[xyz(a,base,.05),xyz(a,b+.7*h,.05)])
    # Nave and deep, repeating pointed ribs.
    box(tile,0,-7,-.16,24,30,.32)
    box(shade,0,2.78,8.2,24,.38,16.4)
    box(shade,0,-7,16.44,24,30,.3)
    for s in [-1,1]:
        box(shade,s*9.85,-7,8, .5,28,16)
        for j in range(5):
            y=1.42-4.75*j;x=s*6.7
            lathe(stone,x,y,[(0,.64),(.56,.64),(.68,.5),(1,.43),(8.16,.43),(8.4,.55),(8.58,.63)],20)
            for k in range(9):
                dx=.435*cos(k*tau/9);dy=.435*sin(k*tau/9)
                lathe(ivory if k%2 else stone,x+dx,y+dy,[(.46,.139),(8.18,.139),(8.29,.193),(8.42,.2)],12)
            for z in (.54,.8,8,8.35,8.58):
                lathe(ivory,x,y,[(z-.07,.51),(z-.04,.66),(z+.065,.66),(z+.095,.52)])
            if j<4:
                arch(x,y-2.375,8.4,2.12,4.05,True)
                lancet(9.48*s,y-2.375,1.6,10.1,1.37,True)
                for a in [-1,1]:
                    line(stone,.12,[(x*(1-t*t),y-2.375+a*2.375*(1-t*t),8.5+7.23*t) for t in [k/20 for k in range(21)]])
        for mid in (3.77,5.24):lancet(mid*s,2.21,3.1,12.37-(mid-3.77)*1.1,.61)
        for k in range(7):box(oak,3.42*s,-2.05-k*1.43,.495,3.71,.135,.91)
    for j in range(5):arch(0,1.42-j*4.75,8.4,6.26,7.15)
    # Radiating jewel panes and carved quatrefoils.
    Z=11.72
    for i in range(16):
        t=i*tau/16
        for row,(a,b) in enumerate(zip([.055,.44,.52,1.17,1.89,2.21],[.44,.52,1.17,1.89,2.21,2.42])):
            for u in (0,1):
                vs=[(r*cos(t+k*pi/16),2.14,Z+r*sin(t+k*pi/16)) for r,k in [(a,u),(b,u),(b,u+1),(a,u+1)]]
                panel(glass[([4,5],[3,6],[0,2,1,0],[1,3,6,2],[3,4,0,2],[0,1])[row][(i+u)%([2,2,4,4,4,2][row])]],vs)
                line(lead,.015,vs,True)
        line(stone,.045,[(q*cos(t),2.03,Z+q*sin(t)) for q in (.45,2.4)])
        line(ivory,.036,[(1.37*cos(t+pi/16)+.28*cos(k*tau/32)*cos(t+pi/16)+.77*sin(k*tau/32)*sin(t+pi/16),1.974,Z+1.37*sin(t+pi/16)+.28*cos(k*tau/32)*sin(t+pi/16)-.77*sin(k*tau/32)*cos(t+pi/16)) for k in range(32)],True)
    for r,w,m in [(.47,.07,ivory),(2.17,.05,ivory),(2.4,.08,ivory),(2.53,.1,stone),(2.69,.072,ivory)]:ring(m,w,0,2.02,Z,r)
    # Organ gallery, front pipe feet, mouths and chased crowns.
    box(dark,0,.25,1.63,11.91,3.22,3.25)
    for i in range(-10,11):
        x=i*.546;box(oak,x,-1.402,1.5,.504,.116,2.8)
        box(dark,x,-1.469,1.56,.393,.04,2.41)
        for s in [-1,1]:box(gilt,x+s*.228,-1.501,1.55,.019,.034,2.68)
        line(oak,.031,[(x+.168*cos(a*pi/18),-1.507,1.5+1.07*sin(a*pi/18)) for a in range(36)],True)
        for height in [.53,2.46]:
            box(oak,x,-1.55,height,.482,.045,.085)
        for height in [.358,2.548]:
            box(gilt,x,-1.58,height,.482,.045,.022)
    for count in range(3):
        box(dark,0,-1.63-count*.275,.096*(3-count),5.91+.4*count,.35,.192*(3-count))
        box(gilt,0,-1.821-count*.275,.192*(3-count)-.047,5.94+.4*count,.019,.023)
    for z,d,h,m in [(0.22,3.86,.33,oak),(2.69,3.39,.145,gilt),(2.84,3.63,.26,oak),(3,3.69,.058,gilt),(3.17,3.9,.23,dark)]:
        box(m,0,.24,z,12.24,d,h)
    def section(x,y,z,w,h,n,bow,slope):
        box(soot,x,y+.47,z+h*.5,w,.67,h)
        step=w/n
        for i in range(n):
            q=(i+.5)*2/n-1;u=x+q*w*.5
            yy=y-bow*sqrt(1-q*q)
            r=step*.466; top=z+h-.14+slope*q
            mouth=z+.36+1.75*r+.31*(1-abs(q))
            lathe(pl,u,yy,[(z,.19*r),(mouth-.055,r),(mouth,r),(top,r)],24)
            box(soot,u,yy-r,mouth,r*1.04,.008,r*.72)
            for dz in [-.44,.43]:box(gilt,u,yy-r-.006,mouth+dz*r,r*1.13,.013,r*.093)
            for a in (.13,.29):lathe(gilt,u,yy,[(top-a,r*1.024),(top-a+.026,r*1.024)])
        for s in [-1,1]:
            u=x+s*w*.5;H=h+s*slope
            box(oak,u,y,z+H/2,.119,.49,H)
            line(gilt,.029,[(u,y-.256,z),(u,y-.256,z+H)])
            lathe(gilt,u,y,[(z+H,.102),(z+H+.22,.074),(z+H+.27,.123),(z+H+.32,.074),(z+H+.71,.001)])
        for base,tilt in [(z,0),(z+h,slope)]:
            for dz,m,r in [(-.167,gilt,.033),(-.064,oak,.103),(.048,gilt,.04),(.127,dark,.048),(.197,gilt,.03)]:
                line(m,r,[(x+q*w*.5,y-.195-bow*sqrt(max(0,1-q*q)),base+dz+tilt*q) for q in [(k-20)/20 for k in range(41)]])
        for i in range(n):
            q=(i+.5)*2/n-1;u=x+q*w*.5;yy=y-.21-bow*sqrt(1-q*q);v=z+h+q*slope-.185
            line(gilt,.024,[(u+step*.47*cos(t),yy,v-.18+.185*sin(t)) for t in [a*pi/12 for a in range(24)]],True)
    section(0,-.27,3.36,2.1,5.42,9,.66,0)
    for s in (-1,1):
        section(2.19*s,-.14,3.36,2.24,3.995,19,.02,-.72*s)
        section(4.00*s,-.42,3.36,1.35,4.77,7,.48,0)
        section(5.31*s,-.21,3.36,1.24,3.57,11,.04,-.59*s)
        section(1.39*s,-1.295,3.28,1.30,1.68,11,.125,-.35*s)
    section(0,-1.47,3.28,1.47,2.37,9,.32,0)
    for m,(vs,fs,flags) in batches.items():
        data=bpy.data.meshes.new(m.name);data.from_pydata(vs,[],fs);data.update()
        data.materials.append(m);data.polygons.foreach_set('use_smooth',flags)
        new(m.name,data)
    for (m,r),data in lines.items():data.materials.append(m)
    def orient(o,p):o.rotation_euler=(Vector(p)+Vector((50,0,0))-o.location).to_track_quat('-Z','Y').to_euler()
    def light(p,to,w,c,s):
        l=bpy.data.lights.new('West light','AREA');l.energy=w*.51;l.color=c;l.shape='DISK';l.size=s
        l.use_custom_distance=True;l.cutoff_distance=24
        orient(new('Light',l,p),to)
    light((-4,-6,9),(0,0,4.55),1490,(1,.704,.43),5)
    light((5,-4,6),(0,0,5),1030,(.63,.78,1),4)
    light((0,-5,11),(0,.2,12),1180,(1,.79,.56),5)
    light((0,-7,2),(0,-.7,4),264,(1,.58,.33),3)
    light((0,-10,6),(0,-7,12),1570,(.58,.71,.97),5)
    d=bpy.data.cameras.new('West Gallery');d.lens=25.5;d.clip_end=35
    cam=new('Gallery camera',d)
    for f,p,t in [(247,(-.86,-18.97,1.56),(0,0,6.28)),(300,(-.47,-17.03,1.75),(0,0,6.91))]:
        cam.location=(p[0]+50,p[1],p[2]);orient(cam,t);cam.keyframe_insert(data_path='location',frame=f);cam.keyframe_insert(data_path='rotation_euler',frame=f)
    return cam
