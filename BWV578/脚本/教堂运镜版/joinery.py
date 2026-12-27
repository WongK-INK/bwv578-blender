"""Fit the animated two-manual console in the actual west organ. One instrument for both interior sets."""
import math,bmesh,bpy
from math import cos,sin,pi,tau,sqrt
from mathutils import Vector
from craft import Craft,col,link,form,light,B,S
from cut import LOFT
def arrange():
    # Remove the old distant stand-in keys and stops from their individual cuboids.
    # Split the plinth into right and left returns, so the pedals can sit flush with the floor.
    chamber=col('Grand orgue • 主风琴柜')
    cat=B.collections['Cathedral']
    counts={}
    for obj in list(cat.objects):
        if not obj.name.startswith(('Orgue | ','Relief · Orgue | ')):continue
        obj.hide_render=False
        chamber.objects.link(obj);cat.objects.unlink(obj)
        obj.location=Vector(LOFT)
        if not obj.name.startswith('Orgue | '):continue
        if obj.name not in ['Orgue | Dark oak','Orgue | Voicing slit','Orgue | Bone','Orgue | French walnut','Orgue | Aged leaf','Orgue | Marquetry','Orgue | Amber reflection']:continue
        bm=bmesh.new();bm.from_mesh(obj.data)
        gone=[]
        for v in bm.verts:
            if v.tag:continue
            stack=[v];v.tag=True;pts=[]
            while stack:
                p=stack.pop();pts.append(p)
                for edge in p.link_edges:
                    other=edge.other_vert(p)
                    if not other.tag:other.tag=True;stack.append(other)
            if len(pts)!=8:continue
            x,y,z=sum((q.co for q in pts),Vector())/8.
            if (abs(x)<.8 and 5.49<z<6.323 and -1.79<y<-1.365) or (abs(x)<.01 and z<5.24 and y<-.88):
                gone+=pts
        if gone:bmesh.ops.delete(bm,geom=gone,context='VERTS')
        counts[obj.name]=len(gone)//8;bm.to_mesh(obj.data);obj.data.update();bm.free()
    print('Original keyboard proxy replaced',counts,flush=True)
    assert counts['Orgue | Bone']==128 and counts['Orgue | Voicing slit']==78
    # The lower half of the gallery stays clear. Replace the original room and generic floor.
    for ob in list(B.collections['Loft'].objects):
        if ob.type!='LIGHT':B.objects.remove(ob,do_unlink=True)
    B.objects.remove(B.objects['Floor'],do_unlink=True)
    for n in ['Pedal_edge_-1','Pedal_edge_1','Pedal_front','Pedal_underlay','Pedal_back']:
        B.objects.remove(B.objects[n],do_unlink=True)
    return chamber
def place_hall():
    delta=Vector(LOFT)-Vector((50,0,0))
    for group in ['Cathedral','Sanctuary • 圣所与中殿']:
        for obj in B.collections[group].objects:obj.location+=delta
    # The copy of the key action is gone. The gallery's own desk light illuminates the score.
    for o in B.collections['Cathedral'].objects:
        if o.name=='Console':o.data.energy=.85
def flute(g,m,cap,bright,x,y,z0,z1,r):
    H=z1-z0
    prof=[(0,r*1.21),(.033*H,r*1.22),(.043*H,r*1.13),(.057*H,r*1.13),(.064*H,r*.94),
          (.09*H,r*.97),(.135*H,r*1.03),(.843*H,r*.805),(.883*H,r*.824),(.89*H,r*.934),
          (.9*H,r*.95),(.933*H,r*1.21),(.973*H,r*1.223),(.991*H,r*1.14),(H,r*1.11)]
    g.turn(m,x,y,z0,prof,36,cap=True)
    for h,w in [(.048,1.139),(.084,1.046),(.866,.892),(.947,1.255),(.974,1.227)]:
        g.turn(bright,x,y,z0+H*h,[(-r*.056,r*w*.966),(-r*.015,r*w),(.025*r,w*r),(.056*r,r*w*.984)],32)
    for j in range(11):
        a=pi*(1.02+j*.096)
        u=cos(a);v=sin(a)
        g.rod(cap,(x+1.016*r*u,y+1.016*r*v,z0+.129*H),(x+.806*r*u,y+.806*r*v,z1-.158*H),r*.068,r*.052,8)
def leaf(g,m,x,y,z,dx,dz,w,q=.012,dish=0.):
    L=max(.0001,math.hypot(dx,dz));u=-dz/L;v=dx/L
    vs=[];fs=[]
    for k in range(11):
        f=k/10;W=w*(.02+sin(pi*f)**.715);curve=dish*sin(pi*f)
        a=x+f*dx+u*curve;b=z+f*dz+v*curve
        for s,t in [(-1,0),(-.74,.52),(-.32,.785),(0,1.18),(.32,.785),(.74,.52),(1.,0),(0,-.28)]:
            vs.append((a+s*W*u,y-q*t*(.12+sin(pi*f)**.54),b+s*W*v))
    for i in range(10):
        for j in range(8):fs.append((8*i+j,8*(i+1)+j,8*(i+1)+(j+1)%8,8*i+(j+1)%8))
    g.add(m,vs,fs,True)
def scallop(g,br,hi,x,y,z,size):
    for j in range(-6,7):
        t=j*.165;h=size*(.914-.213*abs(j/6))
        leaf(g,br if j%3 else hi,x,y,z,sin(t)*h,cos(t)*h,.074*size,.117*size,.026*size*sin(t))
    g.sphere(hi,x,y-.076*size,z+.064*size,size*.151,size*.084,size*.090,16)
def scroll(g,br,hi,x,y,z,size,sign):
    prev=None
    for i in range(41):
        f=i/40
        a=1.046*pi+f*tau*1.169;R=size*(1.-f*.892)
        v=(x+sign*R*cos(a),y-.021*size*sin(2*a),z+R*sin(a))
        if prev:
            g.rod(br,prev,v,size*(.094-.061*f),n=8)
            if i in (5,10,16,22):
                leaf(g,hi if i%2==0 else br,*v,(v[0]-prev[0])*2.587,(v[2]-prev[2])*3.25,size*.086,size*.075,sign*size*.057)
        prev=v
    g.sphere(hi,*v,.089*size,n=12)
def bench(rail,stile,dark,oak,brass,old):
    # A free-standing organ bench. The span allows every pedal to move under it.
    c=col('Banc • 管风琴长凳')
    g=Craft(c,label='琴凳');b=g.box
    Y=-.583
    b(dark,0,Y,.557,1.394,.231,.065)
    b(rail,0,Y,.574,1.472,.268,.027)
    b(rail,0,Y,.598,1.509,.298,.044)
    g.flush(.0093,5,' · 圆边实木座')
    for sign in [-1,1]:
        b(dark,0,Y+sign*.145,.591,1.469,.0065,.010)
        b(brass,0,Y+sign*.148,.589,1.471,.002,.0018)
        b(rail,0,Y+sign*.117,.55,1.367,.013,.046)
        b(dark,0,Y+sign*.124,.548,1.325,.005,.026)
        b(oak,0,Y+sign*.126,.547,1.288,.004,.021)
        b(brass,0,Y+sign*.128,.547,1.219,.002,.0017)
    g.flush(.0014,3,' · 镶线')
    for sign in [-1,1]:
        x=.693*sign
        for a in (-1,1):
            b(dark,x,Y+a*.121,.013,.093,.093,.024)
            b(rail,x,Y+a*.121,.021,.105,.108,.024)
        b(rail,x,Y,.05,.101,.355,.052)
        b(dark,x,Y,.082,.086,.317,.019)
        b(oak,x,Y,.091,.081,.297,.016)
        b(rail,x,Y,.516,.095,.294,.034)
        b(dark,x,Y,.494,.086,.287,.013)
        # The two ends carry carved panels, with a recessed central field.
        b(stile,x,Y,.294,.046,.158,.397)
        b(dark,x+sign*.025,Y,.293,.009,.138,.333)
        b(rail,x+sign*.03,Y,.293,.006,.114,.31)
        g.flush(.0044,4,' · 凳脚')
        for a in (-1,1):
            flute(g,stile,dark,old,x,Y+a*.11,.091,.492,.033)
        g.basis((x+sign*.032,Y,0),sign*pi/2)
        scallop(g,oak,old,0,-.002,.319,.059)
        for k in (-1,1):
            leaf(g,oak,.012*k,-.003,.234,.014*k,.068,.011,.005,k*.009)
        g.identity()
    g.flush(label=' · 立柱与贝饰')
    return c
def pedal_frame(g,rail,stile,dark,oak,brass,old,red):
    b=g.box
    b(dark,0,-.141,.006,1.233,.588,.012)
    b(dark,0,.15,.052,1.248,.045,.104)
    # Just below the lowered naturals. A returned base, inset fillet and felt in the hammer gap.
    b(rail,0,-.46,.023,1.297,.032,.046)
    b(dark,0,-.478,.018,1.306,.008,.014)
    b(brass,0,-.482,.0275,1.271,.0013,.002)
    b(red,0,-.4428,.023,1.17,.0024,.014)
    g.flush(.0027,3,' · 前沿')
    for s in (-1,1):
        # A rising S-curve from the fine front rail to the heavy console cheeks.
        # Model the returned edges as an extrusion of profiled sections along Y.
        def shape(t):
            v=max(0,min(1,(t-.205)/.731))
            return .076+.107*v**2*(3-2*v)+.0104*math.exp(-((t-.084)/.084)**2)
        for layer,mat in enumerate([stile,dark,rail,brass]):
            pts=[];fs=[]
            for i in range(49):
                t=i/48;y=-.479+t*.636;h=shape(t)
                u=.585;w=.069-.004*sin(pi*t)
                sections=[((u,.003),(u+w,.003),(u+w,h-.009),(u,h-.009)),
                          ((u-.002,h-.022),(u+w+.002,h-.022),(u+w+.002,h-.009),(u-.002,h-.009)),
                          ((u,h-.01),(u+w,h-.01),(u+w,h+.001),(u,h+.001)),
                          ((u+.014,h+.0004),(u+.017,h+.0004),(u+.017,h+.002),(u+.014,h+.002))]
                pts.extend((s*xx,y,zz) for xx,zz in sections[layer][::s])
                if i:
                    for k in range(4):
                        j=4*(i-1);fs.append((j+k,j+4+k,j+4+(k+1)%4,j+(k+1)%4))
            g.add(mat,pts,fs+[(0,1,2,3),(195,194,193,192)])
            g.flush(.00294 if layer==0 else .0014,3,' · 曲线侧框')
        b(dark,s*.62,-.25,.015,.084,.492,.03)
        b(rail,s*.62,-.216,.05,.067,.526,.027)
        b(dark,s*.62,-.481,.041,.053,.004,.046)
        g.flush(.0035,3,' · 回边')
        g.ring(brass,s*.62,-.487,.041,.014,.00133,24)
        g.turn(old,s*.62,-.486,.041,[(-.004,.008),(.0001,.011)],14,axis='y',cap=True)
        for t in [.068,.456,.921]:
            g.turn(old,s*.633,-.479+t*.636,shape(t),[(0,.004),(.002,.0044)],16,cap=True)
        g.basis((s*.653,0,0),s*pi/2)
        scroll(g,oak,old,-.131*s,-.001,.091,.054,s)
        g.identity()
    g.flush(label=' · 铜钉与卷叶')
def build(c):
    m=lambda s:B.materials['Console • '+s]
    rail=m('French walnut | rails');dark=m('Dark walnut moulding');stile=m('French walnut | stiles')
    brass=m('Aged brass');old=B.materials['Pistons · Antique bronze'];oak=B.materials['Orgue | Marquetry']
    red=m('Wool bushing');yellow=B.materials['Orgue | Chased rim'];gold=B.materials['Orgue | Aged leaf']
    shade=B.materials['Orgue | Voicing slit']
    main=arrange()
    bench(rail,stile,dark,oak,brass,old)
    pedal_frame(Craft(c,label='脚键台'),rail,stile,dark,oak,brass,old,red)
    g=Craft(main,label='琴柜');b=g.box
    # Keep a continuous oak gallery above the actual church floor without an infinite studio plane.
    b(dark,0,-.253,-.005,10.42,2.987,.008)
    for i in range(21):
        y=-1.74+.143*i
        b(rail,0,y,-.00247,10.415,.1423,.00413)
    g.flush(.0007,2,' · 楼廊地板')
    for s in [-1,1]:
        b(dark,s*2.141,.386,.65,2.962,.281,1.296)
        for z,d,w,h,mat in [(.022,.376,2.925,.044,dark),(.064,.318,2.92,.058,rail),(.101,.263,2.84,.042,dark),
                (.133,.194,2.856,.034,rail),(.154,.181,2.835,.012,brass),(.192,.151,2.78,.067,rail)]:
            b(mat,s*2.115,.079-d/2,z,w,d,h)
        b(stile,.721*s,.179,.688,.112,.459,1.376)
        b(rail,.764*s,.047,.647,.135,.287,1.27)
        b(dark,.752*s,-.101,.675,.189,.049,1.354)
        b(stile,.837*s,-.064,.622,.078,.079,1.256)
        b(old,.837*s,-.109,.622,.029,.015,1.217)
        b(rail,.695*s,-.09,.103,.126,.179,.206)
        b(dark,.719*s,-.099,.184,.145,.206,.056)
        b(old,.717*s,-.099,.21,.141,.203,.011)
        b(rail,.731*s,-.089,1.224,.157,.193,.162)
        b(dark,.731*s,-.105,1.308,.173,.213,.062)
        for x in [.94,1.67,2.326]:
            b(stile,x*s,-.116,.697,.093,.084,.966)
            b(dark,x*s,-.167,.698,.077,.042,.839)
        # Matching smaller pipe ranks sit in the lower positive case to left and right of the console.
        for xx,n,ww in [(1.297,9,.579),(2.001,7,.49)]:
            b(dark,xx*s,-.091,.718,ww+.091,.143,1.046)
            b(shade,xx*s,-.173,.732,ww+.034,.069,1.001)
            for z,th,q,mat in [(.239,.044,.206,dark),(.268,.049,.167,rail),(.294,.009,.161,gold),
                    (.31,.023,.151,rail),(1.157,.084,.143,rail),(1.217,.025,.166,gold),(1.267,.073,.184,dark)]:
                b(mat,xx*s,-.224,z,ww+.139,q+.089,th)
            for z,width,depth,h,mat in [(1.101,.088,.066,.022,dark),(1.12,.103,.06,.013,brass),(1.236,.111,.066,.019,rail),(.317,.119,.072,.027,rail)]:
                b(mat,xx*s,-.311,z,ww+width,depth,h)
            for a in [-1,1]:
                x=(xx+a*(ww/2+.018))*s
                b(stile,x,-.247,.718,.043,.144,.812)
                b(gold,x,-.322,.718,.011,.008,.801)
    b(stile,0,.221,1.267,1.502,.049,.316)
    b(dark,0,.01,1.347,1.82,.383,.054)
    b(rail,0,-.066,1.315,1.704,.237,.042)
    b(gold,0,-.19,1.326,1.69,.013,.011)
    g.flush(.003,3,' · 侧柜')
    tin=B.materials['Orgue | Hammered tin']
    for s in [-1,1]:
        flute(g,stile,dark,brass,s*.733,-.149,.214,1.165,.065)
        for j in range(13):
            x=s*(.735+j*.125)
            g.sphere(old,x,-.198,1.3,.008,n=10,s=6)
        for xx,n,ww in [(1.297,9,.579),(2.001,7,.49)]:
            for k in range(n):
                a=(k-(n-1)/2)/(n*.5);x=xx*s+(k-(n-1)/2)*ww/n
                y=-.239-.043*(1-a*a)
                r=ww/n*.437
                z=.504-.06*(abs(a))+.013*sin(a*4)
                g.turn(tin,x,y,0,[(.314,.0064),(z-.011,r),(z,r),(1.124,r)],28)
                g.turn(old,x,y,0,[(z-.008,r+.00058),(z-.004,r+.00058)],28)
                b(shade,x,y-r,z+.009,r*1.067,.0028,.0147)
                g.slab(B.materials['Orgue | Lead'],[(x-r*.58,z+.0165),(x+r*.58,z+.0165),(x,z+.052)],y-r,.0029)
            scallop(g,gold,yellow,xx*s,-.383,1.115,.127)
            for k in [-1,1]:
                scroll(g,gold,yellow,xx*s+k*.131,-.376,1.108,.078,k)
                leaf(g,gold,xx*s+k*.08,-.37,1.124,k*.194,-.089,.026,.017,-.02*k)
        # Smaller medallions below the stop jambs and a carved fallboard rail.
        for k in (0,1):scroll(g,brass,old,s*(.395+.112*k),.079,.457,.047,s*(1 if k else -1))
        scallop(g,brass,old,s*.45,.072,.468,.078)
        for a in [-1,1]:
            leaf(g,oak,s*.45+a*.029,.088,.435,a*.053,-.081,.014,.011,a*.02)
        for j in range(7):
            leaf(g,gold,s*.733,-.197,1.133,(j-3)*.022,.115-.012*abs(j-3),.012,.015)
    scallop(g,oak,gold,0,.067,.196,.082)
    for sign in [-1,1]:scroll(g,oak,gold,sign*.087,.083,.235,.043,sign)
    g.flush(label=' · 灰锡音管与叶饰')
    for s in [-1,1]:
        light(c,'侧柜 · 门柱',(1.058*s,-.859,1.337),(.75*s,.053,.615),5.18,.21,1.12,(1,.831,.669),.65,True,2.12)
        light(c,'侧柜 · 锡管',(1.661*s,-1.013,1.07),(1.307*s,-.175,.85),4.71,.118,.948,(1,.853,.743),.69,True,2.29)
        light(c,'琴凳 · 回照',(1.081*s,-1.055,.973),(.372*s,-.55,.476),2.49,.552,.43,(1,.831,.661),.56,True,1.848)
        light(c,'凳脚 · 掠光',(1.181*s,-.83,.38),(.626*s,-.511,.197),1.181,.162,.515,(1,.851,.679),.54,False,1.28)
        # At the edge of the frame retain the real stone returns of the loft.
        b(B.materials['Gallery • Aged limestone'],s*4.934,.946,1.878,2.856,.36,3.992)
        b(B.materials['Gallery • Honed limestone'],s*4.867,.721,.272,2.663,.202,.546)
        b(B.materials['Gallery • Aged limestone'],s*5.251,-.562,1.66,.182,2.936,3.578)
        for j in range(4):
            y=.328-.593*j
            b(B.materials['Gallery • Caen stone'],s*5.133,y,1.171,.098,.528,1.791)
            b(B.materials['Gallery • Aged limestone'],s*5.068,y,1.171,.044,.45,1.679)
            b(B.materials['Gallery • Honed limestone'],s*5.036,y,1.171,.031,.386,1.572)
        for z in [.127,.312,2.028,2.163]:
            b(B.materials['Gallery • Aged limestone'],s*5.061,-.562,z,.227,2.936,.1)
        light(c,'翼侧 · 石廊',(3.29*s,-.576,1.311),(5.13*s,-.283,.782),5.26,.63,1.109,(1.,.826,.653),.48,False,3.36)
        for x in [3.726,5.727]:
            flute(g,B.materials['Gallery • Caen stone'],B.materials['Gallery • Aged limestone'],brass,s*x,.54,.01,3.277,.186)
        light(c,'柱墙 · 低返照',(3.457*s,-1.489,1.032),(4.237*s,.708,1.661),9.241,1.079,2.007,(1,.813,.64),.26,False,4.79)
    g.flush(label=' · 楼座石壁')
    light(c,'琴灯 · 上层托板',(0,-.231,1.249),(0,.01,.831),2.37,.574,.084,(1,.867,.727),.35,True,.811)
    light(c,'正面反光',(.044,-1.7,1.016),(.029,-.036,.651),5.32,1.374,.851,(1,.888,.773),.32,True,2.873)
    light(c,'座面反光',(-.147,-1.208,1.348),(.021,-.588,.519),2.63,1.112,.558,(1,.833,.684),.32,False,1.5)
    # Control falloff from the close-up lamps at the opposite end of the nave.
    for n in ['Studio','Loft']:
        for ob in B.collections[n].objects:
            if ob.type=='LIGHT':
                if not ob.data.use_custom_distance or ob.data.cutoff_distance>4.1:
                    ob.data.use_custom_distance=True;ob.data.cutoff_distance=3.63
