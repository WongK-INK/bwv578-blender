"""Three-dimensional carved infill, relief rosettes, mouldings and pipe shades. Local to the west gallery."""
from math import cos,sin,tau,pi,sqrt
from mathutils import Vector
from collections import defaultdict
import bpy,bmesh

def build():
    Cat=bpy.data.collections['Cathedral']
    M=bpy.data.materials
    Br=M['Orgue | Aged leaf'];Hi=M['Orgue | Chased rim']
    Oak=M['Orgue | French walnut'];Light=M['Orgue | Marquetry']
    Pale=M['Church • Ivory trim'];Stone=M['Church • Limestone'];Dark=M['Church • Portland stone']
    # The old low-detail spikes were separate open fronds. Keep the turned finials.
    for name in ('Orgue | Chased rim','Orgue | Aged leaf'):
        ob=Cat.objects[name];bm=bmesh.new();bm.from_mesh(ob.data)
        gone=[]
        for v in bm.verts:
            if v.tag:continue
            stack=[v];v.tag=True;part=[]
            while stack:
                a=stack.pop();part.append(a)
                for edge in a.link_edges:
                    other=edge.other_vert(a)
                    if not other.tag:other.tag=True;stack.append(other)
            if len(part)==24 and max(w.co.x for w in part)-min(w.co.x for w in part)>.172 and min(w.co.z for w in part)>11.14:
                gone+=part
        if gone:bmesh.ops.delete(bm,geom=gone,context='VERTS')
        bm.to_mesh(ob.data);ob.data.update();bm.free()
    batches=defaultdict(lambda: [[],[],[]])
    def add(m,vs,fs,smooth=False):
        V,F,S=batches[m];k=len(V);V.extend(vs)
        for f in fs:F.append(tuple(i+k for i in f));S.append(smooth)
    def box(m,x,y,z,w,d,h):
        add(m,[(x+i*w*.5,y+j*d*.5,z+k*h*.5) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],
            [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    def skin(m,rows,loop=True,smooth=True):
        nv=len(rows[0]);n=len(rows)
        add(m,[q for row in rows for q in row],
            [(k*nv+j,k*nv+(j+1)%nv,(k+1)*nv+(j+1)%nv,(k+1)*nv+j) for k in range(n-1) for j in range(nv if loop else nv-1)],smooth)
    def cast(m,pt,rx,ry=None,rz=None,n=10):
        x,y,z=pt;ry=ry or rx;rz=rz or rx
        rings=[]
        for j in range(7):
            a=pi*(j/6-.5)
            rings.append([(x+rx*cos(a)*cos(tau*k/n),y+ry*cos(a)*sin(tau*k/n),z+rz*sin(a)) for k in range(n)])
        skin(m,rings)
    def curl(m,pts,rad,n=7):
        pts=[Vector(q) for q in pts]
        rows=[]
        for j,p in enumerate(pts):
            tangent=(pts[min(len(pts)-1,j+1)]-pts[max(0,j-1)]).normalized()
            u=tangent.cross(Vector((0,1,0))).normalized()
            v=tangent.cross(u)
            r=rad if type(rad) is float else rad[j]
            rows.append([tuple(p+r*(cos(tau*k/n)*u+sin(tau*k/n)*v)) for k in range(n)])
        skin(m,rows)
    def leaf(m,x,y,z,dx,dz,width,bow=0.,relief=.024,petal=False):
        # A folded central vein, scalloped edges and out-turned tip.
        L=max(.000001,sqrt(dx*dx+dz*dz))
        ux=-dz/L;uz=dx/L;rows=[]
        for j in range(10):
            t=j/9;h=sin(pi*t)
            w=width*(.026+.97*(h**.65))*(1. if petal else (.86+.18*cos(t*pi*5.75)))
            q=bow*h
            rows.append([(x+t*dx+(q+w*s)*ux,y-relief*(h*(.62+.62*(1-abs(s))**4)+t*t*.25),z+t*dz+(q+w*s)*uz) for s in [-1.,-.61,-.15,0.,.15,.61,1.]])
        skin(m,rows,False)
    # Stone rosettes in the arch coffers. No self-lit or coloured insets.
    for r,n in [(3.01,13),(3.75,17),(4.49,19),(5.23,22)]:
        for i in range(n):
            a=(i+.5)*pi/n
            x=(r+.324)*cos(a);z=9.5+(r+.324)*sin(a)
            if abs(x)<1.4 and z<13.56:continue
            for j in range(8):
                angle=a+j*pi/4
                leaf(Stone if j%2 else Pale,x,-.0745,z,cos(angle)*.153,sin(angle)*.153,.043,.006,.029,True)
            cast(Pale,(x,-.103,z),.041,.029,.041)
    # Slender corbels, pilasters and panel-and-bead work on the flanks of the gallery.
    for side in (-1,1):
        for xx in [3.785,5.52]:
            x=xx*side
            box(Dark,x,-.105,7.306,.372,.222,4.33)
            box(Stone,x,-.179,7.384,.276,.159,3.678)
            for i in range(-2,3):
                box(Pale,x+i*.052,-.267,7.407,.026,.025,3.651)
            for z,h,w,m in [(5.347,.483,.473,Pale),(5.64,.087,.412,Stone),(9.092,.081,.331,Dark),
                            (9.182,.122,.396,Pale),(9.288,.102,.532,Stone),(9.392,.091,.619,Pale)]:
                box(m,x,-.192,z,w,.298,h)
        x=4.657*side
        for i in range(3):
            y=-.053-.031*i
            w=[1.28,1.19,1.045][i];h=[2.736,2.61,2.471][i]
            m=[Stone,Dark,Pale][i]
            for j in (-1,1):
                box(m,x+j*w*.5,y,7.527,.049,.065,h)
                box(m,x,y,7.527+j*h*.5,w+.046,.065,.05)
        for z in [6.567,8.472]:
            cast(Stone,(x,-.134,z),.061,.04,.062)
            for j in range(10):
                a=j*pi/5
                leaf(Pale,x,-.094,z,cos(a)*.204,sin(a)*.204,.041,.026,.038,True)
        for z,m,w,h in [(9.352,Dark,.224,.115),(9.42,Stone,.322,.059),(9.481,Pale,.404,.068)]:
            box(m,4.626*side,-w/2,z,2.919,w,h)
        for j in range(16):
            box(Stone,side*(3.432+.158*j),-.134,9.292,.079,.112,.119)
    # Acyclic ornaments follow the curvature of each pipe tower.
    for X,y,b,t,w,bow in [(0.,-1.074,7.943,13.427,1.426,.614),*[(s*1.589,-1.152,7.063,12.026,.959,.429) for s in (-1,1)],
                    *[(s*2.992,-1.225,6.707,11.076,.953,.413) for s in (-1,1)],
                    *[(s*.906,-1.735,6.672,8.126,.735,.243) for s in (-1,1)]]:
        scale=w/1.28 if not X else 1.08
        def fy(q,extra=0.):return y-.148-bow*sqrt(max(.0003,1.-q*q))-extra
        def p(q,z,extra=0.):return (X+q*w/2,fy(q,extra),z)
        for direction in (-1,1):
            z=t if direction==1 else b
            # Small mouldings and alternating carved pearls set into the cornice.
            for d,h,m in [(.101,.0085,Br),(.139,.009,Light),(.175,.008,Hi)]:
                curl(m,[p((k-24)/24,z+d*direction,.054) for k in range(49)],h)
            count=int(w*34)
            for k in range(count):
                q=(k+.5)/count*1.912-.956
                cast(Br,p(q,z+.135*direction,.067),.0118,.013,.013,n=7)
        for s in (-1,1):
            # Pipe shades: a pair of open S scrolls anchored at the stiles.
            for k in range(2):
                pts=[];sizes=[]
                for j in range(43):
                    u=j/42
                    a=(.145+1.196*u)*tau;rr=1.-u*.912
                    q=s*((.634 if k==0 else .285)+(.281 if k==0 else .192)*rr*cos(a))
                    z=t+scale*((-.416 if k==0 else -.283)+(.377 if k==0 else .221)*rr*sin(a))
                    pts.append(p(q,z,.041));sizes.append(scale*(.021-.013*u))
                curl(Br,pts,sizes)
                cast(Hi,pts[-1],.022*scale)
                for j in (5,8,11,18,22,26):
                    x1,y1,z1=pts[j];x2,y2,z2=pts[j+1]
                    leaf(Hi if j%2 else Br,x1,y1-.017,z1,(x2-x1)*2.13,(z2-z1)*2.74,.047*scale,.023*s,.036*scale)
            # Oak brackets and fine rolled gold at the outer stiles.
            x=X+s*(w*.5-.013)
            for d in (0.,.033):
                box(Light if d else Oak,x-s*d,y-.148,(t+b)*.5,.029,.087,t-b)
            for z,h,r in [(b+.245,.19,.031),(t-.205,.235,.032)]:
                cast(Br,(x,y-.176,z),r,r,h)
            for j in range(3):
                length=(.133+j*.045)*scale
                leaf(Br if j==2 else Hi,X,fy(0,.125),t+.155,s*(.115+.116*j)*scale,length,.058*scale,.056*s,.035*scale)
            # An unbroken carved outline over the crown, with a returning volute.
            pts=[];sizes=[]
            for k in range(44):
                u=k/43
                a=(-.25+u*1.23)*tau;r=(1-u*.88)
                q=s*(.555+.282*r*cos(a))
                pts.append(p(q,t+scale*(.341+.217*r*sin(a)),.101))
                sizes.append((.027-u*.015)*scale)
            curl(Br,pts,sizes,8)
            cast(Hi,pts[-1],.025*scale)
            for k in (2,7,11,17,21,25,30):
                x1,y1,z1=pts[k];x2,y2,z2=pts[k+1]
                leaf(Hi if k%2 else Br,x1,y1-.013,z1,(x2-x1)*2.6,(z2-z1)*2.6,.046*scale,.035*s,.041*scale)
        # Central rocaille: a carved shell in place of the old flat ornaments.
        for j in range(-6,7):
            theta=j*.169;ln=(.457-.11*abs(j/6))*scale
            leaf(Hi if not j%3 else Br,X,fy(0,.125),t+.148,ln*sin(theta),ln*cos(theta),.039*scale,-.018*sin(theta),.071*scale,True)
        cast(Br,(X,fy(0,.158),t+.192),.073*scale,.041*scale,.079*scale)
        for j in range(-4,5):
            theta=j*.207
            leaf(Br if j%2 else Hi,X,fy(0,.096),t-.101,sin(theta)*.182*scale,-cos(theta)*.314*scale,.047*scale,.016*sin(theta),.053*scale)
    for m,(V,F,flags) in batches.items():
        if not V:continue
        mesh=bpy.data.meshes.new('Relief · '+m.name)
        mesh.from_pydata(V,[],F);mesh.materials.append(m);mesh.update()
        mesh.polygons.foreach_set('use_smooth',flags)
        o=bpy.data.objects.new(mesh.name,mesh);o.location=(50,0,0);Cat.objects.link(o)
    print('Relief |',sum(len(v) for v,f,s in batches.values()),'vertices',flush=True)

