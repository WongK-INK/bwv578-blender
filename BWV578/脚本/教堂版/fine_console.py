"""Fine joinery and keytops for the BWV 578 console. The original key objects
and their pivots, local contact positions, controllers and animation survive.
Invoke once on a fresh console before the camera and performer passes.
"""
from math import cos, sin, pi, tau
import bpy


def rgb(h):
    return tuple(((c/255+.055)/1.055)**2.4 if c>10 else c/3294.6
                 for c in bytes.fromhex(h))+(1.,)


def finish(name,colors,rough,coat=0.,metal=0.,sheen=0.,grain=None,depth=0.,warp=.18):
    m=bpy.data.materials.new('Console • '+name)
    m.diffuse_color=rgb(colors[len(colors)//2])
    m.use_nodes=True
    tree=m.node_tree
    bs=tree.nodes.get('Principled BSDF')
    bs.location=(130,60)
    tree.nodes.get('Material Output').location=(480,60)
    for k,v in [('Base Color',m.diffuse_color),('Roughness',rough),
                ('Coat Weight',coat),('Coat Roughness',max(.13,rough*.74)),
                ('Metallic',metal),('Sheen Weight',sheen)]:
        bs.inputs[k].default_value=v
    if grain is None:
        return m
    def node(kind,x,y):
        k=tree.nodes.new('ShaderNode'+kind)
        k.location=(x,y)
        return k
    link=tree.links.new
    tc=node('TexCoord',-1450,110)
    oi=node('ObjectInfo',-1450,-165)
    coords=node('VectorMath',-1230,110)
    coords.operation='MULTIPLY'
    link(tc.outputs['Object'],coords.inputs[0])
    coords.inputs[1].default_value=grain
    # Each part takes a different cut from the log, in object space.
    at=node('VectorMath',-1020,110)
    at.operation='ADD'
    link(coords.outputs[0],at.inputs[0])
    link(oi.outputs['Random'],at.inputs[1])
    def noise(scale,y,distortion):
        n=node('TexNoise',-801,y)
        n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=3.2
        n.inputs['Roughness'].default_value=.59
        n.inputs['Distortion'].default_value=distortion
        link(at.outputs[0],n.inputs['Vector'])
        return n.outputs['Fac']
    broad=noise(1.,215,warp)
    fibres=noise(6.4,-130,.095)
    layers=node('MixRGB',-550,180)
    layers.inputs[0].default_value=.28
    link(broad,layers.inputs[1])
    link(fibres,layers.inputs[2])
    ramp=node('ValToRGB',-315,190)
    cr=ramp.color_ramp
    cr.interpolation='EASE'
    for el,u,h in zip((cr.elements[0],cr.elements.new(.5),cr.elements[-1]),(.285,.5,.715),colors):
        el.position=u
        el.color=rgb(h)
    link(layers.outputs[0],ramp.inputs[0])
    link(ramp.outputs[0],bs.inputs['Base Color'])
    rough_map=node('MapRange',-307,-124)
    rough_map.inputs['To Min'].default_value=max(.1,rough-.064)
    rough_map.inputs['To Max'].default_value=rough+.064
    link(fibres,rough_map.inputs['Value'])
    link(rough_map.outputs[0],bs.inputs['Roughness'])
    if depth:
        bump=node('Bump',-79,-350)
        bump.inputs['Distance'].default_value=depth
        bump.inputs['Strength'].default_value=.21
        link(fibres,bump.inputs['Height'])
        link(bump.outputs[0],bs.inputs['Normal'])
    return m


def build():
    if bpy.data.collections.get('Fine console • fittings'):
        return
    C=bpy.data.collections.new('Fine console • fittings')
    bpy.context.scene.collection.children.link(C)
    O=bpy.data.objects
    vertical=finish('French walnut | stiles',('2f1915','532d21','865338'),.305,.24,
                    grain=(93,83,3.6),depth=.000064,warp=.54)
    horizontal=finish('French walnut | rails',('2e1712','532d1e','885438'),.30,.26,
                      grain=(3.2,84,82),depth=.000064,warp=.52)
    rose=finish('Dark walnut moulding',('1b0e0d','331915','59321f'),.235,.32,
                grain=(4.2,92,112),depth=.000034,warp=.35)
    jamb=finish('Rosewood drawstop panel',('1c0e0e','301916','4e261e'),.29,.29,
                grain=(96,80,4.9),depth=.000037,warp=.43)
    resin=finish('Satin ivory composite',('e2d8c0','efe9da','f5f2ea'),.236,.28,
                 grain=(240,13,94),depth=.000012,warp=.25)
    fronts=finish('Polished ivory lip',('d0bda1','e0d3b9','e9dfc9'),.283,.19,
                  grain=(165,102,16),depth=.000019,warp=.18)
    spruce=finish('Key stick',('855e3a','bc925e','e3c294'),.46,
                  grain=(203,9,141),depth=.000081)
    ebony=finish('Burnished ebony',('0b0c0f','151518','292629'),.205,.35,
                 grain=(256,8,180),depth=.000018,warp=.19)
    ebonite=finish('Turned ebonite',('161519',),.205,.48)
    ink=finish('Engraver ink',('281d16',),.46)
    bone=finish('Porcelain',('f2e8ce',),.26,.31)
    gold=finish('Aged brass',('b18a56',),.297,.12,.79)
    red=finish('Wool bushing',('271c19','392522','503530'),.84,0,0,.14,
               grain=(754,764,784),depth=.0006)
    ash=finish('Quarter sawn ash',('74593e','9e7c59','c5a77f'),.374,.14,
               grain=(105,3.7,122),depth=.00008)
    sharps=finish('Pedal sharps',('251716','3f2921','65452e'),.33,.24,
                  grain=(99,4,119),depth=.00006)

    def bevel(o,w,n=4):
        md=next((md for md in o.modifiers if md.type=='BEVEL'),None)
        if md is None:
            md=o.modifiers.new('Hand eased edges','BEVEL')
        md.width=w
        md.segments=n
        md.harden_normals=True
        md.use_clamp_overlap=True
        md.profile=.55
    def put(name,verts,faces,m):
        d=bpy.data.meshes.new(name)
        d.from_pydata(verts,[],faces)
        d.materials.append(m)
        d.update()
        o=O.new(name,d)
        C.objects.link(o)
        return o
    def box(name,x,y,z,w,d,h,m,r=.00035):
        o=put(name,[(a*w/2,b*d/2,e*h/2) for e in (-1,1) for a,b in
              ((-1,-1),(1,-1),(1,1),(-1,1))],
              [(3,2,1,0),(4,5,6,7)]+[(k,(k+1)%4,(k+1)%4+4,k+4) for k in range(4)],m)
        o.location=(x,y,z)
        if r:bevel(o,r,3)
        return o
    def assign(o,m):
        o.data.materials[0]=m
    def annulus(name,x,y,z,r,q,m):
        verts=[];faces=[]
        N=48;M=8
        for i in range(N):
            for j in range(M):
                a=i*tau/N
                b=j*tau/M
                radius=r+q*cos(b)
                verts.append((radius*cos(a),-q*sin(b),radius*sin(a)))
                s=i*M+j;t=((i+1)%N)*M+j
                faces.append((s,t,t-j+(j+1)%M,s-j+(j+1)%M))
        o=put(name,verts,faces,m)
        o.location=(x,y,z)
        for p in o.data.polygons:p.use_smooth=True

    # Build short vertical lofts with original key origins. The keytops retain
    # the exact original playing height and leave the original clearances.
    def refine(o):
        xyz=[tuple(v.co) for v in o.data.vertices]
        z0=min(z for x,y,z in xyz)
        top=max(z for x,y,z in xyz)
        tip=min(y for x,y,z in xyz)
        outline=[(x,y) for x,y,z in xyz if abs(z-z0)<1e-6]
        black=o['accidental']
        if black:
            # The upper ebony block has a slightly raked nose and tapered cheeks.
            stations=[(z0,1.,.0003),(top-.0133,1.,0.),(top,.855,.00165)]
            mats=[ebony]
        else:
            stations=[(z0,.985,.00065),(top-.00365,.985,.00065),
                      (top-.0029,1.,-.00125),(top,1.,-.00125)]
            mats=[resin,fronts,spruce]
        verts=[];faces=[];materials=[]
        n=len(outline)
        for z,taper,dy in stations:
            for x,y in outline:
                verts.append((x*taper,y+(dy if abs(y-tip)<1e-6 else 0),z))
        faces.append(tuple(reversed(range(n))))
        materials.append(0 if black else 2)
        for j in range(len(stations)-1):
            for i,(x,y) in enumerate(outline):
                k=(i+1)%n
                a=j*n+i;b=j*n+k
                faces.append((a,b,b+n,a+n))
                if black or j==2:mi=0
                elif j==0 and abs(y-tip)<1e-6 and abs(outline[k][1]-tip)<1e-6:mi=1
                else:mi=2
                materials.append(mi)
        faces.append(tuple(range(len(verts)-n,len(verts))))
        materials.append(0)
        d=bpy.data.meshes.new(o.name+' • finished')
        d.from_pydata(verts,[],faces)
        for m in mats:d.materials.append(m)
        for f,i in zip(d.polygons,materials):f.material_index=i
        d.update()
        o.data=d
        bevel(o,.00094 if black else .00072,5)

    for group,y,z in [('Manual_I',-.108,.8),('Manual_II',.011,.87)]:
        for o in list(bpy.data.collections[group].objects):
            if 'midi_note' in o:refine(o)
        # Felt sits just under the fallboard, above the highest black key.
        box(group+' • wool damper strip',0,y+.117,z+.0153,.847,.010,.0046,red,.0009)
        box(group+' • shadow rail',0,y+.122,z+.0192,.85,.009,.004,rose,.0008)
        if group=='Manual_II':
            box('Upper fallboard',0,.157,.898,.854,.054,.023,horizontal,.0027)
        box(group+' • keybed felt',0,y+.01,z-.030,.846,.023,.0045,red,.00085)
        box(group+' • rubbed rail',0,y-.0055,z-.052,.852,.01,.0045,rose,.0015)
    for o in bpy.data.collections['Pedal'].objects:
        if 'midi_note' not in o:continue
        assign(o,sharps if o['accidental'] else ash)
        bevel(o,.0037 if o['accidental'] else .00245,5)

    for o in bpy.data.collections['Cabinet'].objects:
        n=o.name
        m=o.data.materials[0].name
        if m=='Walnut' or m=='Panel':
            assign(o,vertical if ('Support' in n or 'Jamb' in n or n=='Rear') else horizontal)
        elif m=='Brass':assign(o,gold)
        elif m=='Edge':assign(o,rose)
        elif m=='Inlay' and 'Jamb' in n:assign(o,jamb)
        elif m=='Felt':assign(o,red)
        if 'Cheek' in n:bevel(o,.0045,6)
    # Shadow mouldings on the underside of the case and the music desk.
    box('Desk • rolled bead',0,.124,.914,.881,.009,.011,horizontal,.0038)
    box('Sill • scotia',0,-.102,.707,1.326,.026,.014,rose,.005)
    box('Sill • ovolo',0,-.108,.701,1.315,.012,.008,horizontal,.003)
    for sign in (-1,1):
        x=sign*.670
        for y in (-.053,.21):
            box('Panel • stile',x,y,.36,.011,.019,.617,vertical,.0031)
        for h in (.06,.66):
            box('Panel • lower rail',x,.079,h,.012,.253,.019,horizontal,.0036)
    banks=[
        [('SUBBASS','16'),('OCTAVBASS','8'),('POSAUNE','16'),
         ('PRINZIPAL','8'),('GEDACKT','8'),('GAMBE','8'),
         ('OCTAVE','4'),('SPITZFLÖTE','4'),('QUINTE','2 2/3'),
         ('SUPER OCT.','2'),('MIXTUR','IV'),('TROMPETE','8'),
         ('II / I',''),('I / PED',''),('II / PED','')],
        [('VIOLON','16'),('CHORALB.','4'),('FAGOTT','16'),
         ('SALICIONAL','8'),('ROHRFLÖTE','8'),('PRINZIPAL','4'),
         ('KOPPELFL.','4'),('NASAT','2 2/3'),('WALDFLÖTE','2'),
         ('TERZ','1 3/5'),('SCHARFF','III'),('OBOE','8'),
         ('TREMULANT',''),('KRUMMHORN','8'),('QUINTFL.','1 1/3')]]
    for bank,side in zip(banks,'LR'):
        for i,(name,pitch) in enumerate(bank,1):
            prefix=f'{side}_Stop_{i:02}'
            cap=O[prefix+'_Cap']
            assign(cap,bone)
            assign(O[prefix+'_Core'],ebonite)
            assign(O[prefix+'_Grip'],ebonite)
            assign(O[prefix+'_Ring'],gold)
            x,y,z=cap.location
            face=y-.0015
            annulus(prefix+' • collar',x,y+.013,z,.0189,.00073,ebonite)
            annulus(prefix+' • bezel',x,face+.00032,z,.0152,.00052,gold)
            annulus(prefix+' • incised ring',x,face-.000015,z,.0134,.00015,ink)
            for row,delta,size in [(name,.002 if pitch else 0,min(.0053,.036/len(name))),
                                   (pitch+("'" if pitch and pitch[0].isdigit() else ''),-.003,.005)]:
                if not row:continue
                d=bpy.data.curves.new(prefix+' • inscription','FONT')
                d.body=row
                d.align_x='CENTER';d.align_y='CENTER'
                d.size=size
                d.resolution_u=3
                d.extrude=.000015
                d.materials.append(ink)
                o=O.new(prefix+' • '+row,d)
                C.objects.link(o)
                o.location=(x,face-.000045,z+delta)
                o.rotation_euler.x=pi/2
    print('Console detailing complete, 122 refined manual keys and 30 engraved stops')
