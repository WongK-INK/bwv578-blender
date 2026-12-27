"""Barrel-vaulted organ loft with coffered half-round wall and gallery colonnade."""
import bpy
from math import sin,cos,tau,pi
from mathutils import Vector
from collections import defaultdict
def build():
    cat=bpy.data.collections['Cathedral']
    batches=defaultdict(lambda:([],[],[]))
    def link(name,data,where=(0,0,0)):
        o=bpy.data.objects.new(name,data);cat.objects.link(o);o.location=Vector(where)+Vector((50,0,0));return o
    def mat(name,c,r=.64,metal=0,lit=0):
        m=bpy.data.materials.new('Church • '+name)
        m.use_nodes=True
        p=m.node_tree.nodes.get('Principled BSDF')
        p.inputs['Base Color'].default_value=(*c,1)
        m.diffuse_color=(*c,1)
        p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=metal
        if lit:
            p.inputs['Emission Color'].default_value=(*c,1)
            p.inputs['Emission Strength'].default_value=lit
        return m
    stone=mat('Limestone',(.56,.492,.38))
    lime=mat('Alabaster',(.83,.80,.695))
    oak=mat('Carved oak',(.172,.077,.031),.33)
    sh=mat('Recess',(.128,.123,.080))
    ash=mat('Portland stone',(.405,.355,.296))
    cap=mat('Ivory trim',(.62,.581,.502))
    brass=mat('Dark gold',(.375,.17,.042),.29,.78)
    floor=mat('Marble',(.172,.139,.109),.235)
    e=mat('Clerestory',(.60,.864,1.),.5,0,4)
    fire=mat('Electric light',(1,.55,.183),.34,0,6)
    def patch(m,v,f,smooth=False):
        vs,fs,sm=batches[m];n=len(vs);vs.extend(v)
        for face in f:fs.append(tuple(j+n for j in face));sm.append(smooth)
    def box(m,x,y,z,w,d,h):
        patch(m,[(x+i*w/2,y+j*d/2,z+k*h/2) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    def lathe(m,x,y,profile,n=40):
        v=[(x+r*cos(i*tau/n),y+r*sin(i*tau/n),z) for z,r in profile for i in range(n)]
        patch(m,v,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(profile)-1) for i in range(n)],True)
    def arch(m,r,th,yy,dep,start=0,end=pi,num=88):
        v=[]
        for j in range(num+1):
            a=start+j*(end-start)/num
            for dr,dy in [(0,0),(th,0),(th,dep),(0,dep)]:v.append(((r+dr)*cos(a),yy+dy,9.5+(r+dr)*sin(a)))
        patch(m,v,[(4*j+k,4*j+4+k,4*j+4+(k+1)%4,4*j+(k+1)%4) for j in range(num) for k in range(4)])
    box(floor,0,-13,-.08,24,28,.16)
    box(lime,0,.26,8,23,.52,16)
    # deeply framed coffers on the semi-circular tympanum
    for q,count in enumerate((10,13,17,19,22)):
        r=2.27+.74*q
        for i in range(count):
            a=pi*i/count;b=pi*(i+1)/count
            arch(sh,r,.655,-.032,.05,a+.006,b-.006,7)
            arch(ash,r+.036,.584,-.053,.024,a+.014,b-.014,7)
            arch(lime,r+.093,.476,-.074,.025,a+.019,b-.019,7)
    arch(lime,6.13,.19,-25.5,25.6,num=144)
    for j in range(7):
        y=-.19-j*4.20
        arch(cap,5.975,.17,y-.132,.264)
        for d in (-.117,.117):arch(ash,5.944,.058,y+d-.022,.044)
        arch(lime,5.923,.056,y-.045,.09)
        for k in (-1,1):
            box(stone,k*6.28,y-2.1,9.73,.44,4.21,.66)
            box(cap,k*6.20,y-2.1,9.18,.69,4.21,.67)
            box(ash,k*6.174,y-2.1,9.38,.78,4.21,.045)
            box(lime,k*6.18,y-2.1,8.858,.76,4.2,.076)
            for h in range(7):
                yy=y-h*.6-.28
                box(ash,k*6.015,yy,8.711,.52,.18,.28)
                box(cap,k*5.935,yy,8.626,.43,.25,.116)
                box(lime,k*5.83,yy,9.17,.08,.49,.27)
            box(oak,k*6.133,y,8.488,1.13,.98,.17)
            box(stone,k*6.133,y,8.371,1.158,1.,.198)
            lathe(cap,k*6.133,y,[(.03,.71),(.2,.71),(.24,.6),(.31,.6),(.34,.55),(.4,.53),(.52,.519),(7.80,.429),(7.82,.472),(7.92,.47),(8.0,.49),(8.15,.59),(8.19,.63),(8.271,.63)],56)
            for z,r in [(7.77,.464),(7.88,.477),(8.22,.66),(.44,.57)]:
                lathe(stone,k*6.133,y,[(z-.04,r-.055),(z-.025,r),(z+.02,r),(z+.047,r-.055)])
            box(stone,k*8.50,y-2.10,8.56,4.94,4.22,.18)
            box(lime,k*10.86,y-2.1,4.27,.27,4.24,8.52)
            box(cap,k*10.7,y,4.32,.33,.42,8.64)
            ly=y-1.75
            lathe(brass,k*7.76,ly,[(6.48,.012),(8.53,.012)],10)
            lathe(oak,k*7.76,ly,[(6.00,.17),(6.5,.17),(6.58,.025)],22)
            lathe(fire,k*7.76,ly,[(5.98,.001),(5.99,.15),(6.025,.15)],22)
            # Moulded blind panels instead of luminous bands below the vault.
            box(ash,k*6.01,y-2.10,9.785,.124,4.2,.435)
            for h in range(5):
                yy=y-.42-h*.84
                box(sh,k*5.931,yy,9.788,.05,.732,.323)
                box(cap,k*5.897,yy,9.788,.025,.669,.269)
                box(ash,k*5.882,yy,9.788,.024,.593,.211)
                box(stone,k*5.867,yy,9.788,.017,.557,.18)
            for z,th,wd in [(9.517,.061,.248),(9.562,.032,.208),(10.017,.053,.27)]:
                box(lime,k*5.96,y-2.1,z,wd,4.2,th)
            # Slender raised fillets at the neck of each column.
            for u in range(22):
                a=tau*u/22
                lathe(stone,k*6.133+.49*cos(a),y+.49*sin(a),[(7.94,.018),(8.026,.056),(8.14,.082),(8.194,.03)],10)
        if j<5:
            # Recessed plaster fields following the barrel. A small reveal catches side light.
            for k in range(17):
                a=k*pi/17;b=(k+1)*pi/17
                for l in range(4):
                    yy=y-1.05*l
                    for r,dep,delta,m in [(6.102,.901,.008,ash),(6.059,.812,.014,cap),(6.034,.741,.019,stone)]:
                        for pos in (a+delta,b-delta-.005):
                            arch(m,r,.035,yy-.535-dep*.5,dep,pos,pos+.005,1)
                        for pos in (yy-.535-dep*.5,yy-.535+dep*.5-.026):
                            arch(m,r,.035,pos,.026,a+delta,b-delta,6)
    for m,(vs,fs,smooth) in batches.items():
        d=bpy.data.meshes.new(m.name);d.from_pydata(vs,[],fs);d.update()
        d.materials.append(m);d.polygons.foreach_set('use_smooth',smooth)
        link(m.name,d)
    def light(name,xyz,focus,energy,c,size,w=None,spec=1):
        d=bpy.data.lights.new('Basilica • '+name,'AREA')
        d.color=c;d.energy=energy;d.shape='RECTANGLE';d.size=size;d.size_y=w or size
        d.use_custom_distance=True;d.cutoff_distance=25
        d.specular_factor=spec
        o=link(name,d,xyz);o.rotation_euler=(Vector(focus)-Vector(xyz)).to_track_quat('-Z','Y').to_euler()
    light('High south',(-4.6,-5.2,10.5),(0,-1.35,9.4),562,(1,.758,.44),2,6)
    light('High north',(4.6,-3.87,10.0),(0,-1.35,9.7),353,(.657,.84,1),1.52,5.86)
    light('Window',(-.4,-8.5,8.0),(0,-1,10),126,(.86,.91,1),3,5)
    light('Console',(.0,-2.37,6.47),(0,-1.14,5.8),41,(1,.525,.21),.61,.45)
    light('Under gallery',(0,-7.4,3),(0,-2.4,4.3),194,(1,.593,.32),5,3)
    light('Cove',(0,-3.1,11.71),(0,.18,14.22),189,(.61,1,.925),5,2.5)
    for k in (-1,1):
        light('Skylight',(k*5.43,-5.86,10.36),(k*1.7,-2.64,15.66),775,(.61,.98,1),3.,8.7)
        light('Clerestory',(k*5.51,-1.24,9.67),(k*4.96,.22,11.86),120,(.5,1,.86),1.1,2.9)
        for j in range(3):
            y=-3.22-j*5.42
            light('Aisle',(k*9.5,y,6.86),(k*10.77,y,4.62),430,(1,.556,.285),2.65,2.86)
            light('Pier',(k*9.16,y,5.72),(k*5.3,y+1.,6.3),246,(1,.626,.334),2.2,3.35)

