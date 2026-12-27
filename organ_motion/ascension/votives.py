"""Beeswax tapers in low gallery candlesticks. Even the tiny flame motions are baked to ordinary keyframes."""
from math import cos,sin,pi,tau
import random
from craft import B,form,Craft
from dusk import Shading
from cut import SHOTS
def rail(orig,gallery,g,patina,edge,gold,lamp):
    old=[ob for ob in orig.objects if ob.name.startswith('Finial') and abs(ob.location.y+3.29)<.02]
    if len(old)!=18:raise ValueError(('Unexpected gallery fittings',len(old)))
    for ob in old:B.objects.remove(ob,do_unlink=True)
    for ob in orig.objects:
        if ob.name.startswith('Candlelight') and abs(ob.location.y+3.183)<.01:ob.data.energy=.18
    wick=form('Wax · carbon wick',(.026,.008,.001),.832)
    wax=form('Vesper candles · beeswax',(.736,.515,.327),.438,.0,.062)
    t=Shading(wax)
    gen=t.node('TexCoord',-1241).outputs['Generated']
    tex=t.noise(gen,67.,4.31,.731,.136,-927)
    t.bump(tex,.186,.000518)
    drip=form('Vesper candles · runnels',(.832,.633,.389),.401,0,.096)
    flame=form('Vesper candles · flame',(1.,.294,.044))
    t=Shading(flame)
    gen=t.node('TexCoord',-1478).outputs['Generated']
    z=t.node('SeparateXYZ',-1243);t.into(gen,z.inputs[0])
    t.emit(t.ramp(z.outputs[2],[(0,(.107,.061,.044)),(.124,(.866,.214,.026)),(.276,(2.407,.964,.156)),
           (.391,(3.264,2.239,.661)),(.609,(2.848,1.697,.331)),(.829,(2.622,.88,.114)),(1,(1.485,.292,.047))],-688),3.637)
    rnd=random.Random(1932)
    for side in (-1,1):
        for i in range(3):
            x=side*(2.151+.212*i)
            y=-3.443-.054*(i==1)
            z0=5.9094 if i else 5.89996
            q=.033+.003*(i==1)
            h=[.182,.124,.222][i];z=z0+.072;top=z+h
            g.turn(patina,x,y,z0,[(0,.065),(.005,.074),(.013,.073),(.018,.059),(.024,.056),(.029,.041),
                        (.038,.032),(.043,.034),(.047,.032),(.053,.027),(.062,.054),(.065,.071),(.069,.073),
                        (.075,.074),(.08,.061),(.079,.038),(.088,.037),(.09,.032)],36,cap=True)
            for u,r in [(.007,.073),(.026,.055),(.043,.034),(.071,.073),(.087,.037)]:
                g.turn(gold,x,y,z0,[(u-.0018,r),(u,r+.002),(u+.0018,r)],44)
            for j in range(24):
                a=tau*j/24
                g.sphere(edge,x+.064*cos(a),y+.064*sin(a),z0+.019,.0038,.0038,.0067,8,5)
            g.turn(wax,x,y,z,[(0,q*.863),(.016,q*.954),(.029,q),(.86*h,q*.978),
                    (h-.01,q*.994),(h-.003,q*.962),(h-.001,q*.903),(h,q*.78),
                    (h-.003,q*.645),(h-.007,q*.589),(h-.009,q*.501),(h-.01,.0002)],40)
            for j in range(9):
                a=j*tau/9+rnd.uniform(-.197,.203)
                p=x+.944*q*cos(a);v=y+.944*q*sin(a);r=rnd.uniform(.002,.005)
                d=rnd.uniform(.009,.044) if j%3 else rnd.uniform(.051,.083)
                g.turn(drip,p,v,top,[(-d,r*.37),(-d+r*.61,r*.788),(-d+r*1.194,r*.939),(-d*.63,r*.622),(-.009,r*.797),(-.005,r),(-.001,.0002)],10)
            g.rod(wick,(x,y,top-.01),(x+.003,y,top+.014),.0018,.00084,10)
            fire=Craft(gallery,(50+x,y,top),'灯芯')
            fire.turn(flame,0,0,0,[(.004,.001),(.009,.0053),(.014,.0081),(.021,.009),(.026,.0084),
                        (.034,.006),(.044,.0031),(.054,.0012),(.061,.0001)],24)
            ob=fire.flush()[0]
            for v in ob.data.vertices:
                v.co.x+=.00664*(v.co.z/.061)**2
            l=lamp('烛芯',(x,y,top+.023),None,.134,.032,None,(1.,.467,.128),.594,False,.456)
            # Gentle independent flicker during the shallow-focus rail shot. No pulsing on the organ.
            phase=rnd.uniform(0,tau);shot=SHOTS[20]
            for f in range(shot['first']-6,shot['last']+11,3):
                w=sin(.216*f+phase)+.385*cos(.473*f+phase*3)+.13*sin(.829*f+phase)
                a=.617*sin(.277*f+2*phase)+.34*sin(.436*f+phase)
                ob.scale.z=1.+.058*w
                ob.rotation_euler.y=.119*a-.04
                ob.rotation_euler.x=.045*w
                l.data.energy=.161+.014*w
                ob.keyframe_insert(data_path='scale',index=2,frame=f)
                for j in (0,1):ob.keyframe_insert(data_path='rotation_euler',index=j,frame=f)
                l.data.keyframe_insert(data_path='energy',frame=f)
        lamp('供灯',(side*2.356,-3.628,6.371),None,.78,.27,None,(1,.639,.273),.68,False,2.177)
    g.flush(label=' · 烛座与蜡泪')
