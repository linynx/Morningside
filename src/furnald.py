"""Furnald Hall seen from its sunken court. Dimensions in metres.
The 2014 footprint includes the glazed lobby. The upper court is recessed.
References, retained uncertainties and photo IDs in output/south/README.md.
"""
from math import pi,sin,cos,tau
from random import Random
import numpy as np
from shapely.geometry import Polygon
import geom
from architecture import edges
from landmarks import Frame, STONE, ASH, LIGHT, GILT, DARK, SHADE, BRONZE, _text
from residence_garden import _arch,_lantern,_mould, PEARL,SHELL,IRON,GLAZE
from east_residences import wall,band,light,eaves,facing,outline
from campus_roofs import _hip,_dormer
from stonework import _capture

NAME='Furnald Hall'
ZS=[-3.85,-.448,2.622,5.926,8.925,11.949,15.016,18.049,21.083,24.124,27.023,30.62]
UP=[(-117.485,-42.874),(-117.718,-84.327),(-98.741,-84.434),(-98.676,-72.785),
    (-105.747,-72.748),(-105.649,-54.501),(-98.396,-54.542),(-98.64,-42.901)]
def cap(f):
    # Lettering, anthemion, end scrolls and the projecting limestone frieze.
    for z,w,h,d,m in [(5.79,11.22,.21,.35,SHADE),(5.934,11.43,.078,.56,LIGHT),(6.001,11.38,.055,.55,STONE),
                     (6.241,3.69,.47,.32,STONE),(6.489,3.74,.053,.38,SHELL),(6.538,3.78,.054,.43,LIGHT)]:
        f.b(m,0,-.486,z,w,d,h)
    _text(f,'FURNALD',0,-.655,6.229,2.336,.292,ASH)
    for s in (-1,1):
        _mould(f,s*1.54,6.21,.107,.061,-.666,SHADE,14,False)
        for j in range(6):
            t=j*pi/3
            f.sphere(PEARL,s*1.54+.06*cos(t),-.685,6.21+.06*sin(t),.037,.027,.035,6)
        for i in range(9):
            f.b(STONE,s*(1.843+i*.054),-.446,6.03+.213*(1-i/9)**2,.061,.353,.039+.415*(1-i/9)**2)
    for i in range(-5,6):
        t=i*.252
        f.r(SHADE,(0,-.537,6.538),(.417*sin(t),-.538,6.562+.315*cos(t)),.056,7)
        f.sphere(PEARL,.417*sin(t),-.54,6.562+.315*cos(t),.06,.066,.061,6)
def entry(f):
    # Two traceried lights. The middle pair of leaves, fanlight and sidelights are dark.
    for i in (-1,0,1):
        x=3.318*i;h=3.538;r=1.036
        m=IRON if i==0 else PEARL
        _arch(f,x,h,r,.07 if not i else .586,not i)
        f.panel(GLAZE,x,-.401,h/2,2.09,h)
        for j in range(22):
            def q(k):return (x+r*cos(pi*k/22),-.439,h+r*sin(pi*k/22))
            f.t(GLAZE,(x,-.439,h),q(j),q(j+1))
        for u in [-.88,-.452,0,.452,.88]:
            top=h+max(0,r*r-u*u)**.5
            f.b(m,x+u,-.519,(h+top)*.5,.062,.13,top-h)
        for z in (2.42,2.65,3.12,3.545):f.b(m,x,-.528,z,2.054,.165,.096 if i else .124)
        for u in (-.949,-.509,0,.509,.949):f.b(m,x+u,-.515,1.751,.093,.168,3.448)
        if i:
            f.b(STONE,x,-.482,.298,2.118,.32,.58)
            f.b(PEARL,x,-.552,.597,2.251,.309,.105)
            # Real diamond lattice set behind the timber mullions.
            for sign in [-1,1]:
                for j in range(-7,9):
                    a=j*.257
                    l=max(-.997,.664-a-1.547);b=min(.997,2.408-a-1.547)
                    if b-l>.07:f.r(SHELL,(x+l*sign,-.473,l+a+1.547),(x+b*sign,-.473,b+a+1.547),.012,4)
        else:
            for side in (-1,1):
                f.b(IRON,.50*side,-.57,.337,.963,.236,.646)
                f.b(IRON,.50*side,-.57,2.21,.963,.214,.296)
                f.panel('Glass1',.5*side,-.627,1.339,.708,1.259)
                for z in (.819,1.32):f.r(GILT,(side*.137,-.69,z),(side*.137,-.831,z),.023)
                f.r(GILT,(side*.137,-.831,.816),(side*.137,-.831,1.33),.024)
    for j in (-1.5,-.5,.5,1.5):
        x=j*3.318
        f.b(STONE,x,-.339,2.863,.54,.317,5.734)
        _lantern(f.wall(x,-.318,0),0,2.47)
        for r,t,d,m in [(.25,.049,-.518,LIGHT),(.174,.076,-.492,SHADE)]:_mould(f,x,4.43,r,t,d,m,26,False)
    _text(f,'FURNALD',-5.21,-.526,1.27,.638,.096,BRONZE)
    cap(f)
    f.b('Granite',0,-1.284,-.414,3.31,1.692,.824,True)
    for i in range(4):
        h=-.605+(i+1)*.153
        f.b('CutStone',0,-3.437+i*.381,h-.293,6.178-i*.77,.397,.586,True)
        f.b(LIGHT,0,-3.447+i*.381,h-.018,6.248-i*.77,.413,.048)
    for s in (-1,1):
        x=1.174*s
        for y,h in [(-3.54,-.441),(-2.109,.006),(-1.017,.012)]:
            f.r(IRON,(x,y,h),(x,y,h+.934),.028)
            f.cylinder(IRON,x,y,h,.067,.052,.09,10)
        for up in (.934,.488):
            f.r(IRON,(x,-3.75,up-.494),(x,-2.109,up+.006),.035)
            f.r(IRON,(x,-2.109,up+.006),(x,-1.017,up+.006),.035)
    # Ramp rises from the south; both rails terminate at the upper landing.
    for j in range(11):
        l=-8.42+j*.616;a=-.618+j*.0564
        for y in [-2.01,-.579]:
            if j%2==0:f.r(IRON,(l,y,a),(l,y,a+.878),.024)
            f.r(IRON,(l,y,a+.878),(l+.616,y,a+.934),.027)
        f.q(STONE,(l,-2.067,a),(l+.617,-2.067,a+.0564),(l+.617,-.51,a+.0564),(l,-.51,a),True)
        f.q(ASH,(l,-2.067,-.79),(l+.617,-2.067,-.79),(l+.617,-2.067,a+.0564),(l,-2.067,a))
def walls(b,p,rng):
    for e in edges(p):
        f=Frame(e.x,e.y,0,e.a)
        w=e.w
        door=e.s>.99 and -65<e.y<-60
        wall(e,'Limestone',-4.03,ZS[3],(0,ZS[1]) if door else None)
        if w<1.4:continue
        if door:
            b['door']=[round(c,3) for c in e.xyz(0,0,ZS[1])]
            entry(f.wall(0,0,ZS[1]))
        rows=[]
        for k in (1,2):
            a,cap=ZS[k]+.742,ZS[k+1]-.83
            if not door:
                n=max(1,round((w-.95)/2.788))
                us=[(i-(n-1)*.5)*(w-.67)/n for i in range(n)]
            else:us=[-7.113,7.113]
            for u in us:
                light(f,u,1.048,a,cap,rng,False,True)
                if k==1:
                    for h in (a+.08,cap-.08):f.b(IRON,u,-.452,h,1.151,.062,.037)
                    for j in range(-4,5):f.r(IRON,(u+j*.123,-.457,a),(u+j*.123,-.457,cap),.013,5)
            row=[(u,.524) for u in us]
            if door:row.append((0.,5.33))
            rows.append((a-.08,cap+.08,row))
        if not door:facing(f,w,rows,-2.954,5.564)
        else:
            for s in (-1,1):f.b(STONE,s*5.868,-.244,2.697,.634,.221,5.816)
        band(f,w,5.641,.524)
        if not door:band(f,w,2.513,.325)
        f.b('Granite',0,-.215,-1.956,w,.235,1.827)
def upper(p,rng):
    for e in edges(p):
        f=Frame(e.x,e.y,0,e.a)
        w=e.w
        wall(e,'BrickRed',ZS[3],ZS[-2])
        center=e.s>.98 and w>17
        for k in range(3,10):
            pale=k==9
            a=ZS[k]+(.499 if pale else .678);top=ZS[k+1]-(.834 if pale else .61)
            n=7 if center else max(2,round((w-1.17)/2.689))
            span=max(.3,w-2.868)
            grid=np.linspace(-span/2,span/2,n)
            if center and not pale:grid=np.array([-7.263,-4.205,-2.052,0.,2.052,4.205,7.263])
            ww=.927 if pale else 1.089
            if pale:facing(f,w,[(a-.078,top+.077,[(u,ww/2) for u in grid])],ZS[k]+.008,26.765)
            for x in grid:light(f,float(x),ww,a,top,rng,False,pale,e.s<-.98)
        for s in (-1,1):
            x=s*(w/2-.248)
            f.b(STONE,x,-.181,15.026,.566,.205,18.205)
            f.panel(LIGHT,x,-.296,15.026,.394,18.205)
        for z in [8.85,17.931,20.972,24.067]:band(f,w,z,.416 if z>20 else .332)
        eaves(f,w,26.992)


def roof(rng):
    # Shallow U-shaped copper roof, raised spine and separate cross-hips.
    base=27.061
    body=Frame(-111.71,-63.434,base,pi/2-.0055)
    _hip(body,20.986,6.24,2.752,3,rng,1.922,4.35)
    for j in range(-5,6):_dormer(body.wall(0,6.241,0,pi),j*3.12,1.16,.625,1.217)
    for j in range(-2,3):_dormer(body.wall(0,-6.241,0),j*2.782,1.15,.62,1.088)
    for y in (-78.302,-48.62):
        arm=Frame(-108.078,y,base,-.0055)
        _hip(arm,9.685,6.203,2.799,3,rng,1.618,4.32)
        for j in (-1,1):_dormer(arm.wall(9.685,0,0,pi/2),j*1.737,1.109,.628,1.12)
        if y< -60:
            for i in range(-2,3):_dormer(arm.wall(0,-6.203,0),i*2.681,1.172,.621,1.104)
        arm.b('Metal',.71,.124,3.05,4.414,2.42,.723)
        arm.b('Roof',.71,.124,3.429,4.557,2.535,.075)
        for i in (-1,1):
            arm.cylinder('Steel',.71+i*1.188,.125,3.403,.661,.66,.098,16)
            arm.cylinder('Metal',.71+i*1.188,.125,3.503,.54,.54,.027,16)
    for j in range(-4,5):
        body.b('Steel',j*3.6,-.089,3.159,3.58,2.162,.795)
        body.b('Roof',j*3.6,-.089,3.592,3.579,2.235,.072)
        for i in range(8):body.b('Grey',j*3.6,-1.189,2.879+i*.079,3.3,.037,.035)

def cycle(f,colour,rng):
    # Each bike, wheels and fork use a local leaned plane. Spokes cross
    # the hub at alternating offsets, the front rim turns with the bars.
    r=rng.uniform(.321,.358)
    lean=rng.uniform(-.142,.147)
    twist=rng.uniform(-.31,.42)
    def point(x,z,j=0,y=0):
        return (x+(cos(j)-1)*(x-.54)-sin(j)*y,z*lean+y*cos(j)+(x-.54)*sin(j),z)
    for xx,j in [(-.52,0),(.54,twist)]:
        def rim(t,d=r):return point(xx+d*cos(t),r+d*sin(t),j)
        for i in range(26):
            a=i*tau/26;b=(i+1)*tau/26
            f.r('Black',rim(a),rim(b),.024,5)
            f.r('Steel',rim(a,r-.027),rim(b,r-.027),.009,4)
            f.r('Metal',point(xx,r,j,(-1)**i*.027),rim(a,r-.029),.0035,3)
        f.r('Steel',point(xx,r,j,-.068),point(xx,r,j,.068),.027,6)
    for a,b in [((-.52,r),(-.156,.75)),((-.156,.75),(-.052,.302)),((-.052,.302),(.388,.66)),((-.052,.302),(-.52,r)),((-.156,.75),(.34,.76)),((.537,r),(.31,.86))]:
        f.r(colour,point(*a),point(*b),.018,7)
    f.r('Steel',point(-.15,.725),point(-.206,.903),.015)
    f.r('Steel',point(.319,.839),point(.392,1.02),.018)
    f.r('Steel',point(.392,1.02,twist,-.253),point(.392,1.02,twist,.253),.014)
    for sign in (-1,1):
        f.r('Black',point(.392,1.02,twist,sign*.182),point(.392,1.02,twist,sign*.283),.022)
        f.r('Metal',point(-.05,.30,0,.06*sign),point(-.05,.30+.147*sign,0,.074*sign),.012)
        f.b('Black',*point(-.05,.30+.147*sign,0,.128*sign),.069,.118,.032)
    f.sphere('Black',*point(-.20,.919),.131,.073,.038,8)
    f.sphere('Steel',*point(-.05,.30),.087,.036,.087,8)
def racks():
    # Furnald has bicycle stands on either side of the three arched bays.
    from south_grade import delta
    rng=Random(8851)
    for i in range(7):
        x,y=-96.425,-58.316+i*1.422
        z=float(delta(x,y))+.043
        f=Frame(x,y,z,rng.uniform(-.125,.125))
        for s in (-1,1):f.r(IRON,(s*.271,0,-.057),(s*.271,0,.537),.031,7,True)
        for j in range(10):
            def p(k):return (.271*cos(pi*k/10),0,.537+.271*sin(pi*k/10))
            f.r(IRON,p(j),p(j+1),.031,7,True)
        if i not in (1,4):cycle(f.wall(.092,-.207,0,rng.uniform(-.27,.27)),['BrickRed','Band','Steel','Dark steel','Steel','Brass','Copper'][i],rng)
    for x,y in [(-96.31,-69.1)]:
        f=Frame(x,y,float(delta(x,y))+.014,pi/2)
        f.b('Granite',0,0,.402,2.046,.575,.159,True)
        for u in (-.57,.57):f.b(STONE,u,0,.19,.271,.429,.38,True)

def refine(scene):
    import shapely
    from east_residences import floorplates,interiors
    b=next(b for b in scene['buildings'] if b['name']==NAME)
    p=Polygon(b['polygon']);top=Polygon(UP)
    loft=top.buffer(-3.664,join_style=2)
    plans=[p]*3+[top]*7+[loft]
    old=b['z'];b['z']=ZS.copy()
    b['ground']=ZS[1]
    assert len(b['levels'])==len(plans) and loft.is_valid and loft.geom_type=='Polygon'
    b['level_polygons']=[outline(q) for q in plans]
    keep=[]
    for m in scene['meshes']:
        name,_,part=m['name'].partition(' • ')
        if name==NAME:
            if not part.startswith('Level '):continue
            i=b['levels'].index(part[6:])
            if not interiors(m,i,old,b,plans):continue
        keep.append(m)
    with _capture() as pieces:
        floorplates(b,plans)
        rng=Random(614968)
        geom.group(NAME+' • Facade')
        walls(b,p,rng);upper(top,rng)
        geom.group(NAME+' • Roof')
        roof(rng)
        geom.group('South • Bicycle stands')
        racks()
    for spot in scene['spawns']:
        if spot.get('building')!=NAME:continue
        i=b['levels'].index(spot['level'])
        spot['z']=ZS[i]
        if not shapely.contains_xy(plans[i],spot['x'],spot['y']):
            s=plans[i].representative_point()
            spot.update(x=round(s.x,3),y=round(s.y,3))
    for m in pieces.values():assert m['material'] in scene['materials'],m['material']
    scene['meshes']=keep+[m for m in pieces.values() if m['indices']]
    return scene
