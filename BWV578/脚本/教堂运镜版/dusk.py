"""Stone, evening sky and air of the river valley. No photographs, billboards or external textures."""
import math,bpy
from math import sin,cos,tau,pi,exp
from mathutils import Vector
from craft import form,B,link,Craft,light,col,S
CENTRE=(450,0,0)
def world(p):return tuple(Vector(p)+Vector(CENTRE))
class Shading:
    def __init__(self,m):
        self.m=m
        self.t=m.node_tree
        self.bs=self.t.nodes.get('Principled BSDF')
        self.out=self.t.nodes.get('Material Output')
        self.links=self.t.links
        self.pos=0
    def node(self,name,x,y=None):
        v=self.t.nodes.new('ShaderNode'+name)
        self.pos+=1
        v.location=(x,y if y!=None else 350-150*(self.pos%6))
        return v
    def into(self,s,x):
        if hasattr(s,'is_output'):self.links.new(s,x)
        else:x.default_value=s
    def math(self,fun,a,b,x=-400):
        v=self.node('Math',x);v.operation=fun;self.into(a,v.inputs[0]);self.into(b,v.inputs[1])
        return v.outputs[0]
    def vect(self,fun,a,b,x=-800):
        v=self.node('VectorMath',x);v.operation=fun
        self.into(a,v.inputs[0]);self.into(b,v.inputs[1])
        return v.outputs[1] if fun in ('DOT_PRODUCT','DISTANCE') else v.outputs[0]
    def mix(self,a,b,fac,x=-220,mode='MIX'):
        v=self.node('MixRGB',x);v.blend_type=mode;self.into(fac,v.inputs[0]);self.into(a,v.inputs[1]);self.into(b,v.inputs[2]);return v.outputs[0]
    def ramp(self,a,lut,x=-560):
        v=self.node('ValToRGB',x)
        r=v.color_ramp;r.interpolation='EASE'
        for j,(pos,color) in enumerate(lut):
            e=r.elements[j] if j<2 else r.elements.new(pos)
            e.position=pos
            if isinstance(color,(float,int)):color=(color,)*3
            e.color=tuple(color)+(1.,)
        self.into(a,v.inputs[0]);return v.outputs[0]
    def noise(self,p,scale,detail,rough=.64,warp=.1,x=-890):
        n=self.node('TexNoise',x);self.into(p,n.inputs['Vector'])
        for k,v in [('Scale',scale),('Detail',detail),('Roughness',rough),('Distortion',warp)]:n.inputs[k].default_value=v
        return n.outputs['Fac']
    def emit(self,color,strength):
        v=self.node('Emission',90)
        self.into(color,v.inputs['Color']);self.into(strength,v.inputs['Strength'])
        self.into(v.outputs[0],self.out.inputs['Surface'])
    def bump(self,source,w,h):
        p=self.node('Bump',-207,-483)
        p.inputs['Strength'].default_value=w;p.inputs['Distance'].default_value=h
        self.into(source,p.inputs['Height']);self.into(p.outputs[0],self.bs.inputs['Normal'])
def material(name,rgb,rough=.77,metal=0.,strength=.065,grain=(1.,1.,1.),amount=.61,scale=1.):
    m=form(name,rgb,rough,metal,strength)
    t=Shading(m);bs=t.bs
    co=t.node('TexCoord',-1590).outputs['Object']
    p=t.vect('MULTIPLY',co,grain,-1390)
    a=t.noise(p,scale,6.31,.695,.17,-1140)
    b=t.noise(p,scale*13.36,4.41,.665,.32,-1140)
    c=t.mix(a,b,.36,-901)
    lo=(1-amount*.818);hi=1+amount*.63
    tint=t.ramp(c,[(.277,[v*lo for v in rgb]),(.698,[v*hi for v in rgb])],-648)
    t.into(tint,bs.inputs['Base Color']);t.into(tint,bs.inputs['Emission Color'])
    t.bump(b,.273,.0177/scale)
    return m
def skyline():
    # Ordered cloud strata viewed on the inside of a distant physical sky dome.
    m=form('Vespers · cold cirrus',(.28,.38,.54))
    t=Shading(m)
    geo=t.node('NewGeometry',-2660)
    n=t.vect('MULTIPLY',geo.outputs['Incoming'],(-1.,-1.,-1.),-2420)
    z=t.node('SeparateXYZ',-2230)
    t.into(n,z.inputs[0]);up=z.outputs[2]
    h=t.math('MAXIMUM',0,t.math('ADD',up,.065,-2027),-1850)
    h=t.math('MULTIPLY',h,2.12,-1630)
    base=t.ramp(h,[(0,(.562,.412,.324)),(.109,(.944,.64,.403)),(.20,(.794,.585,.46)),
             (.298,(.461,.412,.41)),(.527,(.242,.302,.391)),(.84,(.099,.167,.252)),(1,(.061,.104,.179))],-1410)
    q=t.vect('MULTIPLY',n,(3.09,3.78,27.1),-2174)
    v=t.noise(q,1.25,7.09,.632,.257,-1923)
    u=t.noise(q,3.19,6.5,.615,.256,-1923)
    cloud=t.mix(v,u,.283,-1683)
    mask=t.ramp(cloud,[(.347,0.),(.529,.58),(.611,.956)],-1434)
    shade=t.ramp(h,[(0,(.624,.381,.235)),(.148,(.371,.228,.161)),(.279,(.192,.152,.143)),(.659,(.064,.077,.113)),(1.,(.032,.047,.09))],-1079)
    layer=t.mix(base,shade,mask,-845)
    # The afterglow is kept on the edge of the horizon.
    direction=tuple(Vector((-.918,.401,.087)).normalized())
    d=t.vect('DISTANCE',n,direction,-1270)
    bloom=t.ramp(d,[(0,1.),(.071,.638),(.345,.136),(.679,0.)],-903)
    layer=t.mix(layer,(2.121,.793,.171,1.),bloom,-621,'ADD')
    sun=t.ramp(d,[(0.,1.),(.013,.979),(.017,0.)],-512)
    finale=t.mix(layer,(3.48,2.56,1.5,1.),sun,-242,'ADD')
    t.emit(finale,1.288)
    return m
def far(m,base,amount=.853,hue=(.255,.207,.184)):
    t=Shading(m)
    # Atmospheric perspective in camera distance, used on the surrounding town only.
    cam=t.node('CameraData',-923,-516)
    fac=t.math('MULTIPLY',cam.outputs['View Distance'],1/259,-698)
    k=t.ramp(fac,[(0,0.),(.128,.039*amount),(.266,.129*amount),(.48,.381*amount),(.83,.731*amount),(1.,.821*amount)],-518)
    # Haze absorbs the daylight on distant rooftops, leaving a low-contrast silhouette.
    tone=t.ramp(fac,[(0,(.091,.074,.063)),(.45,(.119,.104,.098)),(.72,(.157,.131,.112)),(1.,hue)],-438)
    e=t.node('Emission',98,-421);t.into(tone,e.inputs[0])
    mix=t.node('MixShader',284,-151);t.into(k,mix.inputs[0])
    t.into(t.bs.outputs[0],mix.inputs[1]);t.into(e.outputs[0],mix.inputs[2]);t.into(mix.outputs[0],t.out.inputs['Surface'])
    t.out.location=(518,180)
    return m
def backdrop(c):
    g=Craft(c,CENTRE,'天际')
    sky=skyline()
    g.sphere(sky,0,0,0,1221,1221,1221,96,38)
    for obj in g.flush(label=' · 高云'):obj.visible_shadow=False
    # A series of receding three-dimensional hills, all lower than the silhouette of the church.
    import random
    rd=random.Random(1708)
    for j,(r,z,C) in enumerate([(815,73,(.467,.333,.268)),(604,43,(.312,.243,.211)),(424,35,(.232,.191,.174)),(289,22,(.192,.157,.136)),(208,12,(.158,.129,.122))]):
        m=form('Valley · %02d'%j,C)
        t=Shading(m)
        pos=t.node('TexCoord',-1421).outputs['Object']
        q=t.noise(pos,.064,4,.68,.23)
        coord=t.node('SeparateXYZ',-1030)
        t.into(pos,coord.inputs[0])
        light_band=t.math('MULTIPLY',coord.outputs[2],1./z,-772)
        tint=t.ramp(q,[(.233,[v*(1.-.04*j) for v in C]),(.85,[v*1.09 for v in C])])
        amt=t.ramp(light_band,[(0.,.43),(.462,.24),(1.,0.)],-531)
        t.emit(t.mix(tint,(.497,.323,.204,1),amt),1.)
        pts=[];fs=[]
        for i in range(780):
            a=i*tau/780
            x=r*(1+.06*sin(5*a-.64*j)+.02*sin(13*a+.39*j))
            height=z+r*(.013*sin(9*a+j)+.005*sin(19*a-.57*j)+.002*sin(41*a)+.001*sin(96*a+j)+.026*cos(4*a+1.1*j))
            height+=rd.random()*(1+j*.362)
            pts.extend([(sin(a)*x,cos(a)*x,-7),(sin(a)*x,cos(a)*x,height)])
            fs.append((2*i,2*((i+1)%780),2*((i+1)%780)+1,2*i+1))
        g.add(m,pts,fs)
    for obj in g.flush(label=' · 远山'):obj.visible_shadow=False
def illum(c):
    def sun(name,v,energy,tint,angle,shadow):
        d=B.lights.new(name,'SUN');d.energy=energy;d.color=tint;d.angle=angle
        d.use_shadow=shadow
        obj=link(c,d,pos=world((0,0,62)))
        obj.rotation_euler=Vector(v).to_track_quat('Z','Y').to_euler()
    sun('暮色 · 金色侧光',(-.823,-.462,.362),2.12,(1.,.683,.408),.151,True)
    sun('暮色 · 散射光',(.521,-.404,.828),1.16,(.666,.779,1.),.642,False)
    sun('暮色 · 林冠轮廓',(-.918,.401,.141),4.87,(1.,.538,.251),.113,True)
    light(c,'光幕 · 檐下',world((-1,-24,12)),world((0,1,8)),473.,11.76,12.98,(1,.786,.561),.51,False,45.)
