"""Detail the lower case for the pedal tracking shots. The sixty-one keys of each manual and thirty pedals keep their original hinges."""
import bpy
from craft import Craft,col,form,light,B,link
from math import pi,sin,cos,tau
def build():
    C=col('Lower case • 脚键台')
    m=lambda s:B.materials['Console • '+s]
    gold=m('Aged brass');dark=m('Turned ebonite');red=m('Wool bushing');bone=m('Porcelain')
    rail=m('French walnut | rails');rose=m('Dark walnut moulding');side=m('French walnut | stiles')
    old=form('Pistons · Antique bronze',(.252,.119,.041),.29,.76)
    brass=form('Pistons · Satin caps',(.64,.397,.15),.295,.76,.04)
    lamp=form('Toe recess · cased opaline',(.86,.615,.361),.34,0,1.65)
    # Tapered dark pearwood caps, with a sloping nose. Keep the original
    # mesh origin, travel and contact surface, including the front of each sharp.
    for key in B.collections['Pedal'].objects:
        if 'midi_note' not in key:continue
        if not key['accidental']:
            key.modifiers[0].width=.00316
            continue
        prof=[(-.014,.0195,-.282),(.016,.0195,-.282),(.019,.01935,-.281),
              (.028,.01935,-.281),(.054,.0188,-.274),(.060,.0183,-.270)]
        pts=[p for z,r,t in prof for p in ((-r,t,z),(r,t,z),(r,0,z),(-r,0,z))]
        fs=[(3,2,1,0)]+[(4*j+k,4*j+(k+1)%4,4*j+4+(k+1)%4,4*j+4+k) for j in range(len(prof)-1) for k in range(4)]+[(20,21,22,23)]
        mesh=B.meshes.new(key.name+' · stepped pearwood')
        mesh.from_pydata(pts,[],fs);mesh.update()
        for mat in (m('Quarter sawn ash'),m('Pedal sharps'),m('Burnished ebony')):mesh.materials.append(mat)
        for poly in mesh.polygons:
            poly.material_index=0 if poly.index<=4 else (2 if poly.index<=8 else 1)
        key.data=mesh
        key.modifiers[0].width=.0032
    g=Craft(C,label='脚键 · ')
    b=g.box
    for sgn in [-1,1]:
        for z,w,y in [(.078,.005,-.201),(.072,.004,-.232)]:
            b(gold,sgn*.603,y,z,w,.64,.004)
        b(rose,sgn*.61,-.212,.065,.014,.71,.037)
        b(rail,sgn*.597,-.212,.089,.027,.704,.017)
        b(gold,sgn*.598,-.205,.098,.003,.682,.0014)
        b(side,sgn*.632,-.083,.365,.017,.011,.626)
        b(gold,sgn*.631,-.09,.37,.002,.003,.595)
        for x in [.36,.55]:
            b(side,sgn*x,.197,.516,.018,.042,.334)
            b(rose,sgn*x,.17,.508,.022,.019,.323)
        for z in [.36,.656]:
            b(rose,sgn*.287,.184,z,.572,.04,.019)
            b(rail,sgn*.29,.162,z+.012,.578,.016,.012)
    b(side,0,.197,.516,.023,.042,.335)
    b(rose,0,.164,.513,.022,.026,.314)
    b(rail,0,.135,.315,1.226,.099,.055)
    b(gold,0,.083,.303,1.217,.002,.0024)
    b(rose,0,.09,.289,1.218,.012,.011)
    b(rose,0,.149,.168,1.198,.062,.038)
    b(gold,0,.114,.179,1.196,.006,.0028)
    b(rail,0,.138,.135,1.201,.035,.024)
    b(red,0,.119,.134,1.162,.008,.005)
    b(rail,0,-.558,.038,1.226,.027,.055)
    b(rose,0,-.573,.052,1.229,.006,.012)
    b(gold,0,-.577,.048,1.218,.0013,.0024)
    b(red,0,-.534,.045,1.167,.006,.014)
    b(rose,0,.064,.674,.74,.033,.04)
    b(lamp,0,.058,.656,.712,.019,.005)
    g.flush(.0014,3,'护板')
    for i,x in enumerate([-.48,-.369,-.258,.258,.369,.48]):
        z=.232
        for mat,profile in [(old,[(-.011,.026),(-.006,.031),(0,.032)]),(dark,[(-.016,.015),(-.012,.026),(-.008,.026)]),
                            (brass,[(-.064,.0095),(-.036,.008),(-.031,.011),(-.016,.011)]),
                            (old,[(-.081,.017),(-.08,.022),(-.076,.023),(-.07,.023),(-.064,.012)]),
                            (brass,[(-.084,.0001),(-.083,.014),(-.081,.020),(-.079,.0205)])]:
            g.turn(mat,x,.175,z,profile,40,axis='y')
        for dx in [-1,1]:
            g.turn(brass,x+dx*.028,.175,z,[(-.011,.0017),(-.005,.002)],12,axis='y',cap=True)
        g.ring(brass,x,.164,z,.0256,.00086,48)
        g.ring(dark,x,.092,z,.0145,.00045,32)
        d=B.curves.new('Toe piston • '+str(i+1),'FONT');d.body=str(i+1)
        d.align_x='CENTER';d.align_y='CENTER';d.size=.016;d.extrude=.00015
        d.resolution_u=4;d.materials.append(dark)
        link(C,d,pos=(x,.0902,z)).rotation_euler.x=pi/2
    for s in [-1,1]:
        for y in [-.527,-.234,.087]:
            g.turn(gold,.598*s,y,.097,[(0,.004),(.002,.0041)],24,cap=True)
            b(rose,.598*s,y,.09924,.006,.00064,.00022)
    g.flush(label='黄铜趾钮')
    B.objects['Pedal_fill'].data.energy=2.52
    light(C,'脚键灯 · concealed strip',(0,.054,.64),(0,-.085,.066),1.07,.747,.032,(1,.713,.431),.61,True,.87)
    light(C,'脚键 · northern return',(-.65,-.535,.344),(.08,-.176,.105),.91,.14,.48,(1,.894,.768),.89,True,1.42)
    light(C,'脚键 · east edge',(.795,-.72,.51),(.26,-.331,.127),.69,.193,.72,(1,.842,.639),.78,True,1.45)
    light(C,'回廊反光',(.84,-1.36,1.176),(-.175,.022,.52),1.58,1.013,1.34,(1,.795,.653),.32,False,2.55)
    # Additional wind chests and the wall sconces tie the wider angles to the organ loft.
    for ob in B.collections['Loft'].objects:
        if ob.name.startswith('Carved panels') and ob.location.x < -1.30 and ob.location.x > -1.59 and ob.location.y<1.76:
            ob.location.x-=.88
    # The unbroken wall at the back is not a camera-facing backdrop. Extend the panelling round both corners.
    b(rail,-1.78,1.843,1.1,1.32,.094,2.41)
    b(rail,2.83,.012,1.386,.126,4.25,2.78)
    b(rail,0,1.928,2.93,6.4,.205,1.59)
    for j in range(11):
        a=1.639-.33*j
        b(side,2.726,a,1.319,.024,.294,2.594)
        b(rose,2.706,a+.145,1.319,.028,.042,2.6)
        b(rail,2.69,a,1.407,.017,.23,1.914)
    for z in [.085,.33,1.278,1.387,2.247]:
        b(rail,2.686,0,z,.046,3.952,.057)
        b(gold,2.661,0,z-.011,.004,3.952,.0065)
    light(C,'东翼壁面',(1.62,.238,1.896),(2.789,.026,.738),8.37,.749,1.08,(1,.776,.51),.75,True,2.54)
    light(C,'机身侧光',(-1.474,-.584,1.427),(-.58,.12,.755),3.82,.852,1.477,(1,.79,.61),.79,True,2.95)
    light(C,'机身侧光 · 回照',(1.553,-.335,1.251),(.55,.086,.622),3.77,.854,1.296,(1,.79,.61),.83,True,2.62)
    for i in range(6):
        b(side,-1.53-i*.141,1.718,1.1,.022,.055,2.41)
    g.flush(.003,2,'侧壁')
    tin=B.materials['Orgue | Hammered tin'].copy()
    tin.name='Loft · polished zinc'
    sh=tin.node_tree.nodes['Principled BSDF']
    sh.inputs['Emission Strength'].default_value=.066
    sh.inputs['Roughness'].default_value=.29
    shade=form('Loft · finial glass',(1.,.69,.389),.32,0,2.77)
    for sign in (-1,1):
        # Carved bench fronts rising to a graduated rank of flue pipes at either side.
        x=sign*1.331;y=1.057
        b(rail,x,y+.175,.324,1.047,.31,.652)
        for w,z,depth,h,mat in [(1.116,.674,.39,.052,rail),(1.075,.709,.365,.028,rose),
                  (1.084,.733,.374,.017,rail),(1.091,.738,.379,.004,gold),
                  (1.025,.063,.375,.077,rail),(1.089,.119,.38,.015,rose)]:
            b(mat,x,y+.121,z,w,depth,h)
        for a in [-1,1]:
            x0=x+.484*a
            b(side,x0,y+.079,1.59,.119,.159,2.91)
            b(rose,x0,y-.012,1.59,.093,.026,2.91)
            b(gold,x0,y-.025,1.59,.044,.006,2.91)
        for i in range(11):
            b(side,x+(i-5)*.082,y+.03,.344,.017,.067,.477)
        g.flush(.003,3,'边柜')
        for j in range(-5,6):
            px=x+.0766*j;py=y+.058-.053*cos(j*pi/13)
            r=.0364-.00207*abs(j)
            lip=.982-.024*abs(j)
            H=3.23-.16*abs(j)
            g.turn(tin,px,py,0,[(.741,.005),(lip-.014,r*.94),(lip-.005,r),(H,r)],32)
            g.turn(brass,px,py,0,[(lip-.009,r+.0011),(lip-.006,r+.0011)],32)
            b(dark,px,py-r-.0001,lip+.006,r*1.04,.0033,.015)
            g.slab(tin,[(px-r*.56,lip+.014),(px+r*.56,lip+.014),(px,lip+.053)],py-r,.0041)
        g.flush(label='边管')
        x0=x-sign*.477
        g.turn(old,x0,y-.057,1.51,[(-.071,.008),(-.046,.037),(.018,.042),(.065,.016)],32,axis='y')
        g.turn(brass,x0,y-.125,1.53,[(-.121,.001),(-.1,.019),(-.071,.013),(-.054,.031),(-.047,.033),(-.037,.024)],24)
        g.turn(shade,x0,y-.125,1.53,[(-.04,.024),(.064,.029),(.074,.017)],10,False,cap=True)
        g.turn(old,x0,y-.125,1.53,[(.063,.029),(.066,.037),(.071,.037),(.085,.019),(.096,.008),(.102,.004)],24)
        for j in range(6):
            g.turn(gold,x0+.027*cos(tau*j/6),y-.125+.027*sin(tau*j/6),1.53,[(-.045,.0019),(.07,.0019)],8)
        g.flush(label='壁灯')
        light(C,'壁灯 · 柔光',(x0,y-.21,1.564),None,1.55,.106,None,(1,.571,.259),.62,False,1.08)
        light(C,'边管反光',(x*.71,.44,1.334),(x,1.124,1.63),1.94,.137,1.28,(1,.786,.559),.53,False,1.73)
    return C
