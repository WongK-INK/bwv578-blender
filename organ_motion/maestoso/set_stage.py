"""Second cut. Work from the editable original church project, in metres at 30fps."""
import os, math, sys, bpy, runpy
from pathlib import Path
from mathutils import Vector
from math import pi, sin, cos, tau
D=Path(__file__).resolve().parent
S=bpy.context.scene
C=bpy.data.collections['Cathedral']
O=bpy.data.objects
B=bpy.data
def module(name):return runpy.run_path(str(D/(name+'.py')))
def val(k,v):return float(os.getenv(k,str(v)))
BREAD=val('BOUNCE',.19)
FRONT=val('FOREGROUND',.37)
LOGE=val('LOGE',.75)
CUT1,CUT2=148,220
def stage():
    for o in list(B.collections['Cameras'].objects): B.objects.remove(o,do_unlink=True)
    for k in list(S.timeline_markers): S.timeline_markers.remove(k)
    for o in list(C.objects):
        if o.animation_data: o.animation_data_clear()
        o.hide_render=False
    for d in list(B.cameras):
        if d.users==0:B.cameras.remove(d)
    S.name='BWV 578 | Maestoso'
    S.frame_start=1;S.frame_end=300;S.render.fps=30;S.render.fps_base=1.
    S.render.resolution_x=1920;S.render.resolution_y=1080;S.render.resolution_percentage=100
    S.render.use_file_extension=True
    S.render.use_sequencer=False
    S.render.use_overwrite=False
    S.render.filepath='//../渲染/静谧版帧/B_'
    S.render.image_settings.file_format='PNG'
    S.render.image_settings.color_mode='RGB'
    S.render.image_settings.color_depth='8'
    S.render.image_settings.compression=20
    S.view_settings.look='AgX - Medium High Contrast'
    S.view_settings.exposure=val('EV',-.985)
    S.view_settings.gamma=val('GAMMA',1.033)
    S.world.node_tree.nodes['Background'].inputs[1].default_value=.046
    nt=S.compositing_node_group
    nt.nodes['Mix'].inputs[0].default_value=val('MONO',.37)
    nt.nodes['Glare'].inputs['Threshold'].default_value=2.15
    nt.nodes['Glare'].inputs['Strength'].default_value=.40
    nt.nodes['Glare'].inputs['Quality'].default_value='High'
    # Chamber music desk. Keep the ivories below the shoulder of the tone curve.
    for o in S.objects:
        if o.type!='LIGHT': continue
        l=o.data
        if o.name not in C.objects:
            l.energy*={'Window':.68,'Fill':.65,'Rim':.61,'Stripbox':.62,'Score lamp':.70,
                       'Bounce':.76,'Stopboard glow':.99,'Stopboard glow right':.86}.get(o.name,.72)
            if o.name in ['Window','Stripbox']:l.color=(1,.925,.826)
            if o.name=='Score lamp':l.color=(1,.732,.453)
        if o.name.startswith('Candlelight') and o.name in C.objects:
            l.energy*=1.67
    def area(label,p,at,w,h,strength,tint=(1,.9,.78),spec=.6):
        L=B.lights.new('Indirect • '+label,'AREA')
        L.shape='RECTANGLE';L.size=w;L.size_y=h;L.energy=strength;L.color=tint
        L.specular_factor=spec
        L.use_custom_distance=True;L.cutoff_distance=24.
        o=B.objects.new(label,L);C.objects.link(o)
        o.location=Vector(p)+Vector((50,0,0))
        o.rotation_euler=(Vector(at)-Vector(p)).to_track_quat('-Z','Y').to_euler()
        return o
    O['High south'].data.energy=257*LOGE
    O['High north'].data.energy=76*LOGE
    O['Under gallery'].data.energy=46*BREAD
    O['Console'].data.energy=11*LOGE
    O['Window.001'].data.energy=31*LOGE
    O['Cove'].data.energy=21*BREAD
    # Broad sources from openings outside the camera, no footlights.
    area('Stone bounce',(-.27,-9.61,4.48),(0,-.42,6.0),8,6,188*BREAD,(1,.908,.785),.35)
    area('Clerestory reflection',(-3.95,-3.35,8.0),(0,-1.65,9.31),.61,5.44,55*LOGE,(1,.91,.77),.83)
    area('Gilding, right',(4.28,-3.42,9.14),(0,-1.38,10.37),.82,4.62,59*LOGE,(1,.928,.825),.69)
    area('Vault bounce',(.10,-9.20,8.37),(0,-3.1,13.1),7.6,4,134*BREAD,(1,.956,.89),.35)
    for k in (-1,1):
        # Side light picks up the pilasters and falls away under the gallery.
        area('Aisle bounce',(k*8.72,-9.84,5.9),(k*5.91,-7.57,4.57),3.5,5.46,105*FRONT,(1.,.823,.60),.3)
        area('Nave bounce',(k*2.55,-14.,5.54),(k*6.11,-8.5,5.34),2.36,5.20,82*FRONT,(1,.877,.714),.28)
        area('Return',(k*7.34,-6.4,6.2),(k*10.63,-4.,4.23),2.42,4.6,43*FRONT,(1,.83,.63),.32)
        area('Low return',(k*2.7,-4.9,1.5),(k*1.58,-.49,2.7),2.04,2.75,13.4*BREAD,(1,.852,.706),.3)
    for name,tint,glow in [('Amber blown glass',(1,.63,.285),2.37),('Opal light',(1,.785,.493),4.45),
                             ('Orgue | Aged leaf',(.515,.304,.095),.038),('Orgue | Chased rim',(.773,.501,.22),.044)]:
        m=B.materials[name];p=m.node_tree.nodes['Principled BSDF']
        for at in ('Base Color','Emission Color'):p.inputs[at].default_value=(*tint,1)
        p.inputs['Emission Strength'].default_value=glow
    for ob in C.objects:
        if ob.type!='LIGHT':continue
        if ob.name.startswith('Aisle'):ob.data.energy*=.95
        if ob.name.startswith('Pier'):ob.data.energy*=.8
        if ob.name.startswith('Skylight'):ob.data.energy*=1.57
    mat=B.materials['Orgue | Hammered tin']
    p=mat.node_tree.nodes['Principled BSDF']
    p.inputs['Emission Strength'].default_value=.277*LOGE
    p.inputs['Roughness'].default_value=.199
    # Slightly varied reflectance, scaled to the actual metal sheet and seams.
    t=mat.node_tree
    n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=6.32
    n.inputs['Detail'].default_value=5.3;n.inputs['Roughness'].default_value=.566
    tex=t.nodes.new('ShaderNodeTexCoord');t.links.new(tex.outputs['Object'],n.inputs[0])
    r=t.nodes.new('ShaderNodeMapRange');r.inputs['To Min'].default_value=.124;r.inputs['To Max'].default_value=.306
    t.links.new(n.outputs[0],r.inputs[0]);t.links.new(r.outputs[0],p.inputs['Roughness'])
    bump=t.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value=.24;bump.inputs['Distance'].default_value=.00072
    t.links.new(n.outputs[0],bump.inputs['Height']);t.links.new(bump.outputs[0],p.inputs['Normal'])
    tex.location=(-850,-360);n.location=(-630,-360);bump.location=(-240,-650);r.location=(-266,-298)
    if (D/'carving.py').is_file():module('carving')['build']()
    # Preserve the old key actions. Only the cameras and room lighting change.
    for o in C.objects:
        for k,h in [(1,True),(CUT1,False)]:
            o.hide_render=h;o.keyframe_insert(data_path='hide_render',frame=k)
    S.frame_set(1)
    first,later,final=cameras()
    S.camera=first;S.frame_set(1)
    for sc in B.screens:
        for a in sc.areas:
            if a.type=='VIEW_3D':
                sp=a.spaces.active;sp.camera=first;sp.region_3d.view_camera_zoom=5
                sp.region_3d.view_perspective='CAMERA';sp.overlay.show_overlays=False
    S['分镜']='1 双层琴键   ·   148 银管与雕饰   ·   220 中殿全景'
    S['灯光']='柔和的侧上方暖白光，灰石与奶油色的自然反光'
    bpy.context.preferences.filepaths.save_version=0

def cameras():
    # Fixed orientation. No orbit, pan, tilt or change of horizon inside any shot.
    def camera(name,frame,eye,at,focal,ratio,end,aperture=0,shift=0,focus=0):
        d=B.cameras.new(name);d.clip_end=38;d.clip_start=.016;d.passepartout_alpha=1
        d.shift_y=shift
        o=B.objects.new(name,d);B.collections['Cameras'].objects.link(o)
        o.location=eye;o.rotation_euler=(Vector(at)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        if aperture:
            d.dof.use_dof=True;d.dof.aperture_fstop=aperture;d.dof.aperture_blades=9
            d.dof.focus_distance=(Vector(at)-Vector(eye)).length+focus
        for i,p in [(frame,focal),(end,focal*ratio)]:
            d.lens=p;d.keyframe_insert(data_path='lens',frame=i)
        S.timeline_markers.new(name,frame=frame).camera=o
        return o
    a=camera('I   |   Manuels',1,(.349,-.666,1.388),(.067,.014,.854),47.5,1.029,CUT1-1,6.4,0,-.006)
    b=camera('II  |   Grand orgue',CUT1,(46.22,-10.12,5.78),(50.12,-1.44,10.755),32.5,1.019,CUT2-1)
    c=camera('III |   Nef',CUT2,(50,-17.34,2.25),(50,-1.76,9.01),25.8,1.017,300)
    return a,b,c

def cycles(samples):
    S.render.engine='CYCLES'
    S.cycles.device='CPU'
    S.render.threads_mode='FIXED';S.render.threads=int(val('THREADS',10))
    S.cycles.samples=int(samples)
    S.cycles.max_bounces=4
    S.cycles.diffuse_bounces=2
    S.cycles.glossy_bounces=2
    S.cycles.transmission_bounces=1
    S.cycles.sample_clamp_indirect=3.
    S.cycles.use_adaptive_sampling=True
    S.cycles.adaptive_threshold=.032
    S.cycles.adaptive_min_samples=min(12,int(samples))
    S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE'
    S.cycles.use_animated_seed=False;S.cycles.seed=578
    S.render.use_persistent_data=True
def keys_engine(samples=40):
    S.render.engine='BLENDER_EEVEE'
    S.eevee.taa_render_samples=int(samples)
    S.eevee.use_raytracing=True
    S.eevee.use_fast_gi=True
    S.eevee.fast_gi_method='AMBIENT_OCCLUSION_ONLY'
    S.eevee.fast_gi_distance=.044
    S.eevee.fast_gi_quality=.79
    S.eevee.fast_gi_ray_count=4
    S.eevee.fast_gi_step_count=14
    S.eevee.ray_tracing_options.screen_trace_thickness=.003
    S.eevee.ray_tracing_options.screen_trace_quality=.8
    S.render.use_persistent_data=True
    S.render.use_motion_blur=True
    S.render.motion_blur_shutter=.28
    S.render.motion_blur_position='CENTER'
    S.eevee.motion_blur_steps=1
def proofs():
    tag=os.getenv('TAG','p')
    if os.getenv('ENGINE','C')=='C':
        cycles(val('NS',9))
    else:
        keys_engine(val('NS',40))
    S.render.resolution_percentage=int(val('PCT',50))
    S.render.use_overwrite=True
    for ii in os.getenv('CHECK','260,180,50').split(','):
        f=int(ii);S.frame_set(f)
        print('SHOT',f,S.camera.name,flush=True)
        S.render.filepath=str(D/(tag+'_%03d.png'%f))
        bpy.ops.render.render(write_still=True)

if __name__=='__main__':
    stage()
    if os.getenv('CHECK'):proofs()
