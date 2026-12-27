"""Detail the lower case for the pedal tracking shots. The sixty-one keys of each manual and thirty pedals keep their original hinges."""
import bpy
from craft import Craft,col,form,light,B,link
from math import pi,sin,cos,tau,asin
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
        key.location.z=.045
        if not key['accidental']:
            for v in key.data.vertices:
                if v.co.y<-.65:v.co.y=-.567
            key['contact_local_m']=[0.,-.502,.014]
            key.animation_data.drivers[0].driver.expression='min(1,max(0,press))*%.11f'%asin(.013/.567)
            key.modifiers[0].width=.00285
            key.data.update()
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
    b(rose,0,.149,.149,1.198,.062,.038)
    b(gold,0,.114,.164,1.196,.006,.0028)
    b(rail,0,.138,.115,1.201,.035,.024)
    b(red,0,.119,.114,1.162,.008,.005)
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
    g.flush(label='黄铜趾钮')
    B.objects['Pedal_fill'].data.energy=2.99
    light(C,'脚键灯 · concealed strip',(0,-.044,.638),(0,-.099,.055),2.09,.832,.043,(1,.78,.522),.58,True,1.125)
    light(C,'凳下反光 · 脚键',(0,-.577,.397),(0,-.153,.052),1.62,1.011,.176,(1,.884,.739),.29,False,.977)
    light(C,'脚键 · northern return',(-.51,-.435,.375),(.08,-.176,.105),.91,.14,.48,(1,.894,.768),.89,True,1.42)
    light(C,'脚键 · east edge',(.56,-.433,.432),(.26,-.331,.127),.69,.193,.72,(1,.842,.639),.78,True,1.45)
    light(C,'回廊反光',(.84,-1.36,1.176),(-.175,.022,.52),1.34,1.013,1.34,(1,.795,.653),.32,False,2.55)
    import joinery
    joinery.build(C)
    return C
