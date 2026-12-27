"""A stone west front with twin belfries framing the organ, a long nave, side chapels and a crossing lantern.
The last camera travels across and above this mesh. The town, sky, trees, masonry and all ornament are generated in 3D.
"""
from math import sin,cos,pi,tau,sqrt,atan2
import math,random,os
from mathutils import Vector
from craft import Craft,col,B,S,link,light,form
from dusk import CENTRE,world,material,backdrop,illum
from tracery import set_glass,window,wheel
from joinery import scallop,scroll,leaf
def roof(g,m,metal,x,y,z,w,d,h,seams=True):
    # A gabled, standing-seam roof over a nave or transept.
    g.slab(m,[(x-w/2,y0) for y0 in [z-.12]]+[(x+w/2,z-.12),(x+w/2,z),(x,z+h),(x-w/2,z)],y,d)
    g.rod(metal,(x,y-d/2-.055,z+h),(x,y+d/2+.055,z+h),.124,n=10)
    if seams:
        for j in range(int(d/.64)+1):
            Y=y-d/2+j*.64
            for k in [-1,1]:
                g.rod(metal,(x+k*w/2,Y,z+.011),(x,Y,z+h+.011),.027,n=6)
def pediment(g,body,stone,cap,bronze,x,y,z,w,h,depth):
    def layer(mat,at,W,Z,H,d):
        g.slab(mat,[(x-W/2,Z),(x+W/2,Z),(x,Z+H)],at,d)
    layer(body,y,w,z,h,depth)
    face=y-depth/2
    layer(stone,face-.042,w*.899,z+.091,h*.844,.138)
    layer(body,face-.12,w*.736,z+.184,h*.688,.076)
    for offset,rise,t,d,mat in [(.01,-.09,.236,.258,body),(.119,.084,.108,.161,stone),(.166,.206,.056,.189,cap),(.184,.278,.059,.208,stone)]:
        w2=w*.534
        for k in [-1,1]:
            a=x+k*w2
            q=z+h+rise
            z0=z+rise-h*.068
            u=[(a,z0-t*.50),(x,q-t*.50),(x,q+t*.50),(a,z0+t*.50)]
            g.slab(mat,u[::-k],face-offset,d)
        g.box(mat,x,face-offset,z-rise*.47,2*w2,d,t)
    for k in [-1,1]:
        for j in range(1,int(w*1.51)):
            a=j/(w*1.51)
            g.box(stone,x+a*k*w*.469,face-.103,z+h*(1-a*.94)-.249,.202,.195,.213)
    scallop(g,stone,cap,x,face-.27,z+.311,min(h*.566,1.67))
    for k in [-1,1]:
        scroll(g,stone,cap,x+k*w*.111,face-.239,z+h*.293,h*.156,k)
        leaf(g,cap,x+k*.35,face-.261,z+.294,k*w*.201,.112*h,.131,.131,.212*k)
def materials():
    return dict(stone=material('Quarry · buff ashlar',(.361,.306,.254),.804,0.,.104,(1.4,1.4,.68),.744,1.966),
                cap=material('Quarry · cornice',(.61,.526,.418),.708,.02,.074,(1.42,1.31,.533),.523,1.56),
                key=material('Quarry · chalk and lime',(.524,.429,.325),.776,.0,.088,(1.74,1.699,.566),.689,2.03),
                shadow=material('Quarry · rain darkened',(.151,.135,.124),.887,.0,.038,(1.505,1.357,.798),.654,2.13),
                drum=material('Quarry · soot',(.179,.153,.118),.715,0.,.086,(1.37,1.44,.623),.711,1.54),
                oak=material('Entry · aged heartwood',(.074,.031,.016),.394,0.,.057,(5.9,4.2,.505),.816,3.957),
                wood=material('Entry · quartered oak',(.189,.077,.024),.461,0.,.078,(3.584,4.4,.6),.632,4.68),
                slate=material('Standing seam · slate',(.047,.063,.078),.356,.157,.143,(.786,1.,1.7),.625,2.89),
                lead=material('Standing seam · zink',(.099,.121,.128),.412,.378,.15,(1.,1.,1.),.393,3.26),
                roof=material('Patina · verdigris',(.065,.124,.126),.402,.373,.139,(1.126,1.238,.694),.841,.881),
                rib=material('Patina · copper seams',(.124,.173,.171),.386,.513,.157,(1.,1.,1.),.611,1.111),
                gold=material('Bell metal · polished gold',(.691,.403,.109),.265,.81,.183,(1.,1.,1.),.201,2.19),
                bronze=material('Bell metal · bronze',(.264,.125,.029),.318,.762,.123,(1.07,1.056,.65),.542,3.66),
                iron=form('Bell metal · iron',(.033,.027,.021),.373,.611,.118),
                dark=form('Recess · air',(.018,.013,.009),.785,0,.051),
                clock=material('Clock · deep enamel',(.019,.036,.042),.288,.326,.142,(1.,1.,1.),.48,2.66),
                wick=form('Square · lanthorn',(1.,.553,.183),.311,0.,8.39),
                glass=set_glass('Evening glass',.859))
def column(g,M,x,y,z0,z1,r,detail=0):
    stone=M['stone'];cream=M['cap'];ash=M['key'];shade=M['shadow'];gold=M['bronze']
    b=g.box
    h=z1-z0
    b(ash,x,y,z0+r*.39,r*2.81,r*2.82,.781*r)
    for u,q,t,mat in [(.721,1.473,.194,cream),(.946,1.326,.203,stone),(1.162,1.201,.233,ash)]:
        b(mat,x,y,z0+r*u,r*2*q,r*2*q,r*t)
    for u,q,t,m in [(.106,1.51,.212,cream),(.317,1.41,.166,ash),(.462,1.25,.112,shade)]:
        b(m,x,y,z1-r*u,r*2*q,r*2*q,r*t)
    g.turn(ash,x,y,z0,[(1.29*r,r*1.245),(1.39*r,r*1.323),(1.51*r,r*1.309),(1.63*r,r*1.045),
          (1.694*r,r*1.098),(1.78*r,r*.99),(h-2.19*r,r*.806),(h-2.125*r,r*.913),(h-2.027*r,r*.91),
          (h-1.923*r,r*.801),(h-1.627*r,r*.888),(h-1.322*r,r*.913),(h-.588*r,r*1.236),(h-.479*r,r*1.313)],32)
    if detail:
        for i in range(18):
            a=tau*i/18;c=cos(a);s=sin(a)
            if s<.5:g.rod(stone,(x+r*.997*c,y+r*.997*s,z0+1.82*r),(x+r*.806*c,y+r*.806*s,z1-2.22*r),.043*r,.039*r,6)
            g.rod(cream,(x+.813*r*c,y+.813*r*s,z1-1.962*r),(x+1.166*r*c,y+1.166*r*s,z1-.627*r),.061*r,.151*r,7)
        for k in [-1,1]:
            scroll(g,cream,ash,x+k*1.078*r,y-1.139*r,z1-.736*r,r*.342,k)
        scallop(g,cream,ash,x,y-r*1.152,z1-1.53*r,r*.887)
def cross(g,M,x,y,z,h):
    G=M['gold'];D=M['bronze']
    g.turn(D,x,y,z,[(-h*.041,h*.134),(.037*h,.121*h),(.061*h,.084*h),(.108*h,.071*h),(.135*h,.036*h)],16,cap=True)
    g.sphere(G,x,y,z+.119*h,.082*h,n=16)
    for mat,w,t in [(D,.054,.033),(G,.027,.048)]:
        g.box(mat,x,y,z+h*.556,h*w,h*t,h*.857)
        g.box(mat,x,y,z+h*.697,h*.532,h*t,h*w)
    g.ring(G,x,y,z+h*.697,h*.119,h*.012,32)
    for a,b in [(0,.988),(.265,.697),(-.265,.697)]:
        g.sphere(G,x+h*a,y,z+h*b,h*.041,n=12)
def clock(g,M,x,y,z,r):
    metal=M['gold'];face=M['clock'];trim=M['cap']
    for m,p,q in [(M['shadow'],.012,1.132),(trim,.073,1.088),(M['bronze'],.171,1.033),(face,.201,.981)]:
        g.turn(m,x,y-p,z,[(-.094,q*r),(.041,q*r)],64,axis='y',cap=True)
    y-=.32
    for q,h,m in [(1.,.026,metal),(.953,.015,metal),(.676,.009,metal),(.589,.008,M['bronze'])]:
        g.ring(m,x,y,z,q*r,h*r,80)
    for i in range(60):
        a=tau*i/60
        ca=cos(a);sa=sin(a)
        P=lambda f,u,v:(x+r*(f*ca-u*sa),y-v*r,z+r*(f*sa+u*ca))
        g.rod(metal,P(.875 if i%5 else .78,0.,.01),P(.934,0,.01),r*(.006 if i%5 else .016),n=5)
        if i%5==0:
            for sign in [-1,1]:g.rod(metal,P(.751,-.049*sign,.01),P(.842,-.049*sign,.01),.013*r,n=6)
            g.sphere(metal,*P(.567,0,.008),.031*r,n=8,s=5)
    # Hand-set Roman numerals. The four faces share the same late-afternoon time.
    for i,digits in enumerate(('XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI')):
        theta=pi*.5-tau*i/12
        ca=cos(theta);sa=sin(theta)
        def dial(u,v):
            return (x+r*(ca*(.719+v)+sa*u),y-.059,z+r*(sa*(.719+v)-ca*u))
        for j,ch in enumerate(digits):
            dx=(j-(len(digits)-1)*.5)*.061
            strokes={'I':[(0.,0.)],'X':[(-.023,.023),(.023,-.023)],'V':[(0.,-.023),(0.,.023)]}[ch]
            for u,v in strokes:g.rod(metal,dial(dx+u,-.055),dial(dx+v,.055),r*.0069,n=6)
            for dy in [-.056,.056]:g.rod(metal,dial(dx-.017,dy),dial(dx+.017,dy),r*.0049,n=5)
    for a,length,t in [(pi/2-tau*51/60,.774,.0151),(pi/2-tau*4.85/12,.531,.0278)]:
        p=(x+length*r*cos(a),y-.09,z+length*r*sin(a))
        g.rod(metal,(x-.17*r*cos(a),y-.09,z-.17*r*sin(a)),p,r*t,r*t*.63,n=9)
        g.sphere(metal,*p,r*t*1.33,n=10)
        g.ring(metal,x+length*.661*r*cos(a),y-.091,z+length*.661*r*sin(a),r*t*1.91,r*t*.454,n=20)
    g.sphere(metal,x,y-.123,z,r*.071,n=14)
def portal(g,M,x,y,z,w,h,detail=True):
    st=M['key'];pale=M['cap'];smoke=M['shadow'];br=M['bronze'];oak=M['oak'];gold=M['gold']
    b=g.box;r=w/2;top=z+h-r
    for R,W,d,m in [(-.013,.153,.121,smoke),(.137,.123,.224,st),(.271,.079,.274,pale),(.357,.19,.242,st)]:
        g.arc(m,x,y-d,top,r+R,W,d+.128,n=44)
        for k in [-1,1]:b(m,x+(r+R+W/2)*k,y-d,z+(h-r)/2,W,d+.128,h-r+.01)
    for j in range(18):
        a=j*pi/18
        g.arc(pale,x,y-.414,top,r+.38,.163,.102,a+.011,a+pi/18-.011,n=5)
    b(pale,x,y-.406,top+r+.442,.339,.248,.518)
    b(smoke,x,y-.029,z+(h-r)/2,w,.117,h-r)
    g.arc(smoke,x,y-.029,top,0,r,.117,n=56)
    b(oak,x,y-.107,z+(h-r)/2,w-.13,.089,h-r-.033)
    g.arc(M['glass'][0],x,y-.101,top,0,r-.078,.073,n=36)
    for i in range(12):
        a=i*pi/12
        g.rod(br,(x,y-.155,top),(x+cos(a)*(r-.069),y-.155,top+sin(a)*(r-.069)),.024,n=8)
    for q in [.23,.59,.885]:g.arc(br,x,y-.169,top,r*q,.029,.043,n=48)
    b(st,x,y-.246,top,w+.421,.529,.162)
    for k in [-1,1]:
        X=x+k*.243*w
        b(M['wood'],X,y-.153,z+(h-r)/2,w*.424,.075,(h-r)-.221)
        for j in range(3):
            v=z+(j+.5)*(h-r)/3
            b(oak,X,y-.207,v,w*.379,.069,.271*(h-r))
            b(br,X,y-.247,v,w*.333,.026,.23*(h-r))
            b(oak,X,y-.268,v,w*.308,.032,.211*(h-r))
            if detail:scallop(g,M['wood'],br,X,y-.289,v-w*.088,.186*w)
        g.ring(gold,x+k*.101*w,y-.332,z+.42*(h-r),w*.029,w*.005,24)
        if detail:
            for j in range(18):
                g.sphere(br,x+k*.442*w,y-.213,z+.21+j*(h-r-.42)/17,.026,n=8,s=5)
def cornice(g,M,x,y,z,w,d,r=1.):
    for k,t,h,name in [(-.324,.035,.078,'shadow'),(-.213,.11,.152,'stone'),(-.109,.196,.068,'cap'),
                       (.017,.16,.153,'key'),(.112,.239,.065,'cap'),(.186,.345,.081,'stone'),(.263,.373,.062,'lead')]:
        g.box(M[name],x,y,z+r*k,w+2*t*r,d+2*t*r,h*r)
def bell(g,M,x,y,z,r):
    bellmetal=M['bronze'];sh=M['iron'];glint=M['gold']
    g.turn(bellmetal,x,y,z,[(a*r,b*r) for a,b in [(.123,.842),(.04,.854),(0,.971),(.044,1.013),(.112,.941),(.154,.889),
            (.19,.824),(.241,.798),(.36,.728),(.62,.617),(.87,.564),(1.11,.517),(1.174,.508),(1.222,.432),(1.287,.259),(1.309,.124),(1.309,.001)]],52)
    for h,q in [(.081,.986),(.12,.945),(.211,.822),(.797,.587),(.828,.581),(1.023,.55),(1.116,.533)]:
        g.turn(glint,x,y,z,[((h-.012)*r,q*r),((h-.007)*r,(q+.02)*r),((h+.012)*r,q*r)],48)
    g.rod(sh,(x,y,z+r*1.249),(x,y,z-.184*r),r*.054,n=16)
    g.sphere(bellmetal,x,y,z-.118*r,r*.118,r*.118,r*.174,n=16)
    for j in [-1,0,1]:
        g.ring(sh,x+j*.194*r,y,z+1.386*r,.171*r,.038*r,20)
    g.box(M['oak'],x,y,z+1.537*r,2.095*r,.371*r,.337*r)
    g.rod(sh,(x-r*2.36,y,z+1.52*r),(x+r*2.36,y,z+1.52*r),.077*r,n=12)
    for k in [-1,1]:g.box(sh,x+k*.613*r,y,z+1.54*r,.111*r,.412*r,.369*r)
    for i in range(10):
        a=tau*i/10;g.sphere(glint,x+.559*r*cos(a),y+.559*r*sin(a),z+.943*r,.041*r,.041*r,.066*r,n=8,s=5)
    g.box(glint,x,y-.64*r,z+.65*r,.034*r,.031*r,.301*r)
    g.box(glint,x,y-.64*r,z+.706*r,.19*r,.032*r,.036*r)
def tower(g,M,X):
    b=g.box;Y=2.49;w=5.65
    st=M['stone'];ash=M['key'];cream=M['cap'];sh=M['shadow'];gold=M['gold']
    b(st,X,Y,10.572,w,w,21.197)
    for z,wid,r in [(.97,w+.234,1.37),(7.677,w,1.12),(15.57,w,1.197),(20.794,w,1.334),(21.63,w-.112,1.24)]:
        cornice(g,M,X,Y,z,wid,wid,r)
    for i in range(4):
        ang=i*pi/2
        g.basis((X+(w/2)*sin(ang),Y-(w/2)*cos(ang),0),ang)
        for s in [-1,1]:
            for bot,top,d in [(1.198,7.411,.326),(7.96,15.279,.318),(15.883,20.422,.279)]:
                for x in [2.478,1.985]:
                    b(ash,x*s,-.082,(bot+top)*.5,.43,.292,top-bot)
                    b(cream,x*s,-.246,(bot+top)*.5,.29,.064,top-bot-.666)
                    for zz in [bot+.105,top-.135]:
                        b(cream,x*s,-.218,zz,.57,.414,.187)
            for j in range(12):b(cream,s*2.527,-.311,1.44+j*.486,.536,.177,.429)
        if i==0:portal(g,M,0,-.047,.812,1.862,4.921,False)
        else:window(g,0,-.083,2.152,1.768,4.375,ash,cream,M['iron'],M['bronze'],M['glass'],0)
        window(g,0,-.077,8.844,2.048,4.727,ash,cream,M['iron'],M['bronze'],M['glass'],0)
        pediment(g,ash,st,cream,gold,0,-.263,13.94,3.076,.936,.265)
        if i in [0,1,3]:clock(g,M,0,-.067,18.164,1.629)
        g.identity()
    b(ash,X,Y,21.203,w-.296,w-.296,.761)
    b(ash,X,Y,26.692,w-.193,w-.193,.443)
    # The belfry is open on all four sides, with stone piers and an actual bell and yoke.
    for i in range(4):
        ang=i*pi/2
        g.basis((X+2.468*sin(ang),Y-2.468*cos(ang),0),ang)
        for k in [-1,1]:
            b(st,k*1.96,.369,24.134,1.212,1.222,4.77)
            column(g,M,k*1.789,-.328,21.889,26.648,.252,1)
            b(cream,k*1.383,-.261,23.292,.166,.169,2.955)
        g.arc(ash,0,.042,24.697,1.296,.415,.686,n=32)
        g.arc(cream,0,-.345,24.697,1.369,.111,.147,n=32)
        for j in range(11):
            a=j*pi/11
            g.arc(cream,0,-.49,24.697,1.491,.195,.135,a+.011,a+pi/11-.011,n=6)
        b(cream,0,-.365,26.264,.274,.544,.519)
        for k in [-1,1]:
            b(st,k*1.188,.084,26.172,1.002,.676,.787)
            b(cream,k*1.411,-.253,24.697,.454,.396,.187)
        b(sh,0,.043,26.511,3.523,.591,.323)
        g.identity()
    cornice(g,M,X,Y,26.916,w-.081,w-.081,1.283)
    for i in [-1,1]:
        for j in [-1,1]:
            a=X+i*2.373;q=Y+j*2.373
            g.turn(ash,a,q,27.162,[(0,.398),(.227,.36),(.41,.228),(.803,.327),(.93,.281),(1.132,.115),(1.376,.051)],16)
            g.sphere(cream,a,q,28.549,.147,n=12)
    bell(g,M,X,Y-.353,22.921,1.188)
    lantern(g,M,X,Y,27.15,1.)
    light(g.c,'钟楼 · 暮光',world((X-1.07,Y-1.402,25.747)),world((X,Y,22.93)),154.,.76,.61,(1.,.606,.284),.87,True,6.)
    light(g.c,'钟楼 · 反光',world((X+.79,Y-1.449,22.347)),world((X,Y,23.53)),24.,.511,1.216,(1.,.738,.474),.62,False,5.78)
def lantern(g,M,x,y,z,k):
    prof=[(0,2.596),(.164,2.579),(.357,2.203),(.628,2.018),(1.01,1.957),(1.57,1.871),
          (2.007,1.65),(2.436,1.251),(2.701,.958),(2.931,.85),(3.121,.936),(3.213,.952)]
    n=8
    g.turn(M['roof'],x,y,z,[(a*k,r*k) for a,r in prof],n,False,offset=pi/8,cap=True)
    for j in range(8):
        a=(j+.5)*tau/8;c=cos(a);s=sin(a)
        for (u,r),(v,q) in zip(prof,prof[1:]):
            g.rod(M['rib'],(x+k*r*c,y+k*r*s,z+u*k),(x+k*q*c,y+k*q*s,z+v*k),.045*k,n=6)
        g.turn(M['lead'],x+k*.696*c,y+k*.696*s,z,[(3.01*k,.111*k),(4.611*k,.102*k)],12)
    g.turn(M['lead'],x,y,z,[(a*k,r*k) for a,r in [(3.07,1.021),(3.262,.99),(3.381,.88),(4.527,.897),(4.659,1.006),(4.804,1.066)] if a<3.49],16,cap=True)
    g.turn(M['roof'],x,y,z,[(a*k,r*k) for a,r in [(4.49,.879),(4.61,1.012),(4.79,.904),(4.991,.708),(5.427,.713),
                (5.925,.439),(6.23,.224),(6.96,.074)]],16,cap=True)
    for u,r in [(3.16,1.02),(4.594,1.049),(6.492,.195)]:
        g.turn(M['gold'],x,y,z,[((u-.043)*k,k*r),((u+.014)*k,k*(r+.026)),((u+.071)*k,k*r)],20)
    cross(g,M,x,y,z+6.82*k,2.26*k)
def church(g,M):
    st=M['stone'];cap=M['cap'];ash=M['key'];sh=M['shadow'];gold=M['gold'];slate=M['slate'];rib=M['lead']
    b=g.box
    # Plinth and stone stairs.
    for i in range(7):b(ash,0,-1.596+i*.306,.066+i*.133,27.179-.126*i,4.937-i*.614,.137)
    for k in [-1,1]:
        for i in range(7):b(st,k*13.087,-3.596+i*.502,.337+i*.06,.541,.558,.679+i*.148)
    b(st,0,16.588,8.25,13.746,33.341,16.528)
    b(ash,0,16.712,4.658,22.34,32.652,9.312)
    roof(g,slate,rib,0,16.483,16.469,14.658,33.849,4.313)
    cornice(g,M,0,16.33,16.219,13.956,33.544,1.12)
    cornice(g,M,0,16.33,9.087,22.594,33.588,.87)
    cornice(g,M,0,16.55,1.003,22.598,33.483,.92)
    # A two-storey frontispiece with a rose window and cupola, echoing the organ crowns.
    b(st,0,-.352,8.486,13.679,.691,16.074)
    for h,w,d,r in [(1.212,13.948,1.825,1.),(7.641,14.102,1.656,1.36),(8.276,13.85,1.47,.875),(15.61,13.847,1.388,.931),(16.217,14.157,1.893,1.384)]:
        cornice(g,M,0,-.642,h,w,d,r)
    portal(g,M,0,-.724,.933,3.671,5.666,True)
    pediment(g,ash,st,cap,gold,0,-1.011,6.556,5.073,1.003,.587)
    for s in [-1,1]:
        for q in [3.086,5.625]:
            column(g,M,s*q,-1.062,1.476,7.237,.371,1)
            column(g,M,s*(q+.311),-1.033,8.49,15.239,.331,1)
        for z in [1.31,8.596]:
            b(sh,4.459*s,-.793,z+2.876,1.614,.261,5.518)
            b(ash,4.459*s,-.964,z+2.876,1.515,.154,5.369)
        window(g,s*4.438,-1.041,2.32,1.22,3.913,ash,cap,M['iron'],M['bronze'],M['glass'],0)
        for u in range(7):
            h=9.23+u*.774
            b(cap,4.469*s,-1.101,h,1.402,.188,.045)
        scallop(g,st,cap,4.467*s,-1.201,10.503,1.179)
    wheel(g,0,-.994,11.958,2.721,ash,cap,M['iron'],M['gold'],M['glass'],True)
    for k in range(32):
        a=k*tau/32
        g.arc(ash,0,-1.007,11.958,3.126,.264,.37,a+.006,a+tau/32-.006,n=6)
    pediment(g,ash,st,cap,gold,0,-.774,16.73,13.44,3.968,1.144)
    cross(g,M,0,-.916,20.956,2.137)
    for s in [-1,1]:
        tower(g,M,s*9.55)
        g.basis((11.169*s,0,0),s*pi/2)
        # Local -Y points outwards from each wall.
        for j in range(6):
            X=(7.921+j*4.174)*s
            window(g,X,-.063,2.184,2.314,5.614,ash,cap,M['iron'],M['bronze'],M['glass'],0)
            b(st,X-1.957*s,-.18,4.48,.582,.604,8.795)
            b(ash,X-1.957*s,-.481,4.683,.417,.21,7.821)
            for z in (1.438,6.716,8.417):b(cap,X-1.957*s,-.354,z,.695,.637,.219)
            for k in [-1,1]:
                for v in range(23):b(sh,X+k*1.598,-.011,1.546+v*.315,.344,.027,.009)
        g.identity()
        # The lean-to aisle roof and raised clerestory along the flanks.
        a=6.853*s;end=11.608*s
        outline=[(a,12.074),(end,9.421),(end,9.211),(a,11.896)]
        g.slab(slate,outline[::-s],18.674,27.118)
        for k in range(47):
            yy=5.16+k*.578
            g.rod(rib,(a,yy,12.085),(end,yy,9.432),.023,n=6)
        g.basis((6.871*s,0,0),s*pi/2)
        for j in range(6):
            X=(7.921+j*4.174)*s
            window(g,X,-.05,12.529,1.895,2.772,ash,cap,M['iron'],M['bronze'],M['glass'],0)
            b(ash,X+1.983,-.122,13.849,.412,.329,4.139)
        g.identity()
    # Transept fronts with a smaller wheel and stepped gable. End of the ambulatory beyond.
    b(st,0,25.212,6.079,28.236,9.045,12.162)
    cornice(g,M,0,25.212,11.961,28.342,9.379,.96)
    g.basis((0,25.212,0),pi/2)
    roof(g,slate,rib,0,0,12.214,10.064,28.834,4.617)
    g.identity()
    for k in [-1,1]:
        g.basis((14.123*k,25.212,0),k*pi/2)
        pediment(g,st,ash,cap,gold,0,-.098,12.216,9.251,4.191,.416)
        for sign in [-1,1]:column(g,M,sign*3.615,-.31,.626,11.647,.377)
        wheel(g,0,-.252,8.465,2.416,st,cap,M['iron'],gold,M['glass'],False)
        portal(g,M,0,-.05,.148,2.33,4.363,False)
        g.identity()
    g.turn(st,0,32.229,0,[(0,6.208),(13.18,6.208)],16,False,cap=True)
    g.turn(slate,0,32.229,0,[(13.17,6.669),(17.361,.39)],16,False,cap=True)
    for j in range(8):
        a=pi*(j+.5)/8
        g.basis((6.159*cos(a),32.229+6.159*sin(a),0),a+pi/2)
        window(g,0,-.077,3.124,1.32,6.771,ash,cap,M['iron'],M['bronze'],M['glass'],0)
        g.identity()
    # Copper crossing with a ribbed cap, a glazed drum and a small open lantern.
    X=0;Y=24.52
    g.turn(st,X,Y,0,[(15.113,6.426),(20.38,6.426),(20.564,6.797),(21.091,6.797),(21.226,6.561),(25.061,6.561),(25.41,6.877)],16,False,offset=pi/16)
    for i in range(16):
        a=i*tau/16
        g.basis((X+6.437*sin(a),Y-6.437*cos(a),0),a)
        window(g,0,-.031,21.568,1.158,3.052,ash,cap,M['iron'],M['bronze'],M['glass'],0)
        column(g,M,1.206,-.112,21.18,24.95,.131)
        g.identity()
    prof=[(25.147,6.916),(25.542,7.021),(25.768,6.817),(26.049,6.642),(27.144,6.499),(28.101,6.161),(29.067,5.62),
          (30.046,4.772),(30.803,3.849),(31.34,2.925),(31.816,1.954),(32.096,1.551)]
    g.turn(M['roof'],X,Y,0,prof,64,True,cap=True)
    for j in range(16):
        a=(j+.5)*tau/16;u=sin(a);v=cos(a)
        for (z,r),(Z,R) in zip(prof,prof[1:]):g.rod(M['rib'],(X+r*u,Y+r*v,z),(X+R*u,Y+R*v,Z),.083,n=8)
    lantern(g,M,X,Y,31.993,.55)
    g.flush(label=' · 西立面与双塔')
    for k in [-1,1]:
        for x,y,z,t,h,p,w in [(3.97,-3.6,1.77,-.74,6.843,51.,1.35),(9.66,-2.983,7.96,-.45,12.5,87.,1.621),
                               (9.55,-2.231,16.024,-.546,18.9,57.,1.196),(9.625,-1.786,21.8,.216,24.26,69.,1.41)]:
            light(g.c,'照明 · 暮祷',world((k*x,y,z)),world((k*x,t,h)),p,w,.226,(1.,.679,.348),.712,False,8.25)
        for y,z,w,e in [(8.452,3.061,2.97,78.3),(16.472,1.831,3.71,101.),(25.218,1.956,3.16,177.)]:
            x=17.688 if y>20 else 14.225
            light(g.c,'照明 · 外廊',world((k*x,y,z)),world((k*(x-3),y,z+4.239)),e,w,.343,(1.,.664,.327),.662,False,10.5)
def build():
    c=col('Vespers • 暮色广场')
    M=materials()
    g=Craft(c,CENTRE,'圣堂')
    church(g,M)
    backdrop(c);illum(c)
    if not os.getenv('SHELL_ONLY'):
        import town
        town.build(c,M)
    else:
        g.box(M['shadow'],0,40,-.598,1100,1060,1.184);g.flush(label=' · 尺度校样')
    return c
