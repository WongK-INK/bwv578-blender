"""An open inspection view inside a tracker-action windchest. Top-manual pallet, pull-down and spring follow the same key object.
Only the accessible side panel is omitted. The principal pipe resonators never move.
"""
import math,bpy
from math import tau,sin,cos,atan,pi
from craft import B,S,link,col,Craft,light,form
from mathutils import Vector
PITCH=.0236;PIVOT=.219;LIFT=.0106
def follow(o,source,prop,index,expr):
    fc=o.driver_add(prop,index)
    d=fc.driver;d.type='SCRIPTED'
    v=d.variables.new();v.type='SINGLE_PROP';v.name='p'
    v.targets[0].id=source;v.targets[0].data_path='["press"]'
    d.expression=expr
def shape(g,parent,edge,tag):
    for o in g.flush(edge,3,label=tag):o.parent=parent
def build():
    c=col('Windchest • 风柜与拉杆')
    mat=lambda name:B.materials['Console • '+name]
    dark=mat('Dark walnut moulding');case=mat('French walnut | rails')
    bar=mat('Key stick');ash=mat('Quarter sawn ash');felt=mat('Wool bushing')
    steel=form('Steel · pivot wire',(.314,.248,.155),.242,.76,.06)
    aged=form('Tracker · oiled brass',(.452,.214,.054),.295,.74,.072)
    polished=form('Tracker · phosphor bronze',(.784,.485,.163),.226,.79,.115)
    leather=form('Pallet · white skin',(.584,.446,.315),.69,0,.022)
    darkfelt=form('Pallet · crimson felt',(.224,.026,.019),.85,.01,.041)
    blind=form('Channel · dark air',(.013,.005,.003),.85)
    origin=Vector((-18.,0.,0.))
    g=Craft(c,origin,'风柜')
    b=g.box
    centre=(66-77)*PITCH
    width=PITCH*61+.05
    b(case,centre,.124,.046,width,.284,.057)
    b(ash,centre,.007,.009,width,.019,.0176)
    b(case,centre,-.009,.018,width,.017,.028)
    b(dark,centre,-.017,.005,width,.01,.005)
    b(aged,centre,-.022,.013,width,.0015,.0016)
    b(ash,centre,.209,.009,width,.025,.0176)
    b(case,centre,.219,-.082,width,.036,.164)
    b(case,centre,.076,-.131,width,.236,.017)
    b(felt,centre,.071,-.1216,width,.164,.003)
    b(dark,centre,-.039,-.133,width,.021,.019)
    b(case,centre,-.049,-.135,width,.014,.015)
    b(aged,centre,-.056,-.134,width,.002,.002)
    b(bar,centre,.139,-.106,width,.025,.038)
    b(ash,centre,.091,-.089,width,.007,.012)
    g.flush(.00089,3,' · 槽板')
    length=.195;angle=math.asin(LIFT/length)
    for n in range(36,97):
        x=(n-77)*PITCH
        b(bar,x-PITCH/2,.107,.01,.005,.189,.021)
        b(blind,x,.106,.015,.019,.181,.004)
        for side in [-1,1]:
            g.turn(aged,x+side*.01134,.011,-.046,[(0,.00023),(.001,.00069),(.048,.00069)],10)
        g.turn(aged,x,.015,-.1197,[(0,.0048),(.0011,.0048),(.002,.0026)],16,cap=True)
        g.turn(felt,x,.015,-.1177,[(0,.0026),(.0012,.0026)],12,cap=True)
        if n%3==0:
            g.turn(aged,x,-.0172,.024,[(-.001,.0028),(.002,.0028)],20,axis='y',cap=True)
            b(dark,x,-.01825,.024,.0038,.0005,.00042)
        # A small torsion coil sits on its brass pin. The fixed leg is seated on the lower rail.
        g.turn(aged,x,.09,-.084,[(-.008,.00175),(.008,.00175)],12,axis='x',cap=True)
        g.rod(polished,(x-.0021,.087,-.085),(x-.003,.046,-.121),.00073,n=9)
        prev=None
        for i in range(40):
            a=tau*i/16
            p=(x-.0024+i*.00012,.09-.0031*cos(a),-.084+.0031*sin(a))
            if prev:g.rod(polished,prev,p,.00067,n=7)
            prev=p
    g.flush(label=' · 导针与簧座')
    # Each leather-faced pallet opens down into the wind box. A rod pulls the eye, then the tension spring returns the pallet.
    for n in range(36,97):
        x=(n-77)*PITCH
        source=B.objects['Manual_II_%03d'%n]
        def rig(label,xyz):
            o=link(c,None,label+' · %03d'%n,origin+Vector(xyz))
            o.empty_display_type='PLAIN_AXES';o.empty_display_size=.008
            o['note']=n
            return o
        pallet=rig('Pallet',(x,PIVOT,0))
        follow(pallet,source,'rotation_euler',0,'p*%.10f'%angle)
        q=Craft(c,label='音阀 %d '%n)
        q.box(bar,0,-.108,-.01345,.01958,.212,.0196)
        q.box(ash,0,-.195,-.02154,.0172,.035,.0068)
        q.box(darkfelt,0,-.108,-.00274,.01993,.212,.0021)
        q.box(leather,0,-.108,-.00088,.01993,.212,.00173)
        shape(q,pallet,.000755,' · 木舌')
        q.turn(aged,0,-.203,0,[(-.029,.00124),(-.025,.0025),(-.024,.0026)],20,cap=True)
        q.ring(polished,0,-.203,-.031,.0032,.000855,25,8)
        q.turn(steel,0,-.214,-.0143,[(-.0012,.0027),(.0015,.0027)],20,axis='y',cap=True)
        q.basis((0,-.21527,-.0143),roll=sin(n*21.39)*1.538)
        q.box(blind,0,0,0,.00368,.00019,.00049)
        q.identity()
        q.box(felt,0,-.174,-.0256,.009,.022,.002)
        shape(q,pallet,0,' · 吊耳')
        # Spring leg pivots about the coil. A rounded bearing permits the tip to slide.
        leg=rig('Return',(x,.09,-.084))
        follow(leg,source,'rotation_euler',0,'p*(0.235-0.022*p)')
        q.rod(polished,(.0024,.002,0),(.0019,-.04,.0584),.000797,n=11)
        q.sphere(aged,.0019,-.04,.0584,.0018,.003,.00161,n=10,s=6)
        shape(q,leg,0,' · 簧臂')
        wire=rig('Pull-down',(x,.0158,-.034))
        follow(wire,source,'location',2,'-0.034-p*%.8f'%LIFT)
        # Hook, twisted eye, removable threaded brass collar, and thin spruce tracker.
        q.turn(polished,0,0,0,[(-.126,.00084),(-.009,.00084),(-.006,.00122),(-.005,.00122),(-.004,.00093)],14)
        q.rod(polished,(0,0,-.009),(0,.0027,-.004),.00083,n=10)
        for a,b1 in zip([i*pi/8 for i in range(10)],[(i+1)*pi/8 for i in range(10)]):
            def on(t):return (0,.0029*cos(t),-.0039+.0047*sin(t))
            q.rod(polished,on(a),on(b1),.000865,n=9)
        q.turn(aged,0,0,0,[(-.063,.0023),(-.061,.0039),(-.058,.0039),(-.057,.0024),(-.048,.0024),(-.047,.0037),(-.044,.0037),(-.043,.0023)],16,cap=True)
        for j in (0,1,2):
            q.turn(polished,0,0,0,[(-.054+j*.0014,.00263),(-.0535+j*.0014,.00263)],16)
        q.turn(steel,0,0,0,[(-.028,.00182),(-.025,.00188)],16,cap=True)
        q.box(ash,0,0,-.036,.0034,.0024,.017)
        q.turn(aged,0,0,0,[(-.029,.00227),(-.026,.00227)],12,cap=True)
        q.box(ash,0,0,-.2,.006,.0036,.165)
        q.turn(aged,0,0,0,[(-.128,.00378),(-.117,.00378),(-.115,.0021)],16)
        shape(q,wire,0,' · 拉杆')
    light(c,'风柜 · 天窗',(-18.24,-.231,.061),(-18.,.042,-.072),.871,.20,.09,(1,.827,.604),.71,True,.791)
    light(c,'风柜 · 铜丝反照',(-17.795,-.11,-.08),(-18.019,.026,-.035),.147,.023,.145,(1,.914,.742),.89,True,.537)
    light(c,'风柜 · 内反射',(-18.01,.136,-.053),(-18.03,0,-.037),.075,.42,.03,(1,.607,.286),.54,False,.44)
    light(c,'风柜 · 底光',(-18.074,-.079,-.182),(-18.,.02,-.012),.063,.225,.041,(1,.757,.494),.39,True,.464)
    return c
