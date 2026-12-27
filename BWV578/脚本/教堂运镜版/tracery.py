"""Stone tracery, leaded grisaille and blown glass for both sides of the nave."""
from math import cos,sin,pi,tau,sqrt,atan2
import random
from craft import form,B
def glass(name,tint,power,scale=9.):
    m=form(name,tint,.235,.17,power)
    t=m.node_tree;link=t.links.new
    sh=t.nodes['Principled BSDF']
    n=t.nodes.new('ShaderNodeTexNoise');n.location=(-690,210)
    tc=t.nodes.new('ShaderNodeTexCoord');tc.location=(-911,165)
    n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=5.75
    n.inputs['Roughness'].default_value=.728;n.inputs['Distortion'].default_value=.43
    link(tc.outputs['Object'],n.inputs['Vector'])
    r=t.nodes.new('ShaderNodeValToRGB');r.location=(-425,212)
    for e,p,f in zip(r.color_ramp.elements,[.24,.781],[.29,1.39]):
        e.position=p;e.color=tuple(v*f for v in tint)+(1.,)
    link(n.outputs['Fac'],r.inputs[0])
    for k in ('Base Color','Emission Color'):link(r.outputs[0],sh.inputs[k])
    bump=t.nodes.new('ShaderNodeBump');bump.location=(-273,-182)
    bump.inputs['Distance'].default_value=.012;bump.inputs['Strength'].default_value=.32
    link(n.outputs['Fac'],bump.inputs['Height']);link(bump.outputs[0],sh.inputs['Normal'])
    return m
def set_glass(label,fac=1):
    panes=[('Champagne',(.94,.642,.294),2.91),('Grisaille',(.96,.854,.674),2.26),
           ('Burnt topaz',(.584,.233,.062),2.51),('Garnet',(.28,.074,.035),1.37),
           ('Bottle',(.079,.103,.122),1.1),('Smoke',(.342,.323,.237),2.62)]
    return [glass(label+' · '+name,col,power*fac) for name,col,power in panes]
def wheel(g,x,y,z,r,stone,pale,lead,bronze,panes,detail=True):
    # A twelve-lobed wheel. A pierced inner wheel and a ring of oculi on alternating spokes.
    rnd=random.Random(1731)
    def p(u,w,d=0):return (x+r*u,y-r*d,z+r*w)
    def radial(a,t):return t*cos(a),t*sin(a)
    def tor(m,u,v,d,q,h,n=72,s=8):
        g.ring(m,*p(u,v,d),q*r,h*r,n,s)
    def disc(m,u,v,d,q,h=.006,n=56):
        g.turn(m,*p(u,v,d),[(-h*r,q*r),(0,q*r)],n,axis='y',cap=True)
    def spoke(m,a,t1,t2,d,q):
        g.rod(m,p(*radial(a,t1),d),p(*radial(a,t2),d),q*r,n=9)
    def lance(a,t,span,half,d,mat,wire):
        v=[]
        for sign in (1,-1):
            for k in range(14):
                h=k/14 if sign==1 else 1-k/14
                vr=sign*half*sin(pi*h)**.845
                u=t+h*span
                v.append((u*cos(a)-vr*sin(a),u*sin(a)+vr*cos(a)))
        g.add(mat,[p(u,w,d) for u,w in v],[tuple(reversed(range(len(v))))])
        if wire:
            for e,j in zip(v,v[1:]+v[:1]):g.rod(lead,p(*e,d+.00082),p(*j,d+.00082),wire*r,n=5)
    disc(panes[4],0,0,0,1.037,n=128)
    for rr,d,w,m in [(1.109,.025,.027,pale),(1.082,.016,.015,stone),(1.039,.041,.035,pale),(1.005,.057,.009,bronze),
              (.985,.029,.011,lead),(.92,.034,.012,bronze),(.902,.023,.014,lead),(.641,.034,.024,stone),
              (.613,.053,.009,bronze),(.226,.057,.026,pale),(.193,.068,.009,bronze),(.119,.075,.008,lead)]:
        tor(m,0,0,d,rr,w,112)
    for i in range(72):
        a=tau*i/72
        g.arc(panes[0 if i%3==0 else 2 if i%2 else 1],x,y-.009*r,z,.925*r,.052*r,.009*r,a+.004,a+tau/72-.004,4)
        if detail:
            u,v=radial(a+tau/144,.951)
            disc(panes[3 if i%3 else 4],u,v,.023,.015,n=8)
    for i in range(12):
        a=tau*i/12
        u,v=radial(a,.769)
        disc(panes[3],u,v,.015,.131,n=36)
        tor(pale,u,v,.041,.129,.016,36)
        tor(lead,u,v,.037,.107,.006,32,6)
        for k in range(5):
            b=a+k*tau/5
            X=u+.058*cos(b);Z=v+.058*sin(b)
            disc(panes[(0,1,2,0,1)[k]],X,Z,.03,.034,n=16)
            if detail:tor(lead,X,Z,.038,.034,.0031,16,5)
        disc(panes[1],u,v,.04,.024,n=18)
        b=a+tau/24
        spoke(stone,b,.22,.922,.065,.017)
        spoke(bronze,b,.227,.91,.081,.0048)
        lance(a,.211,.427,.084,.019,panes[0 if i%2 else 1],.0073)
        lance(a,.275,.314,.046,.024,panes[3 if i%2 else 2],.0037)
        lance(a,.317,.231,.021,.029,panes[0],0)
        lance(b+.056,.66,.236,.026,.021,panes[1],0);lance(b-.056,.66,.236,.026,.021,panes[0],0)
        u,v=radial(a,.561)
        disc(panes[4],u,v,.036,.022,n=12)
        if detail:
            for j in range(2):
                rr=.348+j*.145
                g.arc(lead,x,y-.042*r,z,rr*r,.004*r,.006*r,a-.237,a+.237,9)
    disc(panes[2],0,0,.029,.2,n=54)
    for i in range(12):
        lance(tau*i/12,.025,.165,.022,.047,panes[1],.0026)
    disc(panes[0],0,0,.055,.086,n=28)
    tor(bronze,0,0,.071,.075,.009,32)
    disc(panes[1],0,0,.079,.048,n=30)
    for w,h,a in [(.018,.116,0),(.085,.018,.016)]:
        g.box(bronze,*p(0,a,.102),w*r,.016*r,h*r)
def window(g,x,y,z,width,tall,m,sill,lead,gold,pa,detail=1):
    # Intrados and transom. Each separate pane has an actual lead came and stone surround.
    radius=width/2;h=tall-radius;top=z+h
    rect=g.box
    def ar(mat,offset,u,v,d):
        g.arc(mat,x,y-offset,top,radius+u,v,d,n=36)
        for side in (-1,1):
            rect(mat,x+side*(radius+u+v*.5),y-offset,z+h/2,v,d,h+.007)
    ar(m,.014,.03,.169,.18)
    ar(sill,.117,.076,.051,.108)
    ar(sill,.067,-.013,.032,.071)
    ar(lead,.047,-.055,.045,.064)
    ar(gold,.095,-.031,.009,.024)
    rect(sill,x,y-.063,z-.067,width+.61,.37,.154)
    rect(m,x,y+.012,z-.204,width+.37,.296,.123)
    for side in (-1,1):
        rect(sill,x+side*(radius+.097),y-.047,top-.013,.32,.308,.159)
    for j in range(16):
        a=j*pi/16
        g.arc(pa[(j%4) if j%4!=3 else 0],x,y-.007,top,.012,radius-.049,.009,a+.009,a+pi/16-.009,5)
    g.arc(lead,x,y-.038,top,.50*radius,.028,.045,n=52)
    g.arc(gold,x,y-.058,top,.69*radius,.025,.038,n=52)
    g.arc(sill,x,y-.065,top,.282*radius,.036,.055,n=44)
    g.arc(pa[1],x,y-.041,top,0,.282*radius,.018,n=44)
    rect(lead,x,y-.046,top,width-.052,.087,.074)
    rect(gold,x,y-.092,top+.016,width-.052,.02,.02)
    if detail:
        for i in range(12):
            a=(i+.5)*pi/12
            g.ring(lead,x+cos(a)*radius*.831,y-.049,top+sin(a)*radius*.831,.092*radius,.011*radius,16,5)
    nrow=17 if detail else 10
    ncol=10 if detail else 6
    w=(width-.066)/ncol;unit=(h-.035)/nrow
    rng=random.Random(int(1010*x+93*h))
    for j in range(ncol):
        u=x+w*(j-(ncol-1)/2)
        for k in range(nrow):
            v=z+.018+unit*(k+.5)
            edge=j in (0,ncol-1) or k in (0,nrow-1)
            alt=(j+k)%2
            color=pa[(2 if alt else 3) if edge else rng.choice([0,1,5,1,0,1])]
            rect(color,u,y-.008,v,w-.011,.02,unit-.013)
            if detail and not edge:
                t=.416*w;q=.417*unit
                tile=[(u-t,v),(u,v-q),(u+t,v),(u,v+q)]
                g.slab(pa[5 if alt else 1],tile,y-.024,.007)
                for a,b in zip(tile,tile[1:]+tile[:1]):
                    g.rod(lead,(a[0],y-.031,a[1]),(b[0],y-.031,b[1]),.0067,n=5)
            if detail and edge:
                g.turn(pa[0],u,y-.029,v,[(-.003,.037),(0,.037)],10,axis='y',cap=True)
    rect(lead,x,y+.02,z+h/2,width,.023,h)
    for j in (1,ncol//2,ncol-1):
        rect(lead,x+(j-ncol/2)*w,y-.054,z+h/2,.038,.043,h)
        rect(gold,x+(j-ncol/2)*w,y-.081,z+h/2,.009,.008,h)
    for j in range(1,5):
        v=z+h*(j/5)
        rect(lead,x,y-.071,v,width,.043,.04)
    if detail:
        small=width*.29
        wheel(g,x,y-.107,z+h*.566,small,m,sill,lead,gold,pa,False)
