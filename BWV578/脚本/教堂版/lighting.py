"""Evening lighting. Two chapel lanterns, fluted brass music light, hanging votives."""
import bpy
from math import pi,sin,cos,tau
from mathutils import Vector
def build():
    s=bpy.context.scene
    C=bpy.data.collections['Cathedral'];M=bpy.data.collections['Studio']
    def mat(label,rgb,power=0,metal=0):
        m=bpy.data.materials.new(label)
        m.use_nodes=True
        p=m.node_tree.nodes.get('Principled BSDF')
        m.diffuse_color=(*rgb,1)
        p.inputs['Base Color'].default_value=(*rgb,1)
        p.inputs['Metallic'].default_value=metal
        p.inputs['Roughness'].default_value=.24
        p.inputs['Emission Color'].default_value=(*rgb,1)
        p.inputs['Emission Strength'].default_value=power
        return m
    gold=mat('Brushed bronze',(.45,.172,.033),.12,.84)
    black=mat('Blackened brass',(.054,.024,.012),.0,.7)
    flame=mat('Amber blown glass',(1,.66,.317),2.38)
    core=mat('Opal light',(1,.835,.573),5.2)
    def spin(pos,profile,material,sides=24,axis='Z',group=C,arc=tau):
        v=[];f=[]
        for h,r in profile:
            for i in range(sides+1):
                a=i*arc/sides
                v.append((r*cos(a),r*sin(a),h) if axis=='Z' else (h,r*cos(a),r*sin(a)))
        for i in range(len(profile)-1):
            for j in range(sides):
                n=(sides+1)*i+j;f.append((n,n+1,n+2+sides,n+1+sides))
        d=bpy.data.meshes.new('Turning')
        d.from_pydata(v,[],f);d.materials.append(material);d.update()
        for face in d.polygons:face.use_smooth=sides>10
        o=bpy.data.objects.new('Finial • '+material.name,d)
        group.objects.link(o);o.location=pos
    def beacon(pos,power,size,dist,color=(1,.327,.08),coll=C):
        d=bpy.data.lights.new('Candlelight','POINT')
        d.color=color;d.energy=power;d.shadow_soft_size=size;d.use_shadow=False
        d.use_custom_distance=True;d.cutoff_distance=dist
        o=bpy.data.objects.new('Candlelight',d);o.location=pos;coll.objects.link(o)
    def lantern(x,y,z,k):
        def p(mat,pr,sides=16):
            spin((50+x,y,z),[(h*k,r*k) for h,r in pr],mat,sides)
        p(black,[(.3,.017),(14.4,.017)])
        p(gold,[(-.62,0),(-.556,.044),(-.5,.021),(-.465,.084),(-.422,.083),(-.385,.167),(-.345,.237),(-.305,.245),(-.291,.187)])
        p(black,[(-.352,.232),(-.318,.24),(-.31,.22)])
        p(flame,[(-.29,.142),(-.26,.166),(.23,.177),(.29,.151)],8)
        p(core,[(-.295,.001),(-.294,.15),(-.29,.145)])
        p(gold,[(.233,.18),(.26,.246),(.3,.256),(.33,.245),(.351,.203),(.45,.098),(.47,.095),(.53,.044),(.58,.036)])
        p(black,[(.33,.205),(.39,.164),(.455,.062)],8)
        p(gold,[(-.03,.17),(-.014,.182),(.004,.184),(.017,.172)],8)
        for i in range(8):
            a=tau*i/8
            spin((50+x+.172*k*cos(a),y+.172*k*sin(a),z),[(-.33*k,.015*k),(.29*k,.015*k)],black,8)
        beacon((50+x,y,z-.128*k),25*k,.24*k,4*k)
    for sign in (-1,1):
        lantern(sign*4.76,-9.28,6.52,.79)
        lantern(sign*4.96,-4.46,7.22,.54)
        beacon((50+sign*3.76,-1.52,6.14),28,.24,2.6)
        beacon((50+sign*2.75,-.54,11.63),10,.53,2.8,(.57,.8,.81))
        beacon((50+sign*5.44,-.39,9.70),17,.21,3,(.51,.887,.8))
        for y in [-3.58,-7.92,-12.3]:
            beacon((50+sign*10.36,y,5.76),193,.96,5.6,(1,.422,.171))
        for x in [.106]:
            x*=sign
            spin((x,.199,1.114),[(0,.012),(.016,.01),(.025,.004),(.109,.003),(.112,.006)],gold,20,'Z',M)
            spin((x,.201,1.221),[(-.145,.0032),(0,.0032)],gold,16,'Z',M)
            o=M.objects[-1];o.rotation_euler.x=-pi/2
        spin((sign*.172,.057,1.221),[(-.002,.001),(-.002,.015),(.002,.015),(.002,.001)],gold,32,'X',M)
    spin((0,.057,1.221),[(-.17,.014),(.17,.014)],gold,36,'X',M,pi*1.085)
    spin((0,.057,1.219),[(-.168,.004),(.168,.004)],core,18,'X',M)
    for x in [-.573,.573]:
        beacon((x,-.184,1.01),.54,.043,.42,(1,.486,.213),M)
    for l in bpy.data.lights:
        if l.name.startswith('Basilica'):
            if 'Pier' in l.name or 'Under' in l.name:l.energy*=.21
            if 'High' in l.name:l.energy*=.61
            if 'Cove' in l.name or 'Sky' in l.name:l.energy*=.19;l.color=(.407,.693,.727)
            if 'Aisle' in l.name:l.energy*=.56
    for name,pow in [('Window',9.85),('Fill',4.65),('Stripbox',3.9),('Bounce',3.15),('Rim',31),('Pedal_fill',4.85)]:
        bpy.data.lights[name].energy=pow
    lamp=bpy.data.objects['Score lamp']
    lamp.location=(0,.037,1.196)
    lamp.data.size_y=.022
    lamp.data.energy=1.71
    lamp.data.color=(1.,.628,.286)
    lamp.rotation_euler=(Vector((0,.068,1.03))-lamp.location).to_track_quat('-Z','Y').to_euler()
    s.world.node_tree.nodes.get('Background').inputs[1].default_value=.055
    s.view_settings.exposure=-1.37
    # Soft gilding in the recesses and faint candle pools behind the balustrade.
    for k in (-1,1):
        for i in range(3):
            x=50+k*(2.18+.186*i)
            z=5.90+.047*(1-i%2)
            y=-3.29
            spin((x,y,z),[(-.78,.061),(-.62,.053),(-.58,.021),(-.18,.021),(-.14,.068),(-.116,.064)],gold)
            spin((x,y,z),[(-.117,.026),(.045+.05*i,.026),(.047+.05*i,.001)],flame,14)
            spin((x,y,z+.05*i),[(.038,.002),(.062,.01),(.074,.012),(.114,.0007)],core,12)
        beacon((50+2.32*k,-3.183,6.08),9,.22,1.72,(1,.405,.082))
        beacon((50+1.58*k,-3.79,4.53),4.5,.23,1.3,(1,.35,.09))
        beacon((50+4.3*k,-1.08,7.10),18,.5,2.3,(1,.41,.14))
    # Old plaster and dust in the mouldings.
    for m in bpy.data.materials:
        if m.name.startswith('Basilica'):continue
        if m.name.startswith('Church • Clerestory'):
            m.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=.43
        if m.name.startswith(('Church • Alabaster','Church • Portland','Church • Limestone','Church • Ivory','Church • Recess')):
            t=m.node_tree
            sh=t.nodes.get('Principled BSDF')
            tex=t.nodes.new('ShaderNodeTexCoord')
            pat=t.nodes.new('ShaderNodeTexNoise')
            pat.inputs['Scale'].default_value=1.37
            pat.inputs['Detail'].default_value=6.5
            pat.inputs['Roughness'].default_value=.678
            t.links.new(tex.outputs['Object'],pat.inputs['Vector'])
            ramp=t.nodes.new('ShaderNodeValToRGB')
            for r,el in enumerate(ramp.color_ramp.elements):
                el.position=[.245,.763][r]
                el.color=tuple(v*k for v,k in zip(m.diffuse_color[:3],[(.285,.279,.265),(.586,.58,.577)][r]))+(1.,)
            t.links.new(pat.outputs[0],ramp.inputs[0])
            t.links.new(ramp.outputs[0],sh.inputs['Base Color'])
            b=t.nodes.new('ShaderNodeBump')
            b.inputs['Strength'].default_value=.20
            b.inputs['Distance'].default_value=.009
            t.links.new(pat.outputs[0],b.inputs['Height'])
            t.links.new(b.outputs[0],sh.inputs['Normal'])
        if m.name in ('Orgue | Chased rim','Orgue | Aged leaf'):
            p=m.node_tree.nodes.get('Principled BSDF')
            p.inputs['Emission Strength'].default_value*=.48
            p.inputs['Roughness'].default_value=.37
    for l in bpy.data.lights:
        if l.name.startswith('Basilica'):
            if 'Clerestory' in l.name:l.energy*=.41
            if 'Console' in l.name:l.energy*=1.55
            if 'Window' in l.name:l.energy*=.53
            if 'High north' in l.name:l.color=(.515,.672,.786)
    s.eevee.use_raytracing=False
    s.eevee.use_fast_gi=False
    s.eevee.shadow_step_count=8
    s.eevee.shadow_ray_count=3
    # A single side of the nave receives diffuse evening light.
    # No gels, floor uplights or coloured practicals.
    for ob in bpy.data.objects:
        if ob.type!='LIGHT': continue
        d=ob.data;n=d.name
        if n.startswith('Basilica'):
            kind=n.split(' • ')[1].split('.')[0]
            d.color=(1,.876,.709)
            d.energy={'High south':264,'High north':66,'Window':14,'Under gallery':26,
                      'Cove':14,'Skylight':33,'Console':10,'Clerestory':0,
                      'Aisle':20,'Pier':23}.get(kind,0)
            if kind in ['Skylight','Pier','Aisle'] and ob.location.x>50:d.energy*=.42
            if kind=='High south':
                ob.location=(45.33,-5.28,11.4)
                ob.rotation_euler=(Vector((50.31,-.98,10.8))-ob.location).to_track_quat('-Z','Y').to_euler()
                d.size=1.32
                d.size_y=4.06
            if kind=='High north':d.specular_factor=.38
        elif n.startswith('Candlelight'):
            d.color=(1,.728,.454)
            if ob.location.x>25:
                x=abs(ob.location.x-50)
                d.energy=1.8 if x<3 and ob.location.z>5.92 and ob.location.z<6.2 else (7 if 4.68<x<5.02 else 0)
            else:d.energy=.19
        else:
            d.color=(1,.854,.678)
            if n.startswith('Loft glow'):d.energy*=.5
            elif n.startswith('Stopboard'):d.energy*=.43
            elif n in ('Pedal_fill','Fill','Bounce'):d.energy*=.53
            elif n=='Score lamp':d.energy=1.45
            elif n=='Window':d.energy=9.65
            elif n=='Stripbox':d.energy=2.35
    for name,rgb,emission in [
        ('Orgue | Aged leaf',(.395,.275,.148),.04),('Orgue | Chased rim',(.65,.459,.222),.067),
        ('Orgue | Amber niche',(.21,.147,.083),.21),('Orgue | Amber reflection',(.97,.763,.49),1.12),
        ('Church • Electric light',(1,.79,.57),1.92)]:
        p=bpy.data.materials[name].node_tree.nodes.get('Principled BSDF')
        for f in ('Base Color','Emission Color'):p.inputs[f].default_value=(*rgb,1)
        p.inputs['Emission Strength'].default_value=emission
    bpy.data.materials['Orgue | Hammered tin'].node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=.313
    s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.32,.31,.295,1)
    s.world.node_tree.nodes.get('Background').inputs[1].default_value=.048
    # Small bloom restricted to actual emissive highlights.
    t=bpy.data.node_groups.new('Organ loft | halation','CompositorNodeTree')
    s.compositing_node_group=t
    t.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    a=t.nodes.new('CompositorNodeRLayers')
    b=t.nodes.new('CompositorNodeGlare')
    b.inputs['Type'].default_value='Fog Glow'
    b.inputs['Quality'].default_value='Low'
    b.inputs['Threshold'].default_value=1.60
    b.inputs['Strength'].default_value=.66
    b.inputs['Size'].default_value=.49
    out=t.nodes.new('NodeGroupOutput')
    t.links.new(a.outputs['Image'],b.inputs['Image']);t.links.new(b.outputs['Image'],out.inputs[0])
    # Mix with linear luminance for muted walnut, grey stone and antique silver.
    grey=t.nodes.new('CompositorNodeRGBToBW')
    lean=t.nodes.new('ShaderNodeMix');lean.data_type='RGBA'
    lean.inputs[0].default_value=.44
    t.links.new(b.outputs[0],grey.inputs[0])
    t.links.new(b.outputs[0],lean.inputs[6]);t.links.new(grey.outputs[0],lean.inputs[7])
    t.links.new(lean.outputs[2],out.inputs[0])
    a.location=(-790,0);b.location=(-540,0);grey.location=(-302,-225)
    lean.location=(-55,0);out.location=(216,0)
