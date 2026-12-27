"""Retarget the CC0 MakeHuman hm08 hand to key contacts with a constrained 3-link solver."""
from pathlib import Path
import json, numpy as np, bpy,math,runpy
from mathutils import Vector as V
from math import sin,cos,atan2,sqrt,tau
D=Path(__file__).resolve().parent
h=runpy.run_path(str(D/'hands.py'))
skinlib=D/'skintest'
raw=json.loads((D/'realhand_test'/'right_hand.json').read_text())
nailzones=json.loads((D/'realhand_test'/'nail_regions.json').read_text())
nailids=[i for z in nailzones for i in z['faces']]
mesh=h['mesh']
material=h['material']
xyz=np.array(raw['vertices'])
joints=np.array(raw['joints'])
sc=np.array([.98,1.04,.97])
xyz*=sc;joints*=sc
# Fit the forearm inside the poplin cuff, preserving the natural wrist bulges.
u=np.clip((18-xyz[:,1])/48,0.,1.)
xyz[:,2]+=6.7*u
xyz[:,0]+=-3.5*u*u
xyz[:,2]*=1-.105*u
# Shape the metacarpal ridges below the dorsal skin.
x,y,z=xyz.T
def gauss(x):return np.exp(-np.square(x))
skinTone=np.ones((len(x),4))
dorsum=1/(1+np.exp(-(z-1.5)*.94))
for j in range(1,5):
    a,b,c=joints[j,0]
    path=a*(.42+.58*y/b)
    ridge=gauss((x-path)/4.7)*gauss((y-53)/39)*dorsum
    z+=1.33*ridge
    skinTone[:,:3]-=ridge[:,None]*[.075,.023,.02]
    for q in range(3):
        a,b,c=joints[j,q]
        pink=gauss((x-a)/10.5)*gauss((y-b)/9.5)*np.clip((z-c)/4,0,1)
        skinTone[:,:3]-=pink[:,None]*[.102,.286,.33]
        if q==0:z+=1.66*pink
vein=gauss((x-6-.13*y-4*np.sin(y/15))/3.7)*gauss((y-44)/44)*dorsum
skinTone[:,:3]-=vein[:,None]*[.22,.038,.016]
z+=.58*vein
skinTone=np.maximum(skinTone,.33)
names=['finger%d-%d.R'%(i,k) for i in range(1,6) for k in range(1,4)]
wt=np.array([[d.get(n,0) for n in names] for d in raw['weights']])
wt=np.column_stack([np.maximum(0,1-wt.sum(axis=1)),wt])
wt/=wt.sum(axis=1,keepdims=True)
weights=[]
for v in wt.T:
    ids=np.flatnonzero(v>.00001)
    weights.append((ids,v[ids,None]))
lengths=np.linalg.norm(np.diff(joints,axis=1),axis=2)
phalanges=np.diff(joints,axis=1)/lengths[:,:,None]
# Precompute the angle combinations of the proximal and distal links for each digit.
tables=[]
for i in range(5):
    flex=np.linspace(.012,1.46 if i else .82,180)
    angles=np.array([flex*0,flex,flex*(1.57 if i else 1.55)]).T
    dx=np.cos(angles)@lengths[i];dz=np.sin(angles)@lengths[i]
    tables.append((np.hypot(dx,dz),angles-np.arctan2(dz,dx)[:,None]))
def motion(w,sg,tips):
    vout=np.zeros_like(xyz)
    ids,wts=weights[0]
    vout[ids]=xyz[ids]*wts
    for i in range(5):
        tip=tips[i]
        ref=np.array([(tip[0]-w.x)*sg,tip[1]-w.y,tip[2]-w.z])
        zpress=ref[2]-[6.85,5.83,5.83,5.47,4.85][i]
        ref[2]=zpress+[1.8,1.,1.,1.,1.][i]
        # Target the pad rather than the edge of the nail.
        ref[1]+=1.1
        pos=joints[i,0].copy()
        ray=ref-pos
        dist=np.linalg.norm(ray)
        axis=ray/dist
        across=np.array((axis[1],-axis[0],0.))
        across/=np.linalg.norm(across)
        up=np.cross(across,axis)
        lengths0,angles=tables[i]
        j=np.searchsorted(-lengths0,-dist)
        j=max(1,min(len(lengths0)-1,j))
        f=np.clip((dist-lengths0[j-1])/(lengths0[j]-lengths0[j-1]),0.,1.)
        theta=angles[j-1]*(1-f)+angles[j]*f
        k=dist/(lengths0[j-1]*(1-f)+lengths0[j]*f)
        # Distal phalanx remains rigid while its pad settles onto the moving surface.
        for ph in range(3):
            new=axis*cos(theta[ph])-up*sin(theta[ph])
            old=phalanges[i,ph]
            rot=np.array(V(old).rotation_difference(V(new)).to_matrix())
            if i==0:
                from mathutils import Quaternion
                rot=np.array(Quaternion(V(new),.19+.19*ph).to_matrix())@rot
            ids,wts=weights[1+3*i+ph]
            off=xyz[ids]-joints[i,ph]
            q=off@rot.T+np.outer(off@old,new*(k-1))+pos
            if ph==2:
                low=np.min(q[wts[:,0]>.76,2])
                dz=zpress-.2-low
                q[:,2]+=dz*np.clip((off@old)/lengths[i,ph]*1.35,0,1)
            vout[ids]+=q*wts
            pos+=new*(lengths[i,ph]*k)
    vout[:,0]*=sg
    vout+=np.array(w)
    return vout

def texture(name,color=False):
    im=bpy.data.images.load(str(skinlib/name),check_existing=True)
    if not color:im.colorspace_settings.name='Non-Color'
    im.pack()
    return im
def surface(nail=False):
    m=material('Nail enamel • natural' if nail else 'Hands • Aksel','c4836a',.34 if nail else .515)
    nt=m.node_tree
    def image(filename,loc,color=False):
        a=nt.nodes.new('ShaderNodeTexImage')
        a.image=texture(filename,color)
        a.location=loc
        return a
    p=nt.nodes.get('Principled BSDF')
    diffuse=image('Aksel_Skin_diffuse.png',(-880,455),True)
    n=image('Aksel_Skin_NRM.png',(-890,-285))
    spec=image('Aksel_Skin_SPEC.png',(-890,85))
    norm=nt.nodes.new('ShaderNodeNormalMap')
    norm.location=(-422,-320)
    nt.links.new(n.outputs[0],norm.inputs['Color'])
    norm.inputs['Strength'].default_value=.32 if nail else .59
    nt.links.new(norm.outputs[0],p.inputs['Normal'])
    color=nt.nodes.new('ShaderNodeMixRGB')
    color.location=(-330,413)
    color.blend_type='MIX' if nail else 'MULTIPLY'
    color.inputs[0].default_value=.34 if nail else .6
    color.inputs[2].default_value=(.69,.385,.31,1.) if nail else (.82,.621,.53,1)
    nt.links.new(diffuse.outputs[0],color.inputs[1])
    attr=nt.nodes.new('ShaderNodeVertexColor')
    attr.layer_name='Tint'
    tint=nt.nodes.new('ShaderNodeMixRGB')
    tint.blend_type='MULTIPLY'
    tint.inputs[0].default_value=.95
    nt.links.new(color.outputs[0],tint.inputs[1])
    nt.links.new(attr.outputs['Color'],tint.inputs[2])
    nt.links.new(tint.outputs[0],p.inputs['Base Color'])
    ramp=nt.nodes.new('ShaderNodeMapRange')
    ramp.location=(-475,75)
    ramp.inputs['To Min'].default_value=.31
    ramp.inputs['To Max'].default_value=.56
    nt.links.new(spec.outputs[0],ramp.inputs[0])
    nt.links.new(ramp.outputs[0],p.inputs['Specular IOR Level'])
    p.inputs['Subsurface Weight'].default_value=.035 if nail else .065
    p.inputs['Subsurface Scale'].default_value=.0017
    if nail:p.inputs['Coat Weight'].default_value=.135
    return m
def build(plan):
    C=bpy.data.collections.new('Performer • Hands')
    bpy.context.scene.collection.children.link(C)
    ns=h['cuff'].__globals__
    ns['C']=C
    ns['cotton']=material('Poplin','efeada',.7,0,.16)
    ns['stitch']=material('Cuff seam','cbc6b6',.78)
    ns['navy']=material('Twill','191f2f',.67,0,.38)
    ns['piping']=material('Pressed seam','151b27',.62)
    ns['horn']=material('Horn','262529',.31,.13)
    mats=[surface(False),surface(True)]
    for side,sg in [('L',-1),('R',1)]:
        ctrl=h['cuff'](sg,side)
        for fr,(w,tips) in enumerate(plan[side],1):
            ctrl.location=V(w)*.001
            ctrl.rotation_euler=(0,sg*.026,sg*(.119+(abs(w.x)-96)*.0006))
            ctrl.keyframe_insert(data_path='location',frame=fr)
            ctrl.keyframe_insert(data_path='rotation_euler',frame=fr)
            v=motion(w,sg,tips)
            if fr==1:
                faces=[f[::sg] for f in raw['faces']]
                hand=mesh('Hand.'+side,v,faces,mats,2)
                for i in nailids:hand.data.polygons[i].material_index=1
                attr=hand.data.color_attributes.new(name='Tint',domain='POINT',type='FLOAT_COLOR')
                attr.data.foreach_set('color',np.array(skinTone,dtype='f').ravel())
                uv=hand.data.uv_layers.new(name='HM08')
                corners=[z for f in raw['face_uv'] for z in f[::sg]]
                uv.data.foreach_set('uv',np.asarray(raw['uv'],dtype='f')[corners].ravel())
                hand.shape_key_add(name='Basis',from_mix=False)
                keys=hand.data.shape_keys
                keys.use_relative=False
            else:
                k=hand.shape_key_add(name='Pose %03d'%fr,from_mix=False)
                k.data.foreach_set('co',(np.asarray(v,dtype='f')*.001).ravel())
                k.interpolation='KEY_LINEAR'
            if fr in (1,300):
                keys.eval_time=(fr-1)*10.
                keys.keyframe_insert(data_path='eval_time',frame=fr)
        for layer in keys.animation_data.action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for kp in fc.keyframe_points:kp.interpolation='LINEAR'
        print('Animated hm08',side,flush=True)

