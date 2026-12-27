"""Procedural modelling tools. All distances in metres. Local X right, Y into facade, Z up."""
import bpy,math
from math import sin,cos,sqrt,pi,tau
from mathutils import Vector,Matrix
from collections import defaultdict
B=bpy.data
S=bpy.context.scene
def col(name):
    if name in B.collections:return B.collections[name]
    c=B.collections.new(name);S.collection.children.link(c)
    return c
def link(c,data,name=None,pos=(0,0,0)):
    obj=B.objects.new(name or data.name,data);c.objects.link(obj);obj.location=pos
    return obj
def light(c,name,loc,target,power,w,h=None,tint=(1.,.803,.574),spec=.58,shadows=True,dist=None):
    l=B.lights.new(name,'AREA' if target else 'POINT')
    l.color=tint;l.energy=power;l.use_shadow=shadows;l.specular_factor=spec
    if dist:l.use_custom_distance=True;l.cutoff_distance=dist
    if target:l.shape='RECTANGLE';l.size=w;l.size_y=h or w
    else:l.shadow_soft_size=w
    obj=link(c,l,pos=loc)
    if target:obj.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return obj
def form(n,rgb,rough=.54,metal=0,lit=0):
    m=B.materials.new(n);m.use_nodes=True
    if len(rgb)==3:rgb=tuple(rgb)+(1.,)
    m.diffuse_color=rgb
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=rgb
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    if lit:
        bs.inputs['Emission Color'].default_value=rgb
        bs.inputs['Emission Strength'].default_value=lit
    return m
def bevel(o,w,seg):
    if not w:return o
    md=o.modifiers.new('倒角 · arris','BEVEL');md.width=w;md.segments=seg;md.harden_normals=True
    md.use_clamp_overlap=True;md.limit_method='ANGLE';md.angle_limit=.46
    return o
class Craft:
    def __init__(self,c,origin=(0,0,0),label=''):
        self.c=c;self.origin=Vector(origin);self.label=label;self.identity()
        self.data=defaultdict(lambda:[[],[],[]])
    def identity(self):
        self.tr=None
    def basis(self,pos,yaw=0,pitch=0,roll=0):
        self.tr=Matrix.Translation(pos)@Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(roll,4,'Y')@Matrix.Rotation(pitch,4,'X')
    def add(self,m,pts,fs,sm=False):
        v,f,s=self.data[m];i=len(v)
        if self.tr is not None:v.extend(tuple(self.tr@Vector(p)) for p in pts)
        else:v.extend(pts)
        for face in fs:f.append(tuple(i+a for a in face));s.append(sm)
    def box(self,m,x,y,z,w,d,h):
        self.add(m,[(x+w*i/2,y+d*j/2,z+h*k/2) for k in (-1,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],
                 ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
    def slab(self,m,outline,y,d):
        # Counter-clockwise in x,z as seen from the street.
        n=len(outline)
        self.add(m,[(x,Y,z) for Y in (y-d*.5,y+d*.5) for x,z in outline],
                 [tuple(range(n)),tuple(reversed(range(n,n*2)))]+[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)])
    def turn(self,m,x,y,z,prof,n=24,smooth=True,axis='z',offset=0,cap=False):
        pts=[]
        ring=[(cos(tau*i/n+offset),sin(tau*i/n+offset)) for i in range(n)]
        for u,r in prof:
            if axis=='z':pts.extend((x+a*r,y+b*r,z+u) for a,b in ring)
            elif axis=='y':pts.extend((x+a*r,y+u,z-b*r) for a,b in ring)
            else:pts.extend((x+u,y+a*r,z+b*r) for a,b in ring)
        self.add(m,pts,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(prof)-1) for i in range(n)],smooth)
        if cap:
            self.add(m,pts[:n]+pts[-n:],[tuple(reversed(range(n))),tuple(range(n,n*2))])
    def rod(self,m,a,b,r,r2=None,n=8,sm=True):
        a=Vector(a);b=Vector(b);v=(b-a).normalized()
        u=v.orthogonal().normalized();w=v.cross(u)
        if r2==None:r2=r
        rot=[u*cos(i*tau/n)+w*sin(i*tau/n) for i in range(n)]
        self.add(m,[tuple(c+q*radius) for c,radius in ((a,r),(b,r2)) for q in rot],
            [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],sm)
    def sphere(self,m,x,y,z,rx,ry=None,rz=None,n=12,s=8,rough=0):
        if ry is None:ry=rx
        if rz is None:rz=rx
        pts=[]
        for j in range(s+1):
            a=pi*(j/s-.5)
            for i in range(n):
                b=tau*i/n
                d=1+rough*sin(12*x+23*y+cos(a)*sin(3*b)*6+9*a)*cos(6*b+5*a+z)
                pts.append((x+rx*cos(b)*cos(a)*d,y+ry*sin(b)*cos(a)*d,z+rz*sin(a)*d))
        self.add(m,pts,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(s) for i in range(n)],True)
    def arc(self,m,x,y,z,r,w,d,a=0,b=pi,n=40):
        pts=[]
        for j in range(n+1):
            t=a+(b-a)*j/n
            for R,h in [(r,-d*.5),(r+w,-d*.5),(r+w,d*.5),(r,d*.5)]:pts.append((x+R*cos(t),y+h,z+R*sin(t)))
        self.add(m,pts,[(4*j+k,4*j+(k+1)%4,4*j+4+(k+1)%4,4*j+4+k) for j in range(n) for k in range(4)]+[(0,3,2,1),tuple(range(n*4,n*4+4))])
    def ring(self,m,x,y,z,r,q,n=64,s=8,a=0,b=tau):
        pts=[]
        for j in range(n+1):
            t=a+(b-a)*j/n
            for k in range(s):
                R=r+q*cos(tau*k/s)
                pts.append((x+R*cos(t),y+q*sin(tau*k/s),z+R*sin(t)))
        self.add(m,pts,[(j*s+k,j*s+(k+1)%s,(j+1)*s+(k+1)%s,(j+1)*s+k) for j in range(n) for k in range(s)],True)
    def flush(self,edge=0,segments=2,label=''):
        result=[]
        for m,(v,f,sm) in self.data.items():
            name=(self.label+label+' · '+m.name)[:56]
            mesh=B.meshes.new(name);mesh.from_pydata(v,[],f);mesh.update()
            mesh.materials.append(m);mesh.polygons.foreach_set('use_smooth',sm)
            obj=link(self.c,mesh,pos=self.origin)
            if edge:bevel(obj,edge,segments)
            result.append(obj)
        self.data.clear()
        return result
