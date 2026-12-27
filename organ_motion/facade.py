"""Five-tower west organ. Metres, normal of facade towards -Y. No lights or camera."""
import bpy
from math import tau, pi, sqrt, sin, cos, exp
from mathutils import Vector

def build():
    collection=bpy.data.collections['Cathedral']
    batches={}
    def material(name,rgb,metal=.0,rough=.4,glow=.0):
        m=bpy.data.materials.new('Orgue | '+name)
        m.use_nodes=True
        sh=m.node_tree.nodes.get('Principled BSDF')
        m.diffuse_color=(*rgb,1)
        for k,v in [('Base Color',(*rgb,1)),('Roughness',rough),('Metallic',metal),
                    ('Emission Color',(*rgb,1)),('Emission Strength',glow)]:
            sh.inputs[k].default_value=v
        batches[m]=[[],[],[]]
        return m
    wood=material('French walnut',(.163,.048,.014),.02,.37,.045)
    recess=material('Dark oak',(.047,.012,.005),.02,.43,.045)
    fruit=material('Marquetry',(.293,.093,.025),0,.32,.046)
    gold=material('Aged leaf',(.61,.285,.067),.65,.29,.092)
    hi=material('Chased rim',(.97,.54,.15),.6,.238,.128)
    tin=material('Hammered tin',(.47,.49,.515),.79,.207)
    lip=material('Lead',(.205,.20,.19),.46,.33)
    void=material('Voicing slit',(.0032,.0026,.0019),0,.78)
    warm=material('Amber niche',(.72,.22,.038),.0,.44,.76)
    lamp=material('Amber reflection',(1.,.56,.17),.0,.35,2.3)
    ivory=material('Bone',(.74,.59,.38),.0,.4,.36)
    # Broad/narrow bands of clerestory reflections supplement scene specular highlights.
    T=tin.node_tree
    def node(id,loc):
        n=T.nodes.new('ShaderNode'+id);n.location=loc;return n
    normal=node('NewGeometry',(-1150,120))
    sep=node('SeparateXYZ',(-950,120))
    scale=node('Math',(-720,120));scale.operation='MULTIPLY_ADD'
    scale.inputs[1].default_value=.5;scale.inputs[2].default_value=.5
    ramp=node('ValToRGB',(-460,120))
    T.links.new(normal.outputs['Normal'],sep.inputs[0])
    T.links.new(sep.outputs[0],scale.inputs[0]);T.links.new(scale.outputs[0],ramp.inputs[0])
    for e in ramp.color_ramp.elements:e.color=(.016,.013,.011,1)
    for p,q,t in [(.055,.047,1),(.11,.18,.89),(.138,.75,.93),(.153,.2,.93),
                  (.188,.32,.92),(.23,.044,.85),(.35,.103,.9),(.453,.036,.92),
                  (.506,.065,.98),(.53,.33,.97),(.55,.26,1),(.565,.86,1.05),
                  (.594,.095,1.07),(.68,.039,.96),(.745,.14,.9),(.798,.49,.82),
                  (.853,.105,.87),(.91,.022,.92),(.945,.111,.77)]:
        e=ramp.color_ramp.elements.new(p);e.color=(q,q*sqrt(t),q*t,1)
    sh=T.nodes.get('Principled BSDF')
    T.links.new(ramp.outputs[0],sh.inputs['Emission Color']);sh.inputs['Emission Strength'].default_value=.74
    for m in (wood,recess,fruit):
        T=m.node_tree
        tex=node('TexCoord',(-1180,180));mul=node('VectorMath',(-965,180));mul.operation='MULTIPLY'
        mul.inputs[1].default_value=(19,15,.83)
        n=node('TexNoise',(-743,180));n.inputs['Scale'].default_value=3.2;n.inputs['Detail'].default_value=3
        r=node('ValToRGB',(-486,180))
        for el,v,x in zip(r.color_ramp.elements,(.54,1.37),(.27,.72)):
            el.position=x;el.color=(*(v*k for k in m.diffuse_color[:3]),1)
        T.links.new(tex.outputs['Object'],mul.inputs[0]);T.links.new(mul.outputs[0],n.inputs['Vector'])
        T.links.new(n.outputs['Fac'],r.inputs[0]);T.links.new(r.outputs['Color'],T.nodes.get('Principled BSDF').inputs['Base Color'])

    def mesh(m,vs,fs,s=False):
        a,b,c=batches[m];off=len(a);a.extend(vs)
        for f in fs:b.append(tuple(i+off for i in f));c.append(s)
    cube=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    def box(m,x,y,z,w,d,h):
        mesh(m,[(x+i*w/2,y+j*d/2,z+k*h/2) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],cube)
    def strip(m,rows,cycle=True,smooth=True):
        n=len(rows[0])
        mesh(m,[p for row in rows for p in row],
             [(i+k,i+(k+1)%n,i+n+(k+1)%n,i+n+k) for i in range(0,(len(rows)-1)*n,n)
              for k in range(n if cycle else n-1)],smooth)
    def turn(m,x,y,rz,n=16):
        strip(m,[[(x+r*cos(i*tau/n),y+r*sin(i*tau/n),z) for i in range(n)] for z,r in rz])
    def vine(m,pts,r,n=6):
        rows=[]
        for i,pt in enumerate(pts):
            t=(Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(0,i-1)])).normalized()
            a=t.cross(Vector((0,1,0))).normalized();b=t.cross(a)
            rows.append([tuple(Vector(pt)+r*(a*cos(tau*k/n)+b*sin(tau*k/n))) for k in range(n)])
        strip(m,rows)
    def leaf(x,y,z,dx,dz,w,mt):
        L=max(.00001,sqrt(dx*dx+dz*dz));u=-dz/L;v=dx/L
        rows=[]
        for t in [0,.25,.54,.78,.98,1]:
            r=w*(.025+sin(t*pi)**.78)
            a=x+t*dx+sin(t*pi)*w*.49*u;b=z+t*dz+sin(t*pi)*w*.49*v
            rows.append([(a+k*r*u,y-r*h,b+k*r*v) for k,h in [(1,.02),(0,.91),(-1,.02),(0,-.2)]])
        strip(mt,rows,True,False)
    def flourish(x,y,z,w,h,direction=1):
        # Paired volutes, curled acanthus lobes and a central spear.
        for s in (-1,1):
            pts=[]
            for k in range(23):
                a=k/22;ang=-pi*.54+tau*1.17*a;rr=1-.88*a
                pts.append((x+w*s*(.241+.216*rr*cos(ang)),y-.013*sin(pi*a),z+direction*h*(.525+.402*rr*sin(ang))))
            vine(gold,pts,.012 if w>.29 else .008)
            for j in (1,4,7,11):
                X,Y,Z=pts[j];u=(j-5)*.256
                leaf(X,Y-.006,Z,w*s*.134*cos(u),direction*h*.202*sin(u),w*.058,hi if j%2 else gold)
            leaf(x,y-.012,z+.07*h*direction,w*.179*s,.51*h*direction,.064*w,gold)
        leaf(x,y-.019,z,0,h*.954*direction,w*.076,hi)
    def pipe(x,y,b,t,r,delta):
        n=28 if r>.052 else 18
        mouth=b+.155+2.13*r+delta
        turn(tin,x,y,[(b,.22*r),(mouth-.24*r,.99*r),(mouth-.14*r,r),(t,r)],n)
        turn(lip,x,y,[(mouth-.27*r,1.035*r),(mouth-.16*r,1.035*r)],n)
        turn(tin,x,y,[(mouth-.22*r,1.04*r),(mouth-.185*r,1.04*r)],n)
        for dh in (.4,1.73,1.91):
            turn(lip,x,y,[(t-dh*r,r*1.008),(t-(dh-.048)*r,r*1.008)],n)
        z=mouth
        def face(m,y0,a,b,w0,w1):
            mesh(m,[(x-w0*r,y-y0*r,z+a*r),(x+w0*r,y-y0*r,z+a*r),
                    (x+w1*r,y-y0*r,z+b*r),(x-w1*r,y-y0*r,z+b*r)],[(0,1,2,3)])
        face(void,1.02,-.15,.46,.607,.593)
        face(lip,1.027,.448,.58,.68,.63)
        face(lip,1.015,.58,1.18,.566,.052)
        face(ivory,1.04,-.202,-.142,.65,.676)
    def molding(x,y,z,w,bow,tilt,k):
        for m,off,dep,rad in [(recess,-.124,.02,.064),(hi,-.063,.012,.018),
              (wood,.005,0,.054),(fruit,.062,.029,.026),(gold,.103,.045,.024),
              (recess,.148,.057,.038),(hi,.184,.064,.013)]:
            line=[]
            for i in range(29):
                q=i/14-1
                line.append((x+q*w*.5,y-bow*sqrt(max(0,1-q*q))-dep,z+off*k+q*tilt))
            vine(m,line,rad,8)
    def tower(x,y,b,t,w,bow,n,tilt=0,secondary=False):
        step=(w-.074)/n;r=step*.443
        Y=y-.115;depth=-.465-y
        box(void,x,y+depth*.5,(b+t)/2,w,depth,t-b-.13-2*abs(tilt))
        for i in range(n):
            q=2*(i+.5)/n-1
            cy=y-bow*sqrt(1-q*q);cx=x+step*(i-(n-1)*.5)
            top=t+tilt*q-.074-((.14 if secondary else .29)*q*q if bow else .0)
            pipe(cx,cy,b-.07,top,r,(.11 if secondary else .21)*(1-abs(q)))
        for z,h,slope in [(b,-1,0),(t,1,tilt)]:
            molding(x,Y,z,w,bow,slope,h)
            for j in range(12):
                q=(j+.5)/6-1
                box(wood,x+q*w/2,Y-bow*sqrt(1-q*q)+.105,z+h*.047+q*slope,w/11.9,.165,.22)
        for s in [-1,1]:
            v=x+s*(w/2-.008);H=t+s*tilt
            box(wood,v,y+.046,(b+H)/2,.092,.336,H-b+.238)
            box(gold,v,y-.13,(b+H)/2,.036,.028,H-b)
            for sg in [-1,1]:box(fruit,v+sg*.033,y-.132,(b+H)/2,.013,.021,H-b)
            for j in range(4):
                z=b+.126+j*.078
                turn(gold,v,y-.134,[(z,.024),(z+.034,.057),(z+.066,.024)],10)
            turn(gold,v,y-.062,[(H+.1,.054),(H+.23,.045),(H+.265,.071),(H+.316,.036),(H+.477,.001)])
        N=max(2,round(w/.265))
        for i in range(N):
            q=(i+.5)*2/N-1
            flourish(x+q*w*.5,Y-.025-bow*sqrt(1-q*q),t+q*tilt-.017,w/N*.98,
                     (.235 if secondary else .325)+q*q*.21,-1)
        if bow:
            for i in range(5):
                q=(i-2)*.385
                flourish(x+q*w/2,Y-.02-bow*sqrt(1-q*q),t+.15,w*.205,
                         (.266 if secondary else .454)*(.95-.42*abs(q)))
            v=Y-bow-.047
            turn(gold,x,v,[(t+.14,.081),(t+.19,.105),(t+.23,.056),(t+.36,.075),(t+.434,.037),(t+.573,.006)])
            for s in [-1,1]:leaf(x,v-.037,t+.278,s*w*.14,.19,.047,hi)
            for i in range(N):
                q=(i+.5)*2/N-1
                flourish(x+q*w*.5,Y-.003-bow*sqrt(1-q*q),b-.12,w/N,.247,-1)
    # Tiered oak base and the central illuminated recess.
    box(recess,0,-.76,5.972,6.954,.62,1.94)
    for z,w,d,h,mt in [(5.068,7.12,1.43,.136,recess),(5.164,7.08,1.316,.058,fruit),
                       (5.222,7.02,1.27,.046,gold),(6.515,6.92,.95,.26,wood),(6.642,6.97,.99,.041,hi)]:
        box(mt,0,-.457-d/2,z,w,d,h)
    for s in [-1,1]:
        for j in range(6):
            x=s*(1.284+.386*j)
            box(wood,x,-1.274,5.883,.358,.39,1.293)
            box(recess,x,-1.481,5.877,.257,.039,1.07)
            for k in [-1,1]:box(fruit,x+.135*k,-1.51,5.877,.017,.022,1.104)
            flourish(x,-1.521,6.356,.214,.377,-1)
            flourish(x,-1.521,5.412,.214,.377,1)
        box(recess,s*.953,-1.379,5.924,.25,.609,1.66)
        for k in [-1,1]:box(gold,s*.951+.088*k,-1.69,5.895,.024,.035,1.34)
    box(warm,0,-1.17,5.952,1.67,.096,1.321)
    for i in range(15):box(fruit,(i-7)*.109,-1.226,5.911,.009,.021,1.17)
    box(wood,0,-1.382,5.529,1.694,.57,.54)
    for j in range(3):
        z=5.822+.088*j;y=-1.665+.08*j
        box(recess,0,y,z,1.514,.278,.064)
        for i in range(36):
            u=(i-17.5)*.0344;box(ivory,u,y-.057,z+.041,.033,.142,.023)
            if i%7 in (0,1,3,4,5):box(void,u+.0172,y-.02,z+.062,.021,.096,.021)
    box(wood,0,-1.551,6.534,1.739,.542,.231)
    box(lamp,0,-1.753,6.403,1.587,.046,.028)
    for s in [-1,1]:
        for j in range(5):
            for k in range(2):box(ivory,s*(.719+.062*k),-1.537,5.991+j*.065,.04,.059,.041)
    box(recess,0,-.967,7.226,4.37,.821,1.416)
    box(wood,0,-1.462,7.255,1.15,.535,1.53)
    for j in range(11):
        x=(j-5)*.092;pipe(x,-1.811,6.77,7.766,.038,.097*(1-abs(j-5)/5))
    for j in range(3):flourish((j-1)*.336,-1.913,7.758,.313,.309,-1)
    for s in [-1,1]:
        tower(2.992*s,-1.225,6.707,11.076,.953,.413,7)
        tower(2.303*s,-1.116,6.915,10.509,.453,0,9,-s*.397)
        tower(1.589*s,-1.152,7.063,12.026,.959,.429,7)
        tower(.916*s,-1.035,7.356,11.68,.411,0,9,-s*.518)
    tower(0,-1.074,7.943,13.427,1.426,.614,9)
    for s in [-1,1]:tower(.906*s,-1.735,6.672,8.126,.735,.243,7,secondary=True)
    # Central cartouche, crest and scrolling shoulders.
    for s in [-1,1]:
        for k in range(4):
            u=.267+k*.184
            leaf(s*u*.1,-1.906,13.65,s*u,.235-k*.053,.047,hi if k%2 else gold)
        for x,z,r in [(1.589,12.188,.505),(2.992,11.23,.476)]:
            for j in range(3):
                leaf(x*s,-1.789,z,s*r*(.58+j*.17),.265-j*.103,.039,gold)
    objects=[]
    for m,(vs,fs,flags) in batches.items():
        if not vs:continue
        data=bpy.data.meshes.new(m.name)
        data.from_pydata(vs,[],fs);data.materials.append(m);data.update()
        data.polygons.foreach_set('use_smooth',flags)
        o=bpy.data.objects.new(m.name,data);o.location=(50,0,0);collection.objects.link(o);objects.append(o)
    return objects
