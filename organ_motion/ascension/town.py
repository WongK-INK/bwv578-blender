"""The market square at vespers. Real paving, lanterns, yards and steep-roofed terraced houses.
All coordinates in metres, around the nave. Window, stone and roof variations use fixed seeds.
"""
import math,random
from math import cos,sin,pi,tau,hypot
from mathutils import Vector
from craft import Craft,form,light,link,B,col
from dusk import CENTRE,world,Shading,material,far

def coat(name,color,amount=.91,rough=.79,metal=.0):
    return far(form(name,color,rough,metal),color,amount)

def pavements():
    m=form('Parvis · setts of granite',(.168,.153,.137),.394,.074,.036)
    t=Shading(m)
    co=t.node('TexCoord',-2270).outputs['Object']
    wr=t.noise(co,.311,6,.72,.31,-1937)
    bump=t.noise(co,7.61,5.39,.718,.232,-1753)
    n=t.vect('ADD',co,t.vect('MULTIPLY',wr,(.098,.107,.002),-1722),-1483)
    brick=t.node('TexBrick',-1205)
    brick.offset=.53;brick.offset_frequency=2
    values={'Vector':n,'Color1':(.111,.097,.089,1),'Color2':(.319,.268,.211,1),
            'Mortar':(.052,.044,.039,1),'Scale':1.,'Mortar Size':.0081,'Mortar Smooth':.508,
            'Brick Width':.356,'Row Height':.207,'Bias':.112}
    for k,v in values.items():t.into(v,brick.inputs[k])
    shade=t.ramp(wr,[(.198,(.172,.163,.159)),(.803,(.852,.807,.765))],-1126)
    cold=t.mix(brick.outputs['Color'],shade,.737,-822,'MULTIPLY')
    t.into(cold,t.bs.inputs['Base Color'])
    t.into(t.ramp(wr,[(.31,.315),(.716,.713)],-574),t.bs.inputs['Roughness'])
    t.bump(t.math('SUBTRACT',bump,brick.outputs['Fac'],-625),.192,.019)
    return m
def meadow():
    m=material('Common · laurel',(.054,.073,.033),.943,0,.088,(1.,1.,1.),1.16,.32)
    return far(m,(.051,.065,.041),1.)
def ground(c,M):
    g=Craft(c,CENTRE,'广场')
    b=g.box;sl=M['stone'];ash=M['key'];iron=M['iron']
    plaque=M['lead'];sand=M['shadow'];bronze=M['bronze']
    grass=meadow();street=coat('Quay · cobbles',(.107,.099,.089),.819,.55)
    curb=coat('Quay · limestone',(.284,.245,.212),.928)
    paver=pavements()
    b(grass,0,0,-1.853,673,673,3.421)
    b(paver,0,8.04,-.082,62.08,82.63,.154)
    b(street,0,-2,-.116,492,4.33,.189)
    b(street,0,48,-.116,472,5.76,.183)
    b(street,0,-11,-.092,7.05,316,.149)
    for y in [-26.58,-22.27,-4.724,43.211,47.96]:
        b(curb,0,y,.003,47.124,.186,.021)
    for k in [-1,1]:
        b(street,k*25.74,2,-.058,4.67,260,.084)
        for X in [23.49,28.02]:b(curb,k*X,5.637,.006,.219,78.,.036)
        for x in [3.18,12.284,12.675]:
            b(curb,x*k,-14.39,.008,.188,20.871,.019)
        # Planted beds along the east and west paths. Leave the transept entrance clear.
        for y,depth,x,width in [(8.7,20.8,19.88,4.88),(34.76,12.94,19.93,4.75),
                                (-13.756,15.629,19.123,6.46),(-25,2.,8.47,7.46)]:
            b(grass,x*k,y,.044,width,depth,.101)
            for sign in [-1,1]:
                b(curb,x*k+sign*width/2,y,.094,.198,depth+.233,.239)
                b(curb,x*k,y+sign*depth/2,.094,width,.198,.239)
    # A pale compass and two nested rings of voussoirs, set into the stone at street level.
    g.basis((0,-12.633,.031),pitch=pi/2)
    for r,d,mat in [(6.337,.061,sand),(6.206,.06,sl),(5.864,.265,sand),(5.668,.177,sl),
                    (4.77,.743,street),(4.59,.165,sl),(4.435,.084,sand),(.988,.248,sl),(.73,.18,sand)]:
        g.arc(mat,0,.012,0,r,d,.014,0,tau,128)
    for i in range(40):
        a=tau*i/40
        g.arc(curb if i%2==0 else sand,0,.019,0,4.814,.659,.011,a+.009,a+tau/40-.009,4)
    for i in range(16):
        a=tau*i/16
        p=lambda n,v:(n*cos(a+v),n*sin(a+v))
        tip=p(4.241 if i%2==0 else 3.072,0)
        g.slab(curb,[p(1.315,-.221),tip,p(1.543,0)],.014,.012)
        g.slab(sand,[p(1.543,0),tip,p(1.315,.221)],.014,.012)
    g.identity()
    g.flush(label=' · 花岗岩铺地及罗盘')
    def bench(x,y,ang):
        g.basis((x,y,0),ang)
        for dx in [-.817,.817]:
            g.box(iron,dx,0,.213,.072,.283,.422)
            g.box(iron,dx,.186,.617,.061,.061,.637)
            g.box(iron,dx,0,.404,.094,.522,.054)
        for j in range(4):
            g.box(M['wood'],0,(j-1.5)*.112,.46,2.195,.105,.053)
        for j in range(3):
            g.box(M['wood'],0,.157,.682+.114*j,2.194,.066,.104)
        g.identity()
    def lantern(x,y,k,h=3.48):
        g.turn(iron,x,y,0,[(0,.212),(.196,.201),(.312,.15),(.516,.136),(.711,.079),
                (.771,.102),(.851,.076),(h-.127,.045),(h-.031,.103),(h,.218)],12,cap=True)
        for z in [.742,h-.122,h+.656]:g.turn(bronze,x,y,z,[(0,.125),(.051,.131)],12)
        g.turn(M['wick'],x,y,h,[(.018,.126),(.468,.209)],6,False,cap=True)
        for j in range(6):
            a=tau*j/6
            g.rod(iron,(x+.132*cos(a),y+.132*sin(a),h),(x+.219*cos(a),y+.219*sin(a),h+.48),.015,n=5)
        g.turn(iron,x,y,h,[(.447,.23),(.492,.279),(.523,.274),(.686,.073),(.777,.032)],6,False,cap=True)
        g.sphere(bronze,x,y,h+.777,.063,n=8,s=5)
        if k:
            light(c,'街灯 · 光池',world((x,y,h+.236)),None,67.8,.241,None,(1,.559,.207),.427,False,7.6)
    for k in [-1,1]:
        for y in [-22.112,-13.92,-5.731]:
            lantern(14.372*k,y,True)
        for y in [1.52,10.137,18.373,29.008,39.61]:
            lantern(k*16.68,y,True)
        for y in [1.706,15.96,33.26,-17.37,-9.428]:
            bench(16.12*k,y,k*0.5*pi)
        for x in [4.94,11.746]:lantern(k*x,-5.052,True,2.917)
        for j in range(7):
            for y in [-21.907,-5.057]:
                x=k*(3.381+1.578*j)
                g.turn(sand,x,y,0,[(0,.194),(.157,.176),(.644,.095),(.705,.121),(.798,.022)],10)
                g.turn(bronze,x,y,0,[(.638,.118),(.691,.116)],10)
        for j in range(14):lantern(27.78*k,-48+8.581*j,False)
    g.flush(label=' · 路灯与长椅')
def streets(c,M):
    g=Craft(c,CENTRE,'街区')
    b=g.box
    R=random.Random(2185);rand=R.uniform;pick=R.choice
    plasters=[coat('Limewash · %d'%i,rgb,1.2) for i,rgb in enumerate([
        (.258,.214,.162),(.291,.243,.199),(.337,.267,.184),(.229,.196,.167),(.201,.179,.154),
        (.297,.208,.156),(.385,.327,.249),(.227,.16,.137),(.193,.201,.193),(.171,.163,.141)])]
    roofs=[coat('Old tile · %d'%i,rgb,1.07,.611,.057) for i,rgb in enumerate([
        (.086,.036,.022),(.051,.046,.045),(.114,.053,.032),(.057,.058,.073),
        (.167,.074,.044),(.093,.047,.039),(.048,.051,.049),(.157,.089,.054)])]
    black=coat('Cinder · black',(.021,.017,.012),1.)
    ochre=coat('Cinder · ridge',(.126,.068,.036),1.1)
    stone=coat('Cinder · stone',(.193,.166,.137),1.11)
    pale=coat('Cinder · lime',(.337,.284,.224),1.12)
    moss=coat('Cinder · weathered beam',(.067,.042,.025),1.12)
    panes=[form('Parish · lamplight %d'%i,(1.,.589-.075*i,.259-.05*i),.408,0.,v) for i,v in enumerate([1.43,.86,.37,.188])]
    def house(x,y,a,w,d,stories,rank):
        g.basis((x,y,-.102),a)
        wy=-d*.5
        h=stories*rand(2.643,3.106)+.253
        floor=(h-.07)/stories
        front=R.random()<.37
        mat=pick(plasters);tile=pick(roofs)
        t=rand(.267,.51)*(w if front else d)
        b(mat,0,0,h*.5-.08,w,d,h+.16)
        if front:
            g.slab(mat,[(-w/2,h-.099),(w/2,h-.099),(0,h+t-.037)],0,d)
            g.slab(tile,[(-w*.53,h-.019),(0,h+t-.032),(w*.53,h-.019),(w*.53,h+.183),(0,h+t+.268),(-w*.53,h+.183)],0,d+.419)
            if rank<2:
                b(ochre,0,0,h+t+.22,.19,d+.394,.196)
                for dy in [-1,1]:
                    for j in [-1,1]:
                        g.rod(pale,(j*w*.522,dy*(d/2+.236),h+.051),(0,dy*(d/2+.236),h+t+.186),.074,n=5)
                b(black,0,wy-.056,h+t*.301,.714,.13,1.021)
        else:
            g.basis((x,y,-.102),a+pi/2)
            g.slab(tile,[(-d*.532,h-.103),(d*.532,h-.103),(d*.532,h+.109),(0,h+t),(-d*.532,h+.109)],0,w+.23)
            b(ochre,0,0,h+t+.034,.186,w+.339,.149)
            if rank<2:
                g.slab(mat,[(-d*.482,h-.157),(d*.482,h-.157),(0,h+t-.094)],0,w+.259)
            g.basis((x,y,-.102),a)
            if rank==0 and R.random()<.842:
                count=1 if w<6.91 else (3 if w>9.73 else 2)
                for j in range(count):
                    p=(j-(count-1)*.5)*w/(count+1)
                    top=h+t*.365+.735
                    v=wy*.766
                    b(mat,p,v+.717,top-.658,1.32,1.463,1.381)
                    b(black,p,v-.06,top-.409,.688,.137,.827)
                    g.slab(tile,[(p-.81,top),(p+.81,top),(p,top+.747)],v+.754,1.864)
        if rank<2 or R.random()<.65:
            for q in range(R.randint(1,2)):
                X=w*(rand(.26,.409) if not front else rand(.059,.249))*(1 if q==1 else -1)
                Y=d*rand(-.177,.187)
                height=h+t*rand(.822,1.23)
                b(stone,X,Y,height-1.486,.696,.887,3.176)
                b(black,X,Y,height+.098,.774,.97,.169)
                if rank==0:
                    for u in [-.191,.197]:b(ochre,X,Y+u,height+.368,.283,.287,.416)
        if rank==2:
            for i in range(3):
                for j in range(stories):
                    b(pick(panes) if R.random()<.085 else black,(i-1)*w*.251,wy-.067,floor*(j+.46),.879,.159,1.348)
            b(black,0,0,h-.056,w+.176,d+.165,.158)
            return
        b(stone,0,0,.369,w+.111,d+.109,.981)
        b(pale,0,0,h-.1,w+.174,d+.181,.202)
        b(black,0,0,h+.013,w+.217,d+.23,.111)
        n=max(3,round(w/2.16));gap=w/n;span=min(1.11,gap*.536)
        for face in ([-1,1] if rank==0 else [-1]):
            y0=wy*-face
            for j in range(stories):
                z=floor*(j+.516)+.203
                if rank==0 and j:
                    b(stone,0,y0+face*.046,floor*j+.135,w+.078,.193,.196)
                    b(pale,0,y0+face*.059,floor*j+.211,w+.076,.217,.049)
                for i in range(n):
                    u=gap*(i-(n-1)/2)
                    if j==0 and i==n//2:
                        b(moss,u,y0+face*.058,1.24,1.401,.188,2.481)
                        b(black,u,y0+face*.144,1.29,1.023,.044,2.33)
                        b(stone,u,y0+face*.162,2.572,1.641,.466,.189)
                        if rank==0:
                            b(pick(panes),u,y0+face*.16,2.206,.872,.061,.308)
                            b(pale,u,y0+face*.281,.138,1.517,.472,.274)
                        continue
                    hot=R.random()<( .197 if rank==0 else .116 )
                    m=pick(panes) if hot else black
                    if rank==0:
                        b(stone,u,y0+face*.021,z,span+.219,.147,1.626)
                        b(pale,u,y0+face*.108,z-.725,span+.296,.307,.093)
                        b(m,u,y0+face*.107,z,span,.115,1.304)
                        b(moss,u,y0+face*.171,z,.059,.045,1.321)
                        b(moss,u,y0+face*.171,z+.149,span,.047,.079)
                    else:b(m,u,y0+face*.057,z,span,.123,1.293)
        if rank==0:
            for k in [-1,1]:
                b(pale,k*w/2,wy,h*.5,.13,.137,h)
                for j in range(stories):
                    for i in (-1,0,1):
                        b(pick(panes) if R.random()<.124 else black,k*w/2,i*d*.277,floor*(j+.546),.101,.917,1.246)
                        b(pale,k*w/2,i*d*.277,floor*(j+.546)-.693,.163,1.134,.154)
    def row(x,y,a,length,rank=0,levels=(2,3),space=0):
        t=0.
        while t<length-4.88:
            w=rand(5.68,10.29)
            if length-t-w<4.61:w=length-t
            v=rand(-.551,.463)
            d=rand(6.678,9.746)
            q=t+.5*w
            house(x+cos(a)*q-sin(a)*v,y+sin(a)*q+cos(a)*v,a,w-.137,d,R.randint(*levels),rank)
            t+=w+.186+rand(.084,.369)+space
    row(-34.76,44.71,-pi/2,45.166)
    row(-34.03,-5.73,-pi/2,28.592)
    row(35.89,-3.147,pi/2,40.912,0,(2,2))
    row(-26.31,53.13,.025,23.174)
    row(4.63,53.155,-.021,24.58)
    row(-4.631,-35.38,pi,22.4,0,(1,2))
    row(36.14,-37.13,pi+.036,30.42,0,(1,1))
    for k in range(2):
        y=rand(-26,-22)
        row(-51.117-16.68*k,y,pi/2+rand(-.061,.062),84.36,1,(2,3),.828)
        row(51.+17.16*k,y,pi/2+rand(-.012,.054),88.34,1,(2,3),.973)
        row(-46,68.919+k*17.707,rand(.011,.059),92,1,(1,3),.758)
        row(-64,-47.62-16.78*k,rand(-.021,.11),65,1,(2,3),.868)
    # The outer streets follow the riverfront and turn gently at successive intersections.
    for n in range(9):
        a=rand(-.15,.141)
        start=-143+17.922*n
        row(start,-72,pi/2+a*.32,171,2,(1,4),rand(1.,4.11)) if n<4 else None
        row(-152,97.1+16.742*n,a,234.6,2,(1,4),rand(.166,3.83)) if n<6 else None
    for i in range(185):
        a=rand(-2.47,.36);r=rand(174.,251.)
        house(sin(a)*r,cos(a)*r,rand(-pi,pi),rand(6.,13.),rand(6.,9.),R.randint(1,4),2)
    g.identity();g.flush(label=' · 石灰墙与瓦顶')
def trees(c,M):
    R=random.Random(36841);U=R.uniform;pick=R.choice
    branch=random.Random(64034)
    g=Craft(c,CENTRE,'椴树林')
    trunk=coat('Linden · bark',(.064,.043,.021),1.114)
    # Low autumn colours. Small branch groups catch the last light above a fine dark skeleton.
    swatches=[(.158,.107,.031),(.202,.112,.032),(.099,.091,.032),(.128,.071,.021),(.098,.103,.038),
              (.064,.079,.034),(.071,.068,.021),(.135,.116,.035),(.106,.097,.04),(.079,.064,.034)]
    leaves=[]
    for i,rgb in enumerate(swatches):
        m=material('Linden · %02d'%i,rgb,.863,0.,.058,(1.,1.,1.),1.19,2.081)
        t=Shading(m)
        t.bs.inputs['Subsurface Weight'].default_value=0.
        far(m,rgb,1.05);leaves.append(m)
    glints=[form('Lime · edge %d'%i,tuple(v*2.09 for v in s),.725,0,.11) for i,s in enumerate(swatches)]
    def tree(x,y,h,r,detail=1):
        base=R.randint(0,7)
        root=Vector((x,y,-.199))
        axis=Vector((U(-.078,.078)*h,U(-.073,.073)*h,h))
        first=root+axis*.347
        centre=root+axis*.858
        g.rod(trunk,root,first,h*.029,h*.019,8)
        g.rod(trunk,first,centre,h*.019,h*.004,7)
        shift=U(0,tau)
        for i in range(11 if detail else 7):
            a=i*2.4+shift
            fraction=i/(10 if detail else 6)
            Z=(.311+.366*fraction+U(-.087,.075))
            p=root+axis*Z
            tilt=Vector((cos(a),sin(a),0.))
            side=Vector((-sin(a),cos(a),0.))
            width=r*U(.42,.78)*(1.26-.84*fraction)
            q=p+tilt*width*.557+side*U(-.273,.268)+Vector((0.,0.,h*.145))
            g.rod(trunk,p,q,h*.013,h*.007,n=6)
            for j in range(3 if detail else 1):
                az=(j-1)*.518+U(-.21,.21) if detail else U(-.21,.21)
                stem=q+tilt*(width*.435)+side*az*r+Vector((0,0,U(.068,.177)*h))
                width1=r*U(.244,.421) if detail else r*U(.491,.642)
                height1=h*U(.087,.166) if detail else h*U(.136,.211)
                u=R.randint(0,2)+base
                g.rod(trunk,q,stem,h*.0066,.008,n=5)
                # Small, overlapping leaf masses break up the silhouette of the crown.
                g.sphere(leaves[u],*stem,width1*.843,width1*.781,height1*.839,n=11 if detail else 7,s=7 if detail else 5,rough=.226)
                if detail or (x>0 and y<64 and x<47):
                    for n in range(11):
                        theta=n*2.4+branch.uniform(-.213,.213)
                        v=(n-5)*.174
                        factor=math.sqrt(1.-v*v)
                        o=stem+Vector((width1*factor*cos(theta),width1*.873*factor*sin(theta),v*height1))*branch.uniform(.685,1.032)
                        sz=branch.uniform(.207,.461)
                        g.sphere(leaves[base+branch.randint(0,2)],*o,width1*sz,width1*.87*sz,height1*sz,7,5,.359)
                        for _ in range(14 if detail else 4):
                            a=branch.uniform(-pi,pi)
                            vv=branch.uniform(-1.,1.)
                            k=math.sqrt(max(0.,1.-vv*vv))
                            z1=o+Vector((width1*k*sin(a),width1*.87*k*cos(a),vv*height1))*sz*1.084
                            q1=Vector((cos(a),sin(a),branch.uniform(-1.,1.)))*branch.uniform(.053,.129)
                            q2=Vector((-sin(a),cos(a),branch.uniform(-1.,1.)))*branch.uniform(.041,.091)
                            g.add(leaves[u] if branch.random()<.819 else glints[u],[tuple(z1+q1),tuple(z1+q2),tuple(z1-q1),tuple(z1-q2)],[(0,1,2,3)])
                if detail:
                    # Smaller twigs with scattered leaf clusters give an irregular, open contour.
                    for k in range(4):
                        b=U(0,tau)
                        a0=U(-.81,.91)
                        s=stem+Vector((cos(b)*width1,sin(b)*width1*.873,height1*a0))*.953
                        g.rod(trunk,stem,s,h*.0034,.008,n=4)
                        g.sphere(leaves[base+R.randint(0,2)],*s,.342*width1,.33*width1,.281*height1,6,4,.427)
                    for k in range(62):
                        b=U(0,tau)
                        v=U(-1.,1.);J=math.sqrt(max(0.,1.-v*v))
                        k1=U(.923,1.226);sz=.562*width1*U(.157,.344)
                        s=stem+Vector((cos(b)*width1*J,sin(b)*width1*.873*J,height1*v))*k1
                        D=Vector((U(-1.,1.),U(-1.,1.),U(-.72,.421)))*sz
                        F=Vector((U(-1.,1.),U(-1.,1.),U(-.333,1.)))*sz*.649
                        g.add(glints[u] if R.random()<.209 else leaves[u],[tuple(s+D),tuple(s+F),tuple(s-D),tuple(s-F)],[(0,1,2,3)])
    for k in [-1,1]:
        for y in [-18.312,-9.975,-.31,6.9,15.6,31.97,39.05]:
            if k==1 and 0.<y<20.:continue
            fac=.69 if k==1 and y<1 else 1.
            tree(k*U(18.7,20.36),y+U(-.427,.584),U(6.33,10.44)*fac,U(2.1,3.036)*fac**.59)
        for y in [32.831,41.66]:
            tree(k*U(12.871,16.49),y,U(8.679,11.773),U(1.783,2.589))
        for j in range(8):
            x=k*U(24.54,28.76)
            # Move the eastern limes beyond the side-aisle travelling camera.
            if k>0 and j in (4,5):x+=8.75
            tree(x,-31.78+9.764*j,U(5.,8.66),U(1.898,2.571),0)
        x=-k*U(9.15,14.434)
        tree(x,-26.417,U(6.18,8.745),U(2.171,2.818))
    g.flush(label=' · 前庭')
    for i in range(231):
        a=U(-2.45,1.24);radius=U(40.76,158.23)
        x=radius*sin(a);y=radius*cos(a)
        if abs(x)<25. and y<43:continue
        if x>25.436 and y<12.:continue
        tree(x,y,U(7.178,15.364),U(1.6,4.116),0)
    g.flush(label=' · 远岸')
def build(c,M):
    ground(c,M)
    streets(c,M)
    trees(c,M)
