import bpy,math
from mathutils import Vector
def illuminate():
    s=bpy.context.scene
    s.eevee.use_shadows=True
    s.eevee.use_raytracing=True
    s.eevee.use_fast_gi=True
    s.eevee.fast_gi_distance=.102
    s.eevee.fast_gi_method='AMBIENT_OCCLUSION_ONLY'
    s.eevee.fast_gi_ray_count=4
    s.eevee.fast_gi_step_count=12
    s.eevee.fast_gi_quality=.67
    s.eevee.fast_gi_thickness_near=.022
    s.eevee.shadow_pool_size='1024'
    s.eevee.ray_tracing_options.trace_max_roughness=.4
    s.eevee.ray_tracing_options.screen_trace_thickness=.009
    s.eevee.ray_tracing_options.screen_trace_quality=.65
    for l in bpy.data.lights:
        if l.name.startswith('West'):continue
        l.shadow_maximum_resolution=.00019
        l.use_shadow_jitter=False
        if l.name.startswith('Loft glow'):l.energy*=.5
    def change(name,pos,power,size,sz2,rgb,target):
        light=bpy.data.objects.get(name)
        if light==None:
            d=bpy.data.lights.new(name,'AREA')
            light=bpy.data.objects.new(name,d)
            bpy.data.collections['Studio'].objects.link(light)
        light.location=pos
        light.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
        u=light.data
        u.energy=power;u.shape='RECTANGLE';u.size=size;u.size_y=sz2;u.color=rgb
        u.use_custom_distance=True;u.cutoff_distance=4
        return u
    change('Window',(-.465,-.32,1.52),13.7,.205,.28,(1,.89,.795),(.04,-.065,.852))
    change('Fill',(.85,-.674,1.56),8,.69,.48,(.83,.89,1),(.02,-.072,.83))
    change('Rim',(.4,.73,1.81),31,.87,.54,(1,.72,.56),(.02,-.3,.69))
    a=change('Stripbox',(-.255,.102,1.65),5.2,.023,.26,(.95,.97,1),(.07,-.033,.83))
    a.specular_factor=.85
    bpy.data.objects['Pedal_fill'].data.energy=9
    bpy.data.objects['Pedal_fill'].location=(.15,-.64,.57)
    change('Bounce',(.66,-1.35,1.23),9,.72,.47,(.8,.87,1),(.10,-.76,.66))
    s.world.node_tree.nodes.get('Background').inputs[1].default_value=.23
    change('Score lamp',(0,-.08,1.266),2.55,.39,.085,(1,.695,.354),(0,.13,1.028))
    change('Stopboard glow',(-.59,-.51,1.28),6.15,.34,.48,(1,.56,.28),(-.56,0,.935))
    change('Stopboard glow right',(.53,-.51,1.23),5.65,.21,.51,(1,.61,.35),(.57,0,.871))
