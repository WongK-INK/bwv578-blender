"""Sanctuary, west gallery, glass, pews and chancel. Uses the original organ, carvings and coffered barrel vault."""
import bpy,math,random
from math import sin,cos,pi,tau,sqrt
from craft import B,S,col,Craft,light,form
from tracery import wheel,window,set_glass
def build():
    orig=B.collections['Cathedral']
    gallery=col('Sanctuary • 圣所与中殿')
    g=Craft(gallery,(50,0,0),'圣所')
    b=g.box
    pale,stone,trim,ash,shade=[B.materials['Church • '+n] for n in ['Alabaster','Limestone','Ivory trim','Portland stone','Recess']]
    gold=B.materials['Orgue | Chased rim'];patina=B.materials['Orgue | Aged leaf']
    dark=B.materials['Gallery • Dark oak'];oak=B.materials['Orgue | French walnut'];walnut=B.materials['Gallery • Honey oak']
    low=B.materials['Gallery • Recess']
    iron=form('Wrought lead',(.063,.042,.026),.55,.58)
    edge=form('Inlay · Old bronze',(.392,.25,.088),.36,.67,.032)
    glass=set_glass('Crown glass',.66)
    wax=form('Wax · Beeswax',(.67,.53,.317),.53,0,.13)
    wick=form('Wax · Flame',(1.,.537,.172),.39,0,14.8)
    inner=form('Wax · White core',(1.,.898,.602),.39,0,24.1)
    jasper=form('Dark stone · jasper',(.092,.068,.053),.33,.08)
    cloth=form('Brocade · Aubergine',(.159,.036,.024),.64)
    enamel=form('Malachite lacquer',(.028,.062,.058),.36,.15)
    def lamp(name,p,at,E,w,h=None,color=(1,.804,.556),spec=.51,shadow=True,dist=None):
        def cv(a):return (50+a[0],a[1],a[2])
        o=light(gallery,'拱廊 · '+name,cv(p),cv(at) if at else None,E,w,h,color,spec,shadow,dist or 18.)
        return o
    def candle(x,y,z,height=.47,w=.039):
        g.turn(patina,x,y,z,[(-.102,w*1.84),(-.079,w*1.29),(-.044,w*.67),(-.023,w*1.88),(-.011,w*2.0),(.01,w*1.9)],16)
        g.turn(wax,x,y,z,[(0,w),(height-.02,w),(height,w*.86)],16,cap=True)
        g.turn(wick,x,y,z+height,[(0,.003),(.025,.011),(.043,.014),(.095,.001)],8)
        g.turn(inner,x,y,z+height,[(0,.004),(.022,.009),(.051,.001)],8)
    # Subdued stone marquetry and an unbroken centre aisle.
    pavers=[form('Inlay · slab %02d'%i,tuple(s*v for v in (.227,.197,.161)),.28+i*.017) for i,s in enumerate([.87,.96,1.,.92,.73])]
    rnd=random.Random(578)
    for n in range(36):
        y=-.85-.659*n
        for j in range(-8,9):
            x=.654*j
            b(rnd.choice(pavers) if j not in (-2,2) else jasper,x,y,.004,.652,.656,.011)
        for sign in (-1,1):
            for x in [1.041,1.517]:
                b(trim,sign*x,y,.012,.038,.656,.007)
        g.basis((0,y,.012),pi/4)
        b(jasper,0,0,0,.166,.166,.006)
        b(ash,0,0,.005,.099,.099,.006)
        g.identity()
    g.flush(label=' · 石镶地坪')
    # Panelled pews, chamfered seats, kneelers, ornamental ends turned in solid oak.
    for k in range(14):
        y=-5.79-1.047*k
        for sign in (-1,1):
            px=3.30*sign
            b(oak,px,y,.467,3.782,.391,.067)
            b(dark,px,y+.141,.344,3.741,.078,.164)
            b(walnut,px,y-.18,.446,3.81,.046,.038)
            b(oak,px,y+.165,.738,3.794,.073,.569)
            b(dark,px,y+.165,1.018,3.78,.112,.098)
            b(walnut,px,y+.155,1.064,3.84,.125,.029)
            b(dark,px,y+.328,.196,3.517,.215,.076)
            for x0 in [1.461,3.30,5.139]:
                x=sign*x0
                b(dark,x,y,.263,.097,.395,.474)
                b(oak,x,y-.006,.057,.134,.545,.092)
                if x0!=3.3:
                    b(oak,x,y+.012,.636,.145,.422,.832)
                    b(walnut,x,y+.013,.913,.176,.521,.102)
                    b(dark,x,y+.13,1.031,.158,.193,.189)
                    b(oak,x,y+.131,1.135,.177,.23,.063)
                    b(patina,x,y+.127,1.124,.181,.232,.012)
                    g.turn(walnut,x,y+.129,1.16,[(0,.075),(.032,.069),(.041,.043),(.079,.064),(.123,.045),(.149,.012)],16)
            for j in range(6):
                x=px+(j-2.5)*.55
                b(dark,x,y+.211,.746,.508,.023,.388)
                b(walnut,x,y+.222,.746,.471,.025,.349)
                b(oak,x,y+.236,.746,.408,.017,.307)
                b(low,x,y+.242,.762,.321,.012,.206)
                b(oak,x,y+.253,.763,.298,.011,.183)
    g.flush(.007,2,' · 橡木长椅')
    # Windows sit on the inside of the original side walls, looking into the nave.
    for sign in (-1,1):
        for k in range(6):
            yy=-2.29-4.20*k
            g.basis((10.608*sign,yy,0),-sign*pi/2)
            window(g,0,0,2.11,2.329,5.235,stone,pale,iron,edge,glass,detail=(k==2 and sign==1))
            for dx in (-1,1):
                for h,q,d in [(1.72,.151,.086),(1.874,.12,.19),(1.695,.084,.238),(.19,.28,.136)]:
                    b(ash,dx*1.001,-.067,h,2.,d,q)
                b(stone,dx*.951,-.023,1.011,1.744,.079,1.142)
                b(ash,dx*.951,-.084,1.012,1.65,.05,1.021)
                b(trim,dx*.951,-.121,1.012,1.541,.036,.943)
            g.identity()
            if k in (1,2,3,4):
                powr=42.8 if sign<0 else 22.
                lamp('琥珀侧窗',(sign*10.367,yy,4.98),(sign*3.115,yy-1.07,1.41),powr,2.16,4.48,(1.,.768,.471),.61,True,12)
    g.flush(label=' · 拱窗')
    # Reverse view looking east. Set the front normal along +Y. The upper roundel echoes the stone wheel on the west elevation.
    g.basis((0,-25.55,0),pi)
    b(ash,0,.228,8.08,23.76,.482,16.24)
    for z,w,d,dep,m in [(1.17,10,.19,.217,ash),(1.39,10.35,.12,.247,stone),(1.45,10.29,.046,.29,pale),
                  (8.29,12.3,.26,.44,stone),(8.56,12.39,.152,.54,pale),(8.67,12.39,.048,.584,patina),
                  (8.827,12.5,.23,.55,stone),(9.01,12.45,.108,.499,trim)]:
        b(m,0,-dep*.49,z,w,dep,d)
    for r,w,d,y,m in [(5.8,.157,.284,-.294,pale),(5.64,.074,.214,-.226,ash),(5.526,.117,.202,-.178,stone)]:
        g.arc(m,0,y,9.47,r,w,d,n=72)
    for j in range(23):
        a=pi*j/23
        g.arc(stone,0,-.102,9.47,4.975,.446,.148,a+.005,a+pi/23-.005,6)
        g.arc(trim,0,-.197,9.47,5.014,.368,.061,a+.013,a+pi/23-.013,5)
    wheel(g,0,-.153,11.969,2.48,stone,trim,iron,gold,glass)
    for side in (-1,1):
        for i in (0,1):
            x=side*(4.53+i*.856)
            b(ash,x,-.237,4.699,.86,.562,7.391)
            g.turn(trim,x,-.562,0,[(.21,.474),(.49,.478),(.564,.452),(.679,.377),(.787,.341),(7.631,.296),
                       (7.688,.319),(7.735,.319),(7.872,.366),(8.044,.446),(8.139,.443)],38)
            for h,r in [(1.132,.358),(7.54,.319),(7.772,.351),(8.137,.451)]:
                g.turn(patina,x,-.562,0,[(h-.032,r),(h,r+.015),(h+.032,r+.01)],32)
            for q in range(14):
                a=q*tau/14
                g.turn(stone,x+.35*cos(a),-.562+.35*sin(a),0,[(7.785,.018),(7.987,.063),(8.086,.042)],8)
            b(trim,x,-.577,8.241,.981,1.,.182)
        for x in [7.416,9.789]:window(g,x*side,0.,1.72,1.74,5.25,stone,pale,iron,edge,glass,0)
    # Sanctuary steps, gilded reredos and bronze sunburst behind the wooden Latin cross.
    for i in range(4):
        b(ash,0,-1.84,.067+.13*i,9.91-.382*i,4.63-.634*i,.135)
        b(pale,0,-1.84,.135+.13*i,9.955-.382*i,4.68-.634*i,.045)
    b(dark,0,-.248,3.822,7.67,.397,6.48)
    b(enamel,0,-.471,4.862,4.087,.083,4.73)
    for i in range(4):
        span=1.67+i*.147
        g.arc((patina,walnut,gold,oak)[i],0,-.658,5.153,span,.113,.215,n=56)
        for s in (-1,1):b((patina,oak,gold,walnut)[i],s*(span+.056),-.663,3.322,.113,.214,3.693)
    for j in range(80):
        a=tau*j/80
        r=(1.56 if j%2==0 else 1.132)*(1+.104*sin(7*a)+.067*cos(3*a))
        pts=[(.343*cos(a-.046),4.879+.343*sin(a-.046)),(r*cos(a),4.879+r*sin(a)),(.343*cos(a+.046),4.879+.343*sin(a+.046))]
        g.slab(gold if j%3 else patina,pts,-.707,.071)
    for r in [.39,.471,.648]:g.ring(gold,0,-.762,4.879,r,.036)
    for z,w,h in [(4.63,.245,3.75),(5.29,2.16,.234)]:
        b(gold,0,-.888,z,w+.081,.098,h+.082)
        b(oak,0,-.967,z,w,.093,h)
        b(gold,0,-1.018,z,w-.133,.035,h-.133)
    for sign in (-1,1):
        for x in [2.49,3.35]:
            x*=sign
            b(oak,x,-.677,1.223,.805,.747,1.377)
            for z in [.606,1.812,2.045,6.667,6.963]:
                b(walnut,x,-.671,z,.895,.793,.13);b(gold,x,-.671,z+.068,.823,.803,.04)
            g.turn(oak,x,-.741,0,[(1.889,.345),(2.128,.308),(2.271,.266),(6.18,.222),(6.32,.244),(6.599,.365)],32)
            for n in range(14):
                a=n*tau/14
                g.rod(patina,(x+.264*cos(a),-.741+.264*sin(a),2.272),(x+.225*cos(a),-.741+.225*sin(a),6.177),.018,n=6)
                g.sphere(gold,x+.262*cos(a),-.741+.262*sin(a),6.457,.061,.061,.169,n=8,s=6)
            g.turn(patina,x,-.716,7.049,[(0,.288),(.054,.269),(.136,.128),(.373,.256),(.58,.162),(.698,.053)],20)
        for j in range(4):
            x=sign*(1.34+.399*j)
            H=1.892+.16*j
            g.turn(gold,x,-1.263,0,[(.5,.19),(.694,.131),(.862,.041),(H-.294,.046),(H-.267,.123),(H-.116,.033),(H-.065,.059)],18)
            candle(x,-1.263,H,.612,.064)
    b(jasper,0,-2.303,1.073,3.471,.969,1.054)
    b(pale,0,-2.303,1.626,3.783,1.14,.138)
    for z in [.598,1.516]:b(gold,0,-2.813,z,3.614,.052,.052)
    b(cloth,0,-2.319,1.712,1.012,1.175,.032);b(cloth,0,-2.922,1.226,1.012,.032,.987)
    for z,w,h in [(1.192,.066,.572),(1.304,.369,.06)]:b(gold,0,-2.95,z,w,.035,h)
    for sign in (-1,1):
        for j in range(3):candle((.95+j*.319)*sign,-2.479,1.722,.36+.07*j)
    g.identity();g.flush(label=' · 祭坛')
    # Diffuse sky above the congregation and pools of tungsten light. No frontal flattening.
    lamp('拱顶反射',(-3.06,-16.52,8.36),(.616,-20.13,14.2),164,3.85,7.86,(1,.867,.713),.39)
    lamp('返光',(2.03,-20.2,9.12),(2.414,-24.074,4.81),103.8,4.42,4.27,(1,.817,.598),.58)
    lamp('祭坛',(-3.79,-20.62,6.386),(.18,-24.287,4.66),116.6,2.381,3.12,(1,.803,.602),.75)
    lamp('圆窗',(0,-24.84,11.985),(.019,-18.814,5.71),135,3.566,3.566,(1,.776,.492),.53)
    lamp('窗楣',(.55,-20.223,10.886),(.4,-24.59,11.495),55,3.469,3.936,(1,.866,.66),.32)
    lamp('西门',(-.37,-4.134,2.848),(.227,-.44,1.526),34.,3.061,2.244,(1.,.762,.47),.58,False,6.574)
    lamp('内廊',(-1.91,-15.801,5.029),(.33,-12.916,.2),86.,3.17,5.448,(1.,.86,.737),.64,True,10.91)
    lamp('前排',(.961,-19.819,4.01),(.088,-18.36,.49),42.,4.14,3.976,(1.,.806,.588),.49,True,6.32)
    for side in (-1,1):
        lamp('幕墙',(side*3.788,-12.871,7.502),(side*6.209,-17.702,5.947),51.,3.627,5.47,(1,.821,.627),.43)
        lamp('席面',(side*4.183,-9.611,5.873),(side*2.578,-12.768,.446),23.,2.228,6.615,(1,.799,.557),.58)
        lamp('烛架',(side*1.974,-23.573,2.83),None,11.2,.363,None,(1,.479,.137),.51,False,4.78)
    # A little bounce light for the panelling at the west door and the pew ends.
    lamp('门厅反光',(-1.68,-4.088,3.397),(.06,-.57,1.59),73.,1.862,2.761,(1.,.78,.526),.64,False,6.663)
    lamp('座椅反光',(-.381,-21.531,3.826),(.44,-17.688,.613),68.3,4.1,3.644,(1.,.813,.591),.67,False,8.36)
    # Replace the earlier glowing cylinders with beeswax and deep brass sockets.
    from votives import rail
    rail(orig,gallery,g,patina,edge,gold,lamp)
    return gallery
