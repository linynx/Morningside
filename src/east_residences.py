"""South quadrangle residences: datum shared with college_grade and the NYC survey.

Apply once after residence_garden. The old Hartley upper mass filled two open
spaces. The lower building polygons remain the exterior navigation limits.
See output/east-residences/README.md for sources, uncertainties and validation.
"""
from math import pi, sin, cos
from random import Random
import numpy as np
import shapely
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient

import geom
from architecture import edges
from campus_roofs import _hip, _stack, _dormer
from landmarks import Frame, STONE, LIGHT, ASH, SHADE, BRONZE, GILT, DARK, _text
from residence_garden import _pavilion, _lantern, _mould, _arch, PEARL, IRON, HONEY, SHELL
from stonework import _capture

HART='Hartley Hall'
WALL='Wallach Hall'
JAY='John Jay Hall'
HALLS=(HART,WALL,JAY)
ANGLE=-.002986
# Frame datum NAVD88 - 40.5 m. First storey heights follow the exterior,
# intermediate boundaries are estimated between traceable string courses.
DORM_Z=(-3.75,-.422,2.466,5.825,8.899,11.965,15.016,18.056,21.103,24.149,26.846,30.615)
JAY_Z=(-3.75,-.922,2.647,6.361,9.058,11.811,14.569,17.321,20.068,22.821,25.576,28.334,31.082,33.906,37.262,40.415,44.75)
# Upper terrace outlines from DA13, adjusted at the inner eaves with LiDAR. The tower of John Jay is
# inset at the north cornice. Its 2017 flight lines put the roof centre
# about 1 m south of the 2014 single-height polygon in this local frame.
UPPER={
 HART:[(98.584,-42.339),(98.546,-54.934),(105.814,-54.956),(105.76,-73.43),
       (98.491,-73.408),(98.457,-84.822),(117.409,-84.879),(117.535,-42.395)],
 WALL:[(98.43,-93.553),(98.395,-105.396),(105.715,-105.418),(105.661,-123.735),
       (98.341,-123.713),(98.307,-135.032),(117.258,-135.089),(117.382,-93.61)],
 JAY:[(55.098,-143.382),(55.05,-158.706),(65.347,-158.733),(65.363,-154.489),
      (105.473,-154.609),(105.453,-158.852),(117.187,-158.892),(117.233,-143.568)]
}
DOORS={HART:-62.99,WALL:-112.76,JAY:85.60}


def outline(p):
    return [[round(x,3),round(y,3)] for x,y in orient(p).exterior.coords[:-1]]


def plan(b):
    p=Polygon(b['polygon'])
    name=b['name']
    top=Polygon(UPPER[name])
    loft=top.buffer(-3.21 if name==JAY else -3.76,join_style=2)
    assert loft.geom_type=='Polygon' and loft.is_valid
    levels=[p]*3+[top]*(len(b['levels'])-4)+[Polygon(outline(loft))]
    b['level_polygons']=[outline(k) for k in levels]
    b['z']=list(JAY_Z if name==JAY else DORM_Z)
    if 'ground' in b:b['ground']=b['z'][1]
    b['survey_datum_m']=40.5
    return levels


def frame(e):
    return Frame(e.x,e.y,0,e.a)


def wall(e,m,base,cap,portal=None):
    """Preserve the wall primitive recognised by the dynamic aperture pass."""
    def part(a,b,lo,hi):
        if b-a>.016 and hi>lo:e.block(m,(a+b)/2,0,(hi+lo)/2,b-a,.32,hi-lo,True)
    if portal is None:part(-e.w/2,e.w/2,base,cap)
    else:
        u,z=portal
        part(-e.w/2,u-1.545,base,cap)
        part(u+1.545,e.w/2,base,cap)
        part(u-1.545,u+1.545,base,z)
        part(u-1.545,u+1.545,z+3.14,cap)


def sill(f,x,w,z):
    f.b(SHADE,x,-.252,z-.095,w+.235,.223,.086)
    f.b(PEARL,x,-.306,z-.045,w+.294,.249,.082)


def light(f,x,w,a,b,rng,hood=False,pale=False,air=False):
    """Double hung sash with a stone stool. The in-game glass shader removes
    the matching ink backing while a block is in its windowed LOD."""
    h=b-a
    z=(a+b)*.5
    d=.295 if pale else .242
    f.panel('Ink',x,-.175,z,w+.135,h+.135)
    f.panel(rng.choice(('Glass0','Glass1','Glass1','Glass2','Glass3','Glass4')),x,-.185,z,w,h)
    for side in [-1,1]:
        f.b(STONE if pale else PEARL,x+side*(w*.5+.014),-d,z,.081,.165,h+.075)
    f.panel(PEARL,x,-d-.089,z+.025*h,w,.048)
    f.panel(PEARL,x,-d-.089,b-.018,w,.062)
    sill(f,x,w,a)
    if hood:
        f.b(STONE,x,-.244,b+.068,w+.165,.178,.127)
        f.b(LIGHT,x,-.291,b+.155,w+.352,.242,.067)
    elif not pale:
        f.panel(ASH,x,-.197,b+.056,w+.186,.09)
    if air and rng.random()<.418:
        # Permanent metal housings with a narrow louvred grille.
        u=x+.316*w
        f.b('Grey',u,-.392,a+.206,.251*w,.451,.389)
        f.panel(IRON,u,-.621,a+.206,.217*w,.294)
        for k in range(5):f.panel('Steel',u,-.634,a+.103+k*.05,.195*w,.021)


def winglights(f,x,w,a,b,rng):
    """Low arched heads in the top order of John Jay."""
    light(f,x,w,a,b,rng)
    for j in range(10):
        def pt(i,r,d):
            return (x+r*cos(i*pi/10),-d,b+r*sin(i*pi/10))
        f.t('Glass2',(x,-.191,b),pt(j,w*.5,.191),pt(j+1,w*.5,.191))
        f.q(PEARL,pt(j,w*.5,.287),pt(j,w*.5+.109,.287),
            pt(j+1,w*.5+.109,.287),pt(j+1,w*.5,.287))
    f.b(LIGHT,x,-.211,b+w*.5+.061,.17,.164,.195)


def band(f,w,z,d=.385):
    f.b(SHADE,0,-d*.5,z-.086,w+d,d,.129)
    f.b(STONE,0,-d*.536,z+.006,w+d+.063,d+.085,.087)
    f.b(PEARL,0,-d*.588,z+.082,w+d+.146,d+.135,.068)


def eaves(f,w,z,projection=1):
    for dz,d,h,m in [(-.496,.348,.146,ASH),(-.327,.505,.182,STONE),
                      (-.246,.617,.109,LIGHT),(-.154,.78,.09,SHADE),
                      (-.054,.927,.143,'Verdigris2'),(.027,.972,.054,'Copper')]:
        d*=projection
        f.b(m,0,-.5*d,z+dz,w+d*1.68,d,h)
    n=round(w/.502)
    for i in range(n):
        x=(i+.5)*w/n-w*.5
        f.b(STONE,x,-.513*projection,z-.34,.174,.295*projection,.146)
        if i%2==0:
            f.b('Verdigris2',x,-.831*projection,z+.118,.24,.101,.187)
            f.q('Verdigris4',(x-.135,-.916*projection,z+.198),(x,-.914*projection,z+.11),
                (x+.135,-.916*projection,z+.198),(x,-.914*projection,z+.333))
    f.b('Verdigris3',0,-.832*projection,z+.177,w+1.636,.106,.054)


def facing(f,w,rows,lo,hi):
    """Cladding cut at every sash. Pale courses remain solid at the corners."""
    for a,b,holes in rows:
        left=-w/2
        for x,half in sorted(holes):
            x0,x1=x-half-.073,x+half+.073
            if x0>left:f.b('Ivory',(left+x0)*.5,-.206,(a+b)*.5,x0-left,.11,b-a)
            left=x1
        if w/2>left:f.b('Ivory',(left+w/2)*.5,-.206,(a+b)*.5,w/2-left,.11,b-a)
    prev=lo
    for a,b,_ in sorted(rows)+[(hi,hi,())]:
        if a>prev:
            f.b('Ivory',0,-.206,(a+prev)*.5,w,.11,a-prev)
            if a-prev>.535:f.panel(SHELL,0,-.266,(a+prev)*.5,w,.014)
        prev=b


def steps(f,z,jay=False):
    if jay:
        f.b(ASH,0,-.498,z-.196,3.62,1.056,.392,True)
        f.b(PEARL,0,-1.044,z-.038,3.667,.116,.076)
        return
    for j,d in enumerate((2.396,2.048,1.699,1.351)):
        top=z-(3-j)*.154
        f.b(STONE,0,-.5*d,top-.138,3.83,d,.276,True)
        f.b(LIGHT,0,-d-.018,top-.032,3.856,.072,.062)
        f.panel(SHADE,0,-d-.008,top-.089,3.839,.031)
    for side in (-1,1):
        x=side*1.86
        for depth,top in [(1.23,z),(2.317,z-.462)]:
            f.r(IRON,(x,-depth,top),(x,-depth,top+.866),.024,6)
            f.cylinder(BRONZE,x,-depth,top+.028,.072,.046,.056,8)
        f.r(IRON,(x,-.526,z+.866),(x,-1.23,z+.866),.026,7)
        f.r(IRON,(x,-1.23,z+.866),(x,-2.317,z+.404),.026,7)


def rustication(f,w,a,b,holes):
    """Stone spandrels in the dado, horizontally jointed below the windows."""
    pieces=[(-w/2,w/2)]
    for center,half in sorted(holes):
        out=[]
        for x,y in pieces:
            if center-half>x:out.append((x,min(y,center-half)))
            if center+half<y:out.append((max(x,center+half),y))
        pieces=out
    n=max(1,round((b-a)/.518))
    for x,y in pieces:
        if y-x<.02:continue
        f.b(STONE,(x+y)/2,-.219,(a+b)*.5,y-x,.125,b-a)
        for i in range(1,n):f.panel(SHELL,(x+y)/2,-.287,a+(b-a)*i/n,y-x,.015)


def set_door(b,e):
    u=(DOORS[b['name']]-e.x)/e.c if b['name']==JAY else (DOORS[b['name']]-e.y)/e.s
    b['door']=[round(t,3) for t in e.xyz(u,0,b['z'][1])]
    return u


def loggia(f):
    """The low, open-topped link to Wallach terminates at the south wing."""
    for j in (-1,0,1):
        x=j*2.49
        _arch(f,x,2.906,.748,-.485,True)
        f.panel('Glass1',x,-.382,1.33,1.495,3.164)
        for k in range(12):
            def p(i):return (x+.747*cos(i*pi/12),-.383,2.906+.747*sin(i*pi/12))
            f.t('Glass1',(x,-.383,2.906),p(k),p(k+1))
        for q in range(-4,5):f.panel(IRON,x+q*.15,-.426,1.38,.037,3.173)
        for z in [.687,2.764,2.909]:f.b(BRONZE,x,-.436,z,1.525,.133,.077)
        f.b(SHADE,x,-.35,-.506,1.633,.475,.678)
        _mould(f,x,4.51,.208,.061,-.346,PEARL,16,False)
    for j in (-1,1):_lantern(f.wall(j*3.693,-.27,0),0,2.441)
    band(f,7.61,5.481,.652)


def sidewalk(f,x):
    # Hold a reveal above the higher of the two outside sill corners,
    # including the varying grade on the Amsterdam return.
    import south_grade
    coords=np.array([f.p(x+q,-.317,0) for q in (-.817,.817)])
    return round(float(south_grade.design(*coords[:,:2].T).max()),3)


def dorm_base(b,p,rng):
    hart=b['name']==HART
    z=b['z'][1]
    for e in edges(p):
        f=frame(e)
        campus=e.s<-.99
        link=e.c<-.99 and not hart or e.c>.99
        if campus:
            u=set_door(b,e)
            wall(e,'Ivory',-3.943,5.825,(u,z))
            entries=[]
            # The painted masonry stops at the low connecting arcade.
            left=-e.w/2
            right=e.w/2-(7.89 if hart else 0)
            for a,c in [(left+.43,u-5.17),(u+5.17,right-.43)]:
                for x in np.linspace(a+1.594,c-1.589,5):entries.append(float(x))
            for k,(a,c,width) in enumerate(((.071,1.522,1.124),(2.998,4.592,1.101))):
                for x in entries:light(f,x,width,a,c,rng,False,True)
            for lo,hi in ((-2.871,-.051),(1.703,2.836),(4.717,5.618)):
                rustication(f,e.w,lo,hi,[(u,5.01)]+([(right+3.94,3.94)] if hart else []))
            facade=f.wall(u,0,z)
            _pavilion(facade,hart)
            if hart:
                for side in (-1,1):
                    x=side*3.36
                    facade.panel('Glass1',x,-.475,2.455,2.011,3.628)
                    for r in [-1,0,1]:facade.panel(PEARL,x+.504*r,-.511,2.451,.061,3.617)
                    for h in [1.885,3.506]:facade.panel(PEARL,x,-.522,h,2.03,.074)
                for x in (-3.36,0,3.36):
                    for i in range(14):
                        def cap(k):return (x+1.04*cos(pi*k/14),-.486,4.293+1.04*sin(pi*k/14))
                        facade.t('Glass0',(x,-.486,4.293),cap(i),cap(i+1))
                loggia(f.wall(right+3.948,0,0))
            steps(facade,0)
            for side in [-1,1]:
                end=(left if side<0 else right)
                f.b('Granite',(end+u+side*1.944)*.5,-.266,-.901,abs(end-u)-1.952,.312,.902)
                f.b(STONE,(end+u+side*1.944)*.5,-.342,-.397,abs(end-u)-1.952,.334,.143)
        else:
            wall(e,'Ivory',-3.943,5.825)
            # Party walls at the two-storey connection have no apertures.
            if link:continue
            count=round((e.w-1.35)/2.814)
            for x in np.linspace(2.082-e.w/2,e.w/2-2.082,count):
                x=float(x)
                grade=sidewalk(f,x)
                if grade< -1.696:light(f,x,.873,max(-1.983,grade+.302),-.502,rng,False,True)
                a=max(.002,grade+.297)
                light(f,x,1.18,a,max(1.682,a+.923),rng,False,True)
                light(f,x,1.196,3.014,4.796,rng,False,True)
            rustication(f,e.w,1.907,2.829,[])
            f.b('Granite',0,-.193,-2.719,e.w,.159,1.029)
        band(f,e.w,5.296,.431)
        band(f,e.w,5.764,.526)
        if campus:
            f.b('Verdigris1',0,-.181,5.959,e.w,.46,.09)
            if hart:
                f.b('Band',e.w*.5-3.948,-.069,6.044,7.93,.266,.417)
                f.b(PEARL,e.w*.5-3.948,-.102,6.303,8.049,.381,.081)


def dorm_upper(b,p,rng):
    z=b['z']
    for e in edges(p):
        f=frame(e)
        w=e.w
        wall(e,'BrickRed',z[3],z[-2])
        court=e.s<-.99
        count=(4 if w<14 else 7) if court else (2 if w<8 else round((w-1.62)/2.826))
        # Each lower wing contains four broad windows. The attic band has
        # its own finer subdivision and pale stone dressings.
        for k in range(3,10):
            pale=k==9
            n=6 if court and w<14 and pale else count
            span=w-(2.906 if court and w<14 else 2.74)
            if w<8:span=w-2.188
            if court and w<14 and n==4:
                centers=[-.437*span,-.118*span,.118*span,.437*span]
            else:centers=np.linspace(-span*.5,span*.5,n)
            width=.881 if pale else 1.12
            a,b0=(z[k]+.698,z[k+1]-.62) if not pale else (z[k]+.457,z[k+1]-.936)
            for x in centers:
                light(f,float(x),width,a,b0,rng,False,pale,e.s>.99)
            if pale:facing(f,w,[(a-.152,b0+.087,[(x,width/2) for x in centers])],z[k]+.099,z[k+1]-.357)
        for side in (-1,1):
            x=side*(w*.5-.219)
            f.b(STONE,x,-.225,14.985,.889,.227,18.269)
            f.panel(PEARL,x,-.353,14.918,.546,18.133)
            for h in (6.11,11.953,18.02,21.036,23.881):
                f.b(SHADE,x,-.311,h,.982,.219,.141)
        band(f,w,8.852,.381)
        band(f,w,17.971,.373)
        band(f,w,21.042,.471)
        band(f,w,24.151,.502)
        eaves(f,w,26.914)


def dorm_roof(b,rng):
    hart=b['name']==HART
    # The straight central ridge and two cross hips form the notched plan.
    center=-64.166 if hart else -114.541
    eave=26.935
    depth=6.49
    body=Frame(111.511,center,eave,pi/2+ANGLE)
    _hip(body,21.877,depth,3.873,3,rng,.176)
    for k in (-1,1):
        wing=Frame(108.02 if hart else 107.866,center+k*15.107,eave,ANGLE)
        _hip(wing,9.685,6.713,3.887,3,rng,.112)
        # Small windows in the long end slopes.
        for i in range(-2,3):
            front=wing.wall(0,k*6.713,0,pi if k==1 else 0)
            _dormer(front,i*2.733,1.212,.571,1.214)
        for j in [-1,1]:
            _dormer(wing.wall(-9.685,0,0,-pi/2),j*2.001,1.341,.574,1.124)
        # Tall stack against each inner hip, with a corbelled coping.
        high=6.058 if k==1 else 5.227
        _stack(wing,0,-k*3.212,high,2.048,2.821)
    for side in [-1,1]:
        face=body.wall(0,side*depth,0,pi if side>0 else 0)
        for i in (range(-2,3) if side==1 else range(-6,7)):
            _dormer(face,2.867*i,1.288,.587,1.149)
    for i in [-1,1]:
        f=body.wall(i*2.809,.617,0)
        f.b('Metal',0,0,3.771,1.171,1.531,1.091)
        f.b('Verdigris2',0,0,4.366,1.347,1.684,.138)
        for v in [-.764,.764]:
            for j in range(4):f.b('Grey',0,v,3.924+j*.079,1.029,.076,.042)


def balustrade(f,w,z):
    # Carved parapet on the terrace above John Jay's dining hall.
    f.b(STONE,0,-.277,z+.121,w,.391,.252)
    n=max(1,round(w/.457))
    for i in range(n):
        x=(i+.5)*w/n-w/2
        if i%8==0:
            f.b(STONE,x,-.304,z+.489,.368,.346,.726)
            f.b(PEARL,x,-.298,z+.911,.498,.437,.163)
        else:
            f.cylinder(STONE,x,-.31,z+.364,.114,.071,.284,6)
            f.cylinder(PEARL,x,-.31,z+.656,.071,.113,.301,6)
            f.b(LIGHT,x,-.307,z+.516,.199,.217,.087)
    f.b(LIGHT,0,-.32,z+.855,w+.091,.325,.117)


def gate_jay(f):
    # A bronze fanlight and two wall lanterns above the double doors.
    _arch(f,0,4.087,1.448,0,True)
    f.panel('Glass2',0,-.341,3.489,2.925,1.149)
    for j in range(18):
        def p(i):return (1.448*cos(pi*i/18),-.345,4.087+1.448*sin(pi*i/18))
        f.t('Glass2',(0,-.343,4.087),p(j),p(j+1))
        if j%3==0:f.r(BRONZE,(0,-.397,4.087),p(j),.031,5)
    for s in (-1,1):
        f.b(STONE,2.284*s,-.24,3.142,.781,.345,6.393)
        f.b(ASH,2.284*s,-.336,.308,.941,.433,.608)
        f.b(PEARL,2.284*s,-.381,.666,.982,.478,.089)
        _lantern(f.wall(2.313*s,-.499,0),0,2.65)
        f.panel(HONEY,1.707*s,-.707,1.517,.238,.373)
    f.b(STONE,0,-.379,6.35,5.108,.362,.495)
    _text(f,'JOHN JAY',0,-.584,6.321,3.733,.292,BRONZE)
    steps(f,0,True)


def jay_base(b,p,rng):
    for e in edges(p):
        f=frame(e)
        w=e.w
        campus=e.c<-.99
        at_gate=campus and e.y>-132
        if at_gate:
            u=set_door(b,e)
            wall(e,'Ivory',-3.943,6.361,(u,b['z'][1]))
            gate_jay(f.wall(u,0,b['z'][1]))
            centers=[u+i for i in (-5.907,-3.744,3.744,5.907)]
        else:
            wall(e,'Ivory',-3.943,6.361)
            if w<5.0:
                rustication(f,w,-2.533,5.718,[])
                band(f,w,5.963)
                balustrade(f,w,6.332)
                continue
            if campus and e.x>96:
                # The eastern wall abuts Wallach except for a narrow return.
                centers=[w*.5-2.153]
            else:
                n=5 if campus else max(3,round((w-1.544)/3.349))
                centers=np.linspace(-w*.5+2.296,w*.5-2.296,n)
        for x in centers:
            x=float(x)
            aw=1.421 if at_gate else 1.894
            # The dining room reads as a single tall opening from the lawn.
            if campus:
                light(f,x,aw,-.292,1.888,rng,False,True)
                light(f,x,aw,2.315,3.546,rng,False,True)
                f.b(STONE,x,-.238,2.096,aw+.224,.216,.343)
                for j in range(12):
                    def p0(k,r,d):return (x+r*cos(k*pi/12),-d,3.546+r*sin(k*pi/12))
                    f.t('Glass1',(x,-.191,3.546),p0(j,aw/2,.191),p0(j+1,aw/2,.191))
                    f.q(PEARL,p0(j,aw*.5,.416),p0(j,aw*.5+.203,.416),
                        p0(j+1,aw*.5+.203,.416),p0(j+1,aw*.5,.416))
                f.b(LIGHT,x,-.356,3.626+aw/2,.23,.168,.218)
                for s in (-1,1):
                    f.b(STONE,x+s*(aw*.5+.106),-.294,1.588,.203,.215,3.879)
                    f.panel(PEARL,x+s*.326,-.398,1.586,.051,3.765)
            else:
                grade=sidewalk(f,x)
                if grade< -1.97:light(f,x,1.411,max(-2.218,grade+.344),-1.016,rng,False,True)
                light(f,x,1.411,max(-.324,grade+.324),1.618,rng,False,True)
                light(f,x,1.411,3.006,4.946,rng,False,True)
        for t in (-.671,5.113,5.94,6.266):band(f,w,t,.38 if t<5.79 else .595)
        if e.c>0 or abs(e.s)>.99:
            f.b('Granite',0,-.197,-2.876,w,.157,.953)
        if campus and e.x<96:balustrade(f,w,6.331)


def rails(f,x,w,z,depth,balcony=True):
    if balcony:f.b(IRON,x,-.5*depth,z-.064,w,depth,.134)
    for h in (.086,.691,.782):f.b(IRON,x,-depth,z+h,w,.041,.046)
    n=max(4,round(w/.156))
    for j in range(n+1):
        f.panel(IRON,x+w*(j/n-.5),-depth,z+.389,.034,.758)
    for sign in (-1,1):
        u=x+w*.5*sign
        f.b(IRON,u,-depth,z+.414,.064,.062,.922)
        if balcony:
            f.b(IRON,u,-depth*.5,z+.782,.056,depth,.052)
            f.r(IRON,(u,-.22,z-.456),(u,-depth,z-.105),.045,5)


def jay_upper(b,p,rng):
    z=b['z']
    for e in edges(p):
        f=frame(e)
        w=e.w
        front=e.c<-.99
        rear=e.c>.99
        broad=w>30
        wall(e,'BrickRed',z[3],z[-2])
        if front:
            # The 2015 north photograph resolves the complete order:
            # 6 end bays, 10 central bays and 6 on the opposite end.
            positions=[(i-10.5)*2.612+(-1.04 if i<6 else 1.04 if i>=16 else 0) for i in range(22)]
        else:
            n=14 if broad else 5 if w>14 else 4 if w>9 else 1
            positions=np.linspace(-w/2+1.512,w/2-1.512,n) if n!=1 else [0]
        for i,x in enumerate(positions):
            x=float(x)
            for j in range(3,14):
                a,end=z[j]+.655,z[j+1]-.641
                air=j>=5
                light(f,x,1.17,a,end,rng,4<=j<=11,False,air)
                if front and j in (6,9) and i in (2,10,18):
                    rails(f,x+1.306,4.571,z[j]+.43,.927)
            winglights(f,x,1.197,z[14]+.561,z[15]-1.282,rng)
            # Recessed brick arcades of the penthouse order.
            for s in [-1,1]:
                f.b(STONE,x+s*.939,-.265,36.914,.19,.227,5.827)
                f.panel(PEARL,x+s*.943,-.384,36.932,.091,5.714)
            _mould(f,x,z[15]-1.475,.852,.194,-.368,STONE,12,True,True)
            f.b(PEARL,x,-.221,z[14]-.077,.578,.18,.207)
            f.b(LIGHT,x,-.279,z[14]+.081,.184,.194,.161)
            for s in [-1,1]:
                f.b('BrickClaret',x+s*.894,-.212,32.4,.367,.15,2.662)
        if front:
            for i in [2,5,8,12,15,18]:
                x=(positions[i]+positions[i+1])/2
                thick=1.332 if i in (5,15) else .779
                f.b(STONE,x,-.224,20.12,thick,.198,27.347)
                for j in range(52):f.panel(SHELL,x,-.334,6.786+.515*j,thick,.022)
                if thick>1:
                    f.b(PEARL,x,-.311,36.781,1.014,.237,5.777)
                    f.b(LIGHT,x,-.364,39.636,1.25,.284,.2)
            for a,bay in ((0,5),(6,15),(16,21)):
                rails(f,(positions[a]+positions[bay])/2,
                      positions[bay]-positions[a]+1.673,33.965,.831,False)
        for s in [-1,1]:
            x=s*(w*.5-.206)
            f.b(STONE,x,-.221,20.162,.863,.181,27.486)
            f.b(PEARL,x,-.267,36.863,.893,.217,5.902)
        for h in (9.058,31.082,33.18,33.76,33.912):band(f,w,h,.389 if h<33 else .806)
        eaves(f,w,40.577,.39 if broad else .714)


def jay_roof(rng):
    eave=40.714
    f=Frame(86.096,-148.629,eave,ANGLE)
    _hip(f,31.396,5.432,4.163,3,rng,.118)
    # A row of 5 / 3 / 2 / 3 / 5 dormers faces the quadrangle.
    groups=[(-8.5,5),(-4,3),(0,2),(4,3),(8.5,5)]
    for side in [-1,1]:
        face=f.wall(0,side*5.432,0,pi if side>0 else 0)
        for center,n in groups:
            for j in range(n):
                x=2.496*(center+j-(n-1)/2)
                if side>0 or abs(x)<18.12:_dormer(face,x,1.452,.784,1.166)
    for sign in (-1,1):
        x=60.612 if sign<0 else 111.567
        end=Frame(x,-151.219,eave,pi/2+ANGLE)
        _hip(end,8.061,5.87,4.085,3,rng,.17)
        for j in range(-1,2):
            _dormer(end.wall(0,-5.87*sign,0,0 if sign>0 else pi),j*2.651,1.283,.72,1.142)
        _stack(end,-.941,1.073,4.919,1.893,1.423)
    _stack(f,-15.608,-2.921,5.418,1.783,1.712)
    _stack(f,15.691,-2.819,5.018,1.454,1.334)


def floorplates(b,plans):
    """The first reduced slab also forms the low roof outside the setback.
    The pitched roof covers an inset attic with a lower flat ceiling."""
    name=b['name']
    z=b['z']
    for i,(level,p) in enumerate(zip(b['levels'],plans)):
        geom.group(name+' • Level '+level)
        slab=plans[i-1] if i else p
        geom.poly('Terrazzo' if i==1 else 'Floor',slab,z[i]-.19,.19,True)
        if i==3:
            geom.group(name+' • Facade')
            geom.poly('Roof',slab.difference(p.buffer(.05)),z[i]+.009,0)
    geom.group(name+' • Roof')
    attic=plans[-1]
    ceiling=z[-2]+(2.298 if name==JAY else 2.085)
    for e in edges(attic):
        wall(e,'Roof',z[-2],ceiling)
    geom.poly('Roof',attic,ceiling,.112,True)
    # Solid soffits over side galleries. No accidental gap along a valley.
    geom.poly('Roof',plans[-2].difference(attic),z[-2]+.004,.016)


def interiors(m,i,old,b,plans):
    """Keep existing common area details within their revised storey,
    excluding portions outside the surveyed upper wing and loft outlines."""
    if m['material'] in ('Floor','Terrazzo') and m['collision']:return False
    v=np.asarray(m['vertices']).reshape(-1,3)
    if i>=3:
        p=plans[i].buffer(.018,join_style=2)
        inside=shapely.contains_xy(p,v[:,0],v[:,1])
        if not inside.all():
            ix=np.asarray(m['indices']).reshape(-1,3)
            ix=ix[inside[ix].all(1)]
            if not len(ix):return False
            mask,inds=np.unique(ix.ravel(),return_inverse=True)
            v=v[mask]
            m['indices']=inds.tolist()
    lo,hi=b['z'][i:i+2]
    if i==len(plans)-1:hi=lo+(2.479 if b['name']==JAY else 2.265)
    a,c=old[i:i+2]
    v[:,2]=lo+(v[:,2]-a)*(hi-lo)/(c-a)
    m['vertices']=v.round(3).ravel().tolist()
    return True


def refine(scene):
    buildings={b['name']:b for b in scene['buildings'] if b['name'] in HALLS}
    previous={name:b['z'][:] for name,b in buildings.items()}
    assert len(buildings)==3
    plans={name:plan(b) for name,b in buildings.items()}
    keep=[]
    for m in scene['meshes']:
        name,_,part=m['name'].partition(' • ')
        if name in buildings:
            b=buildings[name]
            if not part.startswith('Level '):continue
            i=b['levels'].index(part[6:])
            if not interiors(m,i,previous[name],b,plans[name]):continue
        keep.append(m)
    with _capture() as pieces:
        for name in HALLS:
            b=buildings[name]
            floors=plans[name]
            rng=Random(b['city_id'])
            floorplates(b,floors)
            geom.group(name+' • Facade')
            if name==JAY:
                jay_base(b,floors[0],rng)
                jay_upper(b,floors[3],rng)
                geom.group(name+' • Hipped copper')
                jay_roof(rng)
            else:
                dorm_base(b,floors[0],rng)
                dorm_upper(b,floors[3],rng)
                geom.group(name+' • Hipped copper')
                dorm_roof(b,rng)
    for spot in scene['spawns']:
        name=spot.get('building')
        if name not in buildings:continue
        b=buildings[name]
        i=b['levels'].index(spot['level'])
        spot['z']=b['z'][i]
        assert shapely.contains_xy(plans[name][i],spot['x'],spot['y']),spot
    scene['meshes']=keep+[m for m in pieces.values() if m['indices']]
    return scene
