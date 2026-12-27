"""BWV 578 console, in metres. +X to treble, +Y away from the player, Z up."""
from math import cos, sin, tau
from pathlib import Path

# Color values are sRGB. The Blender material builder converts them to linear.
PALETTE = {
    'Walnut': ('673921', .38, 0), 'Panel': ('834c2c', .40, 0),
    'Edge': ('3c2119', .33, 0), 'Inlay': ('241b19', .45, 0),
    'Brass': ('c6954e', .29, .71), 'Ivory': ('fff4d9', .30, 0),
    'Ebony': ('201e21', .27, 0), 'Felt': ('882330', .85, 0),
    'Oak': ('bf8951', .46, 0), 'PedalDark': ('442e23', .36, 0),
}

def color(mat):
    return tuple(v/255 for v in bytes.fromhex(PALETTE[mat][0]))

def solid(poly, z0, z1):
    """Extrude a counterclockwise polygon."""
    n = len(poly)
    vs = [(x,y,z) for z in (z0,z1) for x,y in poly]
    fs = [tuple(reversed(range(n))), tuple(range(n,2*n))]
    for i in range(n):
        j = (i+1) % n
        fs.append((i,j,j+n,i+n))
    return vs,fs

def model():
    parts = []
    def add(group,name,mat,mesh,r=.001,pivot=None,note=None):
        vs,fs = mesh
        if pivot is None:
            pivot = tuple((min(axis)+max(axis))*.5 for axis in zip(*vs))
        parts.append((group,name,mat,vs,fs,r,pivot,note))

    def box(name,mat,x0,x1,y0,y1,z0,z1,r=.002,group='Cabinet'):
        assert x0<x1 and y0<y1 and z0<z1, name
        add(group,name,mat,solid([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z0,z1),r)

    def knob(name,mat,x,y,z,radius,length,edge):
        # Rotate the axis towards the performer so the round caps face forward.
        disk = [(radius*cos(tau*i/40),radius*sin(tau*i/40)) for i in range(40)]
        vs,fs = solid(disk,0,length)
        add('Stops',name,mat,([(x+a,y-c,z+b) for a,b,c in vs],fs),edge)

    box('Rear','Walnut',-.667,.667,.225,.301,.016,1.09,.005)
    box('Toe_board','Edge',-.625,.625,.176,.225,.012,.34,.003)
    box('Top_rail','Walnut',-.68,.68,.147,.312,1.085,1.12,.006)
    box('Top_bead','Brass',-.665,.665,.144,.148,1.092,1.095,.0007)
    box('Desk','Panel',-.453,.453,.19,.225,.897,1.085,.004)
    box('Desk_shadow','Edge',-.435,.435,.181,.19,.928,1.066)
    box('Desk_panel','Walnut',-.424,.424,.174,.181,.939,1.055)
    box('Desk_trim','Brass',-.405,.405,.172,.174,.951,.953,.0004)
    box('Music_lip','Edge',-.44,.44,.122,.194,.908,.926)
    box('Console_base','Walnut',-.67,.67,-.117,.231,.712,.746,.005)
    box('Base_bead','Brass',-.66,.66,-.119,-.116,.727,.73,.0005)
    for side,sign in [('L',-1),('R',1)]:
        def sidebox(name,mat,u,v,a,b,c,d,r=.002):
            x0,x1 = sorted((sign*u,sign*v))
            box(side+'_'+name,mat,x0,x1,a,b,c,d,r)
        sidebox('Support','Walnut',.618,.665,-.082,.238,.018,.713,.005)
        sidebox('Support_panel','Panel',.665,.671,-.047,.202,.066,.66,.002)
        sidebox('Foot','Edge',.613,.676,-.138,.277,.0,.045,.004)
        sidebox('Jamb','Walnut',.45,.667,-.014,.228,.745,1.087,.005)
        sidebox('Jamb_panel','Inlay',.466,.651,-.025,-.013,.768,1.065,.003)
        sidebox('Jamb_band','Brass',.47,.647,-.027,-.025,1.049,1.052,.0006)
        sidebox('Cheek_I','Panel',.426,.452,-.114,.19,.744,.819,.003)
        sidebox('Cheek_II','Panel',.426,.452,.007,.19,.818,.89,.003)
        for col in range(3):
            for row in range(5):
                x = sign*(.501+.0575*col)
                z = .798 + row*.0535 + (col%2)*.009
                tag = f'{side}_Stop_{row*3+col+1:02}'
                knob(tag+'_Ring','Brass',x,-.025,z,.020,.005,.0007)
                knob(tag+'_Core','Ebony',x,-.030,z,.011,.024,.001)
                knob(tag+'_Grip','Ebony',x,-.054,z,.019,.020,.002)
                knob(tag+'_Cap','Ivory',x,-.074,z,.015,.003,.0007)

    # The white keys are notched around the rear black keys. No overlapping boxes.
    def keyboard(group,first,count,width,front,back,top,depth,bwidth,blength,rise,gap,white,black):
        notes = list(range(first,first+count))
        naturals = [n for n in notes if n%12 in (0,2,4,5,7,9,11)]
        step = width/len(naturals)
        boundary = [-width/2+step*i for i in range(len(naturals)+1)]
        ycut = back-blength-gap
        for i,n in enumerate(naturals):
            a,b = boundary[i]+gap/2,boundary[i+1]-gap/2
            left = i>0 and naturals[i-1]+2==n
            right = i+1<len(naturals) and naturals[i+1]==n+2
            aa = boundary[i]+bwidth/2+gap if left else a
            bb = boundary[i+1]-bwidth/2-gap if right else b
            assert aa < bb
            poly = [(a,front),(b,front)]
            if right:
                poly.extend([(b,ycut),(bb,ycut)])
            poly.extend([(bb,back),(aa,back)])
            if left:
                poly.extend([(aa,ycut),(a,ycut)])
            bevel = .0019 if group=='Pedal' else .00052
            add(group,f'{group}_{n:03}',white,solid(poly,top-depth,top),bevel,
                ((a+b)/2,back,top-depth/2),n)
            if right:
                x = boundary[i+1]
                lo,hi = x-bwidth/2,x+bwidth/2
                tip = back-blength
                poly = [(lo,tip),(hi,tip),(hi,back),(lo,back)]
                add(group,f'{group}_{n+1:03}',black,solid(poly,top-depth,top+rise),
                    bevel*1.2,(x,back,top-depth/2),n+1)

    for group,y,z in [('Manual_I',-.108,.8),('Manual_II',.011,.87)]:
        box(group+'_Bed','Inlay',-.426,.426,y-.003,y+.164,z-.054,z-.033,.002)
        box(group+'_Fascia','Edge',-.426,.426,y-.006,y+.002,z-.053,z-.032,.002)
        box(group+'_Trim','Brass',-.422,.422,y-.0075,y-.006,z-.047,z-.045,.00035)
        box(group+'_Felt','Felt',-.425,.425,y+.146,y+.153,z-.015,z+.013,.0008)
        keyboard(group,36,61,.847,y,y+.145,z,.019,.013,.093,.012,.00085,'Ivory','Ebony')
    # Parallel, straight 30-note pedalboard, C2 through F4.
    box('Pedal_underlay','Inlay',-.611,.611,-.546,.16,.014,.035)
    box('Pedal_front','Walnut',-.611,.611,-.568,-.535,.0,.066,.004)
    box('Pedal_back','Walnut',-.614,.614,.129,.176,.0,.119,.005)
    for sign in (-1,1):
        a,b = sorted([sign*.588,sign*.614])
        box(f'Pedal_edge_{sign}','Panel',a,b,-.568,.16,.0,.081,.005)
    keyboard('Pedal',36,30,1.162,-.533,.126,.082,.028,.039,.282,.046,.006,'Oak','PedalDark')
    assert len(set(p[1] for p in parts))==len(parts)
    return parts

def write_obj(folder):
    folder = Path(folder)
    with (folder/'BWV578_console.mtl').open('w',encoding='ascii') as out:
        for k in PALETTE:
            out.write(f'newmtl {k}\nKd %.6f %.6f %.6f\n\n'%color(k))
    with (folder/'BWV578_console.obj').open('w',encoding='ascii') as out:
        out.write('# metres, Z up\nmtllib BWV578_console.mtl\n')
        offset = 1
        for group,name,mat,vs,fs,*_ in model():
            out.write(f'o {name}\nusemtl {mat}\n')
            for v in vs:
                out.write('v %.7f %.7f %.7f\n'%v)
            for f in fs:
                out.write('f '+' '.join(str(offset+i) for i in f)+'\n')
            offset += len(vs)

if __name__=='__main__':
    import sys
    write_obj(sys.argv[1])
