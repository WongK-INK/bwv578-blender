"""Wood gallery detail behind the seated organist."""
import bpy,math
from mathutils import Vector
def build():
    C=bpy.data.collections.new('Loft')
    bpy.context.scene.collection.children.link(C)
    def create(name,d,where):
        o=bpy.data.objects.new(name,d);o.location=where;C.objects.link(o);return o
    def box(x,y,z,w,d,h,m='Edge',b=.005):
        mesh=bpy.data.meshes.new('Joinery')
        mesh.from_pydata([(i*w/2,j*d/2,k*h/2) for k in (-1,1) for (i,j) in [(-1,-1),(1,-1),(1,1),(-1,1)]],[],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
        mesh.materials.append(bpy.data.materials[m])
        o=create('Carved panels',mesh,(x,y,z))
        md=o.modifiers.new('Bevel','BEVEL');md.width=b;md.segments=3
        md.harden_normals=True
        return o
    def spot(loc,at,power,c,sz):
        l=bpy.data.lights.new('Loft glow','AREA')
        l.energy=power;l.color=c;l.shape='DISK';l.size=sz
        l.use_shadow_jitter=False;l.use_custom_distance=True;l.cutoff_distance=5
        a=create('Gallery light',l,loc)
        a.rotation_euler=(Vector(at)-a.location).to_track_quat('-Z','Y').to_euler()
    box(-1.52,0,1.3,.09,6.,2.65,'Inlay')
    for j in range(-4,9):
        y=j*.372
        box(-1.46,y,.841,.06,.344,1.46,'Edge')
        box(-1.419,y,.84,.035,.303,1.39,'Walnut')
        box(-1.394,y,.84,.025,.254,1.33,'Edge')
        box(-1.379,y,.84,.020,.214,1.27,'Walnut')
        box(-1.39,y-.181,.9,.081,.041,1.66,'Panel')
        box(-1.35,y-.181,.9,.008,.009,1.65,'Brass',.002)
    for z in [.068,.117,1.131,1.18]:
        box(-1.38,.22,z,.124,5.7,.06,'Walnut')
        box(-1.314,.22,z+.008,.008,5.7,.008,'Brass',.002)
    box(1.6,1.9,1.245,7.4,.10,3.6,'Inlay')
    for j in range(-10,25):
        box(.19*j,1.81,1.2,.181,.045,2.4,'Edge')
        box(.19*j-.088,1.76,1.2,.017,.06,2.4,'Walnut')
    floor=bpy.data.materials['Floor']
    floor.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.047,.026,.02,1.)
    for i in range(-14,12):
        if i%2==0:
            box(.0,.143*i,-.007,4.,.141,.013,'Edge',.0015)
        else: box(.0,.143*i,-.007,4.,.141,.013,'Edge',.0015)
    spot((-.76,.25,1.15),(-1.3,.50,.68),14,(1,.60,.29),.65)
    spot((-.88,-.16,1.35),(0,-.45,.83),28,(1,.78,.52),.6)
    spot((.22,.25,.53),(.10,-.38,.45),7,(1,.54,.24),.3)
    bpy.data.objects['Fill'].data.energy=30
    bpy.data.objects['Window'].data.energy=93
    bpy.data.objects['Window'].data.size=.93
    bpy.data.objects['Window'].location=(-1,-.45,2.06)
    bpy.data.objects['Window'].rotation_euler=(Vector((0,0,.75))-bpy.data.objects['Window'].location).to_track_quat('-Z','Y').to_euler()
    bpy.data.objects['Pedal_fill'].data.energy=5
    bpy.data.objects['Pedal_fill'].data.size=.42

