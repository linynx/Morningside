"""Jerome Greene Hall and the elevated crossing of Amsterdam Avenue.

Survey, photographic registration and uncertainties in output/revson-court.
The lower law school extends under the outdoor terraces. The split-level
outside decks are separate from the proxy teaching floors and from the road.
"""
from math import pi, tau, sin, cos, atan2, hypot, ceil
from random import Random
from itertools import pairwise
import numpy as np
from shapely import box as rect, Polygon, Point
from shapely.geometry.polygon import orient
from geom import group, box, cone, quad, poly, rod, ball
from field import sprigs, hedge
from landmarks import (Frame, _text, _sculpt, _lathe, ASH, SHADE, STONE,
                       DARK, BRONZE, PATINA, RIDGE, PEARL, LIGHT)
from stonework import _capture

JGH = 'Jerome Greene Hall'
PLAZA = 'Revson Plaza'
DULL,OXIDE='Steel edge','Field patina'
ALLOY,FIN,SHADOW='Ur pale Steel','Garden ashlar','Garden shadow'
SAND,RUST='Stony rose','Gate granite'
GL,INK='Lerner_Glazing','Graphite Steel'
CX,CY=177.124,49.285
SW,SE,TOP,BOT=161.82,192.428,77.35,21.22
# Fin noses extend a further 760 mm from the glass line.
W,E,S,N=SW+.87, SE-.87, BOT+.87, TOP-.87
TOWER=rect(W,S,E,N)
BASE=rect(148.48,12.42,208.60,79.82)
GALLERY=rect(148.48,12.42,197.69,24.92).union(rect(191.46,16.74,205.99,28.25))
WING=rect(191.46,28.25,208.6,34.70)
Z=(-1.42,2.60,5.33,8.00,13.05,16.46,19.68,22.94,26.19,29.43,32.36,35.23)
PLATES=[BASE]*3+[TOWER.union(GALLERY).union(WING),TOWER.union(WING)]+[TOWER]*6
FACING=-pi*.5

def ring(p):
    return [[round(x,3),round(y,3)] for x,y in orient(p).exterior.coords[:-1]]

def skin(f,w,a,b,material):
    f.b(material,0,0,(a+b)*.5,w,.32,b-a,True)

def pane(f,u,a,b,w,colour,split=None):
    """320 mm backing with a matched Ink mask for web and Blender apertures."""
    h=b-a
    mid=(a+b)/2
    f.panel('Ink',u,-.175,mid,w+.135,h+.135)
    f.panel(colour,u,-.185,mid,w,h)
    for s in (-1,1):
        f.panel('Metal',u+s*(w+.038)*.5,-.211,mid,.065,h+.08)
    f.b('Metal',u,-.23,a-.046,w+.15,.15,.095)
    if split is not None:f.b('Metal',u,-.233,split,w+.056,.121,.086)

def projecting_room(f,width,top,h,depth):
    # Cantilevered reading bays, seen on both short faces of the tower.
    b=top-h
    f.b(SHADOW,0,-depth*.5,b+.09,width-.48,depth,.185)
    f.b('CutStone',0,-depth+.119,b+.137,width-.236,.337,.269)
    f.b('CutStone',0,-depth*.5,top-.199,width,depth,.4,True)
    f.b(SHADE,0,-depth+.193,b+.527,width-.271,.23,1.051)
    f.b('Glass1',0,-depth+.778,b+.56*h,width-.447,.06,h-.69)
    for i in range(9):
        u=(i-4)*(width-.519)/8
        f.b('Metal',u,-depth+.721,b+.56*h,.085,.153,h-.72)
    for s in (-1,1):
        u=s*(width-.287)*.5
        p=[(u,-depth,top),(u,-.23,top),(u,-.23,b),(u,-depth+.40,b)]
        for dx in (-.15,.15):
            face=[(x+dx,y,z) for x,y,z in p]
            f.q(FIN,*face[::(1 if dx<0 else -1)])
        for a,c in pairwise(p+p[:1]):
            f.q('CutStone',(u-.15,*a[1:]),(u+.15,*a[1:]),(u+.15,*c[1:]),(u-.15,*c[1:]))
    f.b(ASH,0,-depth+.355,b+.203,width-.34,.675,.36)
    f.b('Metal',0,-depth+.083,top-.407,width-.47,.15,.071)
    for i in range(13):
        u=(i-6)*(width-.56)/12
        f.b(DULL,u,-depth+.32,top+.439,.032,.031,.88)
    for h in (.16,.49,.79,.9):f.b(DULL,0,-depth+.32,top+h,width-.51,.033,.034)

def high_facade(f,width,count,side,rng):
    # Closely spaced projecting blades cast their own shadow. Remain full
    # height over the spandrels and stop below the projecting reading bays.
    pitch=width/count
    lo=8.0 if side in 'WE' else (13.32 if side=='S' else 8.0)
    skin(f,width,lo,35.14,'Metal')
    if side=='S':skin(f,width,8.,13.33,'Grey')
    cant={'N':(13.03,17.27),'S':(23.53,28.21)}.get(side)
    for i in range(count+1):
        u=i*pitch-width*.5
        spans=[(lo,35.47)]
        if abs(u)<7.38 and cant:
            spans=[(lo,cant[0]),(cant[1],35.47)]
        for a,b in spans:
            if side in 'WE' or side=='N':a=max(a,12.707)
            if b-a<.6:continue
            f.b(FIN,u,-.559,(a+b)*.5,.267,.913,b-a)
            f.panel('Carrara',u,-1.027,(a+b)*.5,.178,b-a)
            for v in np.arange(14.55,35.35,2.62):
                if v<a+.03 or v>b-.03:continue
                f.panel(ASH,u,-1.031,v,.237,.019)
        if i==count:break
        j=u+pitch*.5
        for k in range(3,11):
            a,b=Z[k],Z[k+1]
            if a<lo-.46 or (abs(j)<7.7 and cant and min(b,cant[1])-max(a,cant[0])>.4):continue
            if side=='E' and k<5 and f.p(j,0,0)[1]<35:continue
            if side=='W' and k==3 and f.p(j,0,0)[1]<26.11:continue
            if side=='S' and k==4:a=13.41
            if k==3:
                a=9.61
                if side=='W' and 34.85<f.p(j,0,0)[1]<40.85:continue
                if side=='E' and 49.2<f.p(j,0,0)[1]<54.3:continue
            colour=rng.choice(['Glass3','Glass0','Glass1','Glass1','Glass2','Glass3','Glass0'])
            start=a+(.182 if k==3 else .593)
            stop=b-(.288 if k<10 else .344)
            pane(f,j,start,stop,pitch-.285,colour,stop-.658)
            f.panel('Steel edge',j,-.183,start-.37,pitch-.239,.456)
            if k>3 and rng.random()<.16:
                d=rng.uniform(.24,.91)
                f.panel('Grey',j,.24,stop-d*.5,pitch-.254,d)
    for v in Z[4:-1]:
        if v>lo+.182:f.b(INK,0,-.242,v,width,.08,.083)
    f.b('Roof',0,-.522,35.109,width,.999,.228,True)
    f.b(FIN,0,-.728,35.348,width,.374,.264)
    if side=='N':projecting_room(f,14.94,17.27,4.24,3.69)
    if side=='S':projecting_room(f.wall(-.489,0,0),14.94,28.21,4.68,4.014)

def wall_grid(f,w,lo,hi,count,rows,base=RUST):
    # The old tower is wrapped on 116th Street with horizontally screened
    # pale glazing. The lower band faces the sidewalk in honed granite.
    skin(f,w,lo,hi,base)
    p=w/count
    for i in range(1,count):
        f.panel(SHADOW,-w*.5+i*p,-.164,(lo+hi)/2,.014,hi-lo)
    for z in np.arange(2.83,5.91,1.036):
        if lo<z<hi:f.panel(SHADOW,0,-.167,z,w,.021)
    start=5.98
    if hi<8.9:return
    for j in range(count):
        x=p*(j+.5)-w*.5
        for a,b in [(start,7.87),(8.097,12.263)]:
            pane(f,x,a,b,p-.152,GL if j%3==0 else 'Glass2')
        f.b(ALLOY,x-p*.5,-.252,9.058,.071,.10,6.647)
        if j%3==0:
            f.b('Lerner_Block',x-p*.5,-.404,9.068,.076,.138,6.892)
    for j in range(rows+1):
        z=6.735+j*5.668/rows
        f.b('Lerner_Block',0,-.304,z,w+.022,.298,.097)
        f.b('Lerner_Seam',0,-.286,z-.074,w+.048,.067,.073)
        f.panel('Lerner_Aluminium',0,-.458,z+.011,w+.028,.047)
    f.b('Lerner_Aluminium',0,-.322,12.74,w,.396,.714)
    f.b('Court pearl',0,-.374,13.218,w,.227,.325)
    for x in np.arange(-w*.5,w*.5,.69):f.panel(ASH,x,-.491,13.21,.02,.309)

def portal(f,w,z,h,n,legend=''):
    step=w/n
    f.b(INK,0,-.221,z+h/2,w+.13,.126,h+.02)
    for i in range(n):
        u=(i+.5-n/2)*step
        f.panel('Glass0' if i%2 else 'Glass3',u,-.292,z+.5*h,step-.087,h-.141)
        for s in (-1,1):f.b(ALLOY,u+s*(step-.05)*.5,-.319,z+h*.5,.054,.09,h)
        for v in (.09,1.04,h-.055):f.b('Steel',u,-.33,z+v,step,.067,.121)
        k=u+(1 if i%2==0 else -1)*(step*.5-.132)
        f.b(ALLOY,k,-.421,z+1.12,.03,.034,.58)
        for v in (.86,1.38):f.b(ALLOY,k,-.362,z+v,.036,.122,.039)
    f.b('Grey',0,-.38,z+.02,w+.144,.342,.065)
    if legend:
        f.b('Metal',0,-.46,z+h+.224,w+.12,.681,.446)
        _text(f,legend,0,-.807,z+h+.24,w*.81,.189,LIGHT,4)

def street_facades():
    group(JGH+' • Facade')
    front=Frame(173.085,12.42,0)
    wall_grid(front,49.21,-1.96,13.365,24,7)
    wall_grid(Frame(148.48,18.67,0,FACING),12.50,-1.96,13.366,6,7)
    box(ALLOY,148.229,12.174,9.537,.236,.253,7.308)
    for t in range(8):box('Lerner_Block',148.187,12.139,6.735+t*5.668/7,.354,.36,.096)
    wall_grid(Frame(197.69,14.58,0,pi*.5),4.32,-1.96,13.4,2,7)
    wall_grid(Frame(201.84,16.74,0),8.31,2.5,13.41,4,7)
    wall_grid(Frame(205.99,22.5,0,pi*.5),11.51,2.53,13.13,5,7)
    wall_grid(Frame(155.66,24.92,0,pi),14.36,7.88,13.4,7,7)
    # The 116th Street entrance opens at sidewalk level below the plaza.
    f=Frame(175.66,12.42,0)
    portal(f,5.63,2.60,2.494,6,'COLUMBIA LAW SCHOOL')
    f.b('Ur pale Steel',0,-.571,5.82,9.1,1.132,.145)
    f.b('Lerner_Glazing',0,-.941,5.756,8.984,1.554,.053)
    for x in (-4.39,-2.64,-.88,.88,2.64,4.39):
        f.b('Metal',x,-.82,5.692,.048,1.712,.103)
        f.r('Steel',(x,-.212,6.486),(x,-1.431,5.779),.023)
    _text(Frame(148.48,18.67,0,FACING),'COLUMBIA LAW SCHOOL',3.44,-.18,4.13,3.62,.122,LIGHT,4)
    _text(front,'JEROME L. GREENE HALL',-21.064,-.18,4.13,4.243,.136,LIGHT,4)
    east=Frame(208.6,37.925,0,pi/2)
    for f,w in ((east,51.01),(Frame(208.6,68.625,0,pi*.5),10.39),
                (Frame(148.48,52.37,0,FACING),54.9),(Frame(203.15,12.42,0),10.9)):
        wall_grid(f,w,-2.12,7.983,max(1,round(w/2.72)),0)
        f.b(ASH,0,-.212,7.459,w,.176,.381)
    # Grey stone corners close the returns behind the edges of the fins.
    for x in [W,E]:
        for y in [S,N]:
            box('CutStone',x,y,24.056,.364,.364,22.64)
    # The projecting east wing is glazed in vertical grey panels with
    # an inset return looking onto the terrace behind Greene Hall.
    for f,w in ((Frame(208.6,31.48,0,pi/2),6.48),(Frame(200.61,34.70,0,pi),15.98),
                (Frame(200.61,28.25,0),15.98)):
        skin(f,w,8.,16.455,ALLOY)
        n=round(w/1.493)
        for i in range(n):
            u=(i+.5)*w/n-w*.5
            for h in (9.958,13.994):
                # At the corner the curtain wall backs up to an older wing.
                # Carry the spandrel across that bay down to the lower roof.
                if f.a==0 and f.p(u,0,0)[0]<206.82:
                    if h<10:continue
                    pane(f,u,13.546,15.566,w/n-.179,'Glass2')
                else:pane(f,u,h-1.292,h+1.292,w/n-.172,'Glass2')
            f.b('Grey',u-.5*w/n,-.224,12.204,.039,.118,8.432)
        f.b('Ur pale Steel',0,-.386,16.18,w,.59,.62)
    poly('Roof',WING,16.24,.226,True)
    for x in (195.12,204.125):
        box('Grey',x,31.2,17.24,2,4.071,1.58)
        box('Roof',x,31.2,18.087,2.096,4.17,.102)
        for i in range(10):box('Steel',x,31.2,16.59+.146*i,2.04,4.095,.039)


def roofs():
    group(JGH+' • Roof')
    # District scan resolves three groups of machinery within a high
    # two-sided screen, separated by lower strips of accessible roof.
    poly('Roof',rect(SW,BOT,SE,TOP),35.009,.221,True)
    for side in (1,-1):
        for x in (CX+side*10.18,CX+side*12.77):
            box(SHADOW,x,CY,35.24,.056,54.8,.023)
        for j in range(21):
            y=23.393+2.627*j
            box('Campus slate',CX+side*10.84,y,35.241,6.19,.027,.018)
        x=CX+side*7.65
        box('Grey',x,49.85,38.15,.235,43.716,5.847,collision=True)
        for j in range(26):box('Steel',x,28.44+1.691*j,38.18,.356,.041,5.854)
        box('CutStone',x,49.85,41.10,.334,43.95,.083)
        for y in (28.116,71.61):
            box('Grey',CX,y,38.26,15.43,.284,5.741)
        for j in range(9):
            y=25.73+j*5.87
            box('Grey',CX+side*8.84,y,35.629,1.233,2.218,.831)
            box('Roof',CX+side*8.84,y,36.054,1.087,2.018,.071)
    box('Grey',CX,49.85,36.19,15.491,43.69,2.002,collision=True)
    box('Roof',CX,49.85,37.186,15.161,43.55,.076)
    for x,y,w,d,h in [(172.98,35.7,8.494,6.215,40.52),(181.05,31.11,5.72,5.31,40.43),
                      (173.13,56.79,4.79,8.013,40.73),(176.0,68.32,12.1,5.103,40.66),
                      (180.89,53.36,4.85,6.26,39.64),(178.49,43.,10.45,6.71,40.53)]:
        box('Grey',x,y,(h+37.22)/2,w,d,h-37.22,collision=True)
        box('Roof',x,y,h-.042,w-.249,d-.246,.087)
        for i in (-1,1):
            box('Metal',x,y+i*(d/2+.014),h-1.34,w-.367,.051,2.261)
            for j in range(11):box('Steel',x,y+i*(d/2+.065),h-.32-.202*j,w-.216,.071,.084)
    for x,y in [(179.84,48.36),(179.98,56.34),(178.41,61.32)]:
        cone('Steel',x,y,37.24,2.362,2.28,5.712,18)
        cone('Grey',x,y,42.949,2.25,2.42,.385,18)
        cone('Roof',x,y,43.337,2.11,2.11,.025,18)
        for j in range(-6,7):
            l=2.*(2.11**2-(j*.309)**2)**.5
            box('Grey',x,y+j*.309,43.39,l,.046,.041)
    for j in range(2):
        y=72.74+j*.49
        box('Steel',CX,y,36.133,17.41,.27,.46)
    # Horizontal slatted baffles between the fan stacks, visible as strips of
    # 40–41 m returns. The lower service corridors remain open at both ends.
    for x,y,w,d,h in [(182.59,49.23,3.36,41.18,40.51),(169.919,49.61,1.50,42.311,40.714),
                      (176.03,55.24,7.62,17.24,40.421),(178.43,35.46,3.01,9.26,40.61),
                      (175.39,69.74,5.19,2.23,40.691)]:
        for u in (x-w/2+.06,x+w/2-.06):
            box('Grey',u,y,38.75,.127,d,h-37.82)
        for j in range(ceil(d/.265)):
            box('Steel',x,y-d*.5+j*.265,h,w,.207,.115)
    for x,y,r in [(180.31,32.66,1.169),(182.04,43.05,1.292)]:
        cone('Grey',x,y,37.21,r,r,5.531,16)
        cone('Steel',x,y,42.741,r,r+.139,.39,16)
        cone('Roof',x,y,43.132,r-.17,r-.17,.063,16)
    # The 1990s glass addition has a curved roof vent at the avenue corner.
    poly('Roof',GALLERY.intersection(rect(147,11,191.286,26)),13.236,.207,True)
    poly(ALLOY,rect(191.281,12.42,197.69,16.751),13.202,.222,True)
    for d in [0,1]:
        lo=12.98+d*.105
        for face in (0,.22):
            p=lambda x,y:(x,y,lo+.436-.0247*(x-191.28)-face)
            quad(ALLOY if d else 'Grey',p(191.28,16.74),p(205.99,16.74),p(205.99,28.25),p(191.28,28.25),d==1)
    for j in range(23):
        x=191.736+.616*j
        box('Grey',x,22.49,13.535-.0247*(x-191.28),.031,11.46,.057)
    for x,y,h in [(182.95,16.55,15.13),(167.14,19.725,15.12)]:
        box(ALLOY,x,y,(h+13.426)*.5,2.143,3.244,h-13.426)
    for side in (-1,1):
        def vertex(j,d,h):
            a=pi*j/21
            return 154.48+side*d*3.278*sin(a)**.782,21.39-6.57*cos(a),h
        for j in range(21):
            a,b=vertex(j,1,13.41),vertex(j+1,1,13.41)
            u,v=vertex(j,1,14.96+.74*sin(j*pi/21)), vertex(j+1,1,14.96+.74*sin((j+1)*pi/21))
            quad('Lerner_Block',a,b,v,u,True)
            for k in range(9):
                rod(ALLOY,vertex(j,1.016,13.46+.163*k),vertex(j+1,1.016,13.46+.163*k),.028,5)
            rod('Court pearl',a,u,.08,5)
            c=vertex(j,0,15.02+.442*sin(j*pi/21))
            d=vertex(j+1,0,15.02+.442*sin((j+1)*pi/21))
            quad(ALLOY,u,v,d,c)
            rod('Grey',u,c,.042,6)

def terrace():
    # Independent structural floor below each tier. Outdoor deck elevation
    # is referenced to the low side of the door, not its interior landing.
    group(JGH+' • Terrace')
    poly('Grey',BASE,7.32,.53,True)
    tiling(148.48,12.42,208.6,79.82)
    for y in (25.47,31.97,40.36,50.36,60.36,70.36,79.81):
        strip(148.48,161.6,y,.323)
    for x in (151.54,154.3,159.76):
        seam(x,25.22,79.82,.213)
    for x in (193.54,206.14):
        seam(x,34.66,79.82,.262)
    for y in (41.61,74.81):strip(191.37,208.58,y,.33)
    for a,b in [((148.59,25.13),(148.59,32.67)),((197.83,12.57),(208.49,12.57)),
                ((208.49,12.57),(208.49,28.17)),((208.49,34.75),(208.49,73.72))]:
        rail(*a,*b)
    group(JGH+' • Steps')
    # The covered approach to the Li Lu library rises from a wide first
    # flight to a smaller upper landing. The column pierces its center.
    f=Frame(158.23,37.86,0,FACING)
    for start,n,z0,z1,w,l in [(-5.414,3,8.01,8.404,9.76,.341),(-2.39,8,8.404,9.555,4.868,.326)]:
        for j in range(n):
            z=z0+(j+1)*(z1-z0)/n
            y=start+l*(j+.5)
            f.b('Granite',0,y,(z+7.871)/2,w,l+.001,z-7.871,True)
            f.b('CutStone',0,y-.026,z-.027,w+.038,l+.068,.06)
            f.b('Ur recess',0,y-.5*l+.032,z+.004,w-.12,.027,.008)
    f.b('Granite',0,-3.388,8.143,9.76,2.021,.522,True)
    f.b('Granite',0,2.363,8.71,5.831,4.299,1.69,True)
    for x in [-2.348,0,2.348]:
        f.r(DULL,(x,-2.643,9.269),(x,.286,10.56),.039)
        for y in (-2.40,-1.24,.125):
            z=8.4+(y+2.41)*.455
            f.r(DULL,(x,y,z),(x,y,z+.989),.031)
    for k in [-1,1]:
        f.cylinder(DARK,2.12*k,3.503,9.44,.184,.193,3.616,16,True)
        f.cylinder(DARK,2.12*k,3.503,9.48,.222,.221,.108,16)
        f.b('Ur pale Steel',k*7.08,.702,9.104,9.16,6.168,1.382,True)
        f.b('Grey',k*7.08,-2.402,9.43,9.165,.132,.613)
        f.b('Plant soil',k*7.08,.616,9.861,9.115,5.628,.139)
        f.b('Ur pale Steel',k*7.086,-2.304,9.945,9.201,.321,.213)
        for i in range(6):f.b('Steel',k*(2.513+1.475*i),-2.47,9.406,.021,.042,1.229)
        f.b('Grey',k*3.681,-3.476,8.913,2.481,2.126,.974,True)
        f.b('Yew green',k*3.68,-3.395,9.494,2.43,1.98,.261)
    f.b('Metal',-3.589,-4.586,8.965,2.354,.153,1.113)
    _text(f,'LI LU',-3.59,-4.698,9.084,.481,.124,LIGHT,10)
    _text(f,'LAW LIBRARY',-3.59,-4.698,8.871,1.159,.124,LIGHT,10)
    f.b('Roof',0,.42,13.037,9.79,9.572,.196,True)
    f.b('Court pearl',0,.404,12.853,9.803,9.601,.192)
    # Cambered black-metal fascia and soffit lighting.
    for j in range(36):
        u=-4.91+j*9.82/36
        a,b=12.733,13.15
        pt=lambda x,v:(x,-4.434-.154*(x/4.91)**2,v+.207*(x/4.91)**2)
        v=u+9.82/36
        f.q(DARK,pt(u,a),pt(v,a),pt(v,b),pt(u,b))
    _text(f,'JEROME L. GREENE HALL',0,-4.643,13.012,6.197,.201,'Court crown',11)
    for u in range(-3,4,2):
        for v in range(-3,4,2):f.cylinder('Glow',u,v,12.731,.089,.076,.034,10)
    portal(Frame(W,37.86,0,FACING),4.0,9.552,2.708,4)
    portal(Frame(E,51.84,0,pi*.5),3.38,8.01,2.785,4)
    # The back garden is accessible from the north at grade.
    for y in (48.59,49.22,49.85,50.48,51.11,51.74,52.37,53.00,53.63,54.26,54.89):
        box(SHADOW,191.74,y,7.982,.984,.024,.043)
    pegasus(f)


# Control lines from the 2017 bridge scan, kept continuous at the plaza edge.
X=(98.,105.,117.48,120.59,126.,132.8,137.03,141.69,148.48,151.25,156.3,162.69,192.428,196.2,203.1,208.6)
H=(6.016,6.016,8.007,8.069,8.113,8.155,8.156,8.117,8.04,7.975,7.969,8.012,8.024,7.974,7.956,8.017)
def grade(x,y):
    h=float(np.interp(x,X,H))
    if x>=148.48:
        r=max(.0,min(1.,(y-73.68)/6.14,(x-148.48)/2))
        h=h*(1-r)+8.04*r
        r=max(.0,min(1.,(40.45-y)/2.53,(x-148.48)/2.46))
        h=h*(1-r)+8.013*r
    return h

def tiling(x0,y0,x1,y1,mat='Pavers',dz=0.0,solid=True):
    xs=sorted({x0,x1,*[a for a in X if x0<a<x1]})
    ys=sorted({y0,y1,*[a for a in [37.92,40.45,73.68,79.82] if y0<a<y1]})
    p=lambda x,y:(x,y,grade(x,y)+dz)
    for x,a in pairwise(xs):
        for y,b in pairwise(ys):
            quad(mat,p(x,y),p(a,y),p(a,b),p(x,b),solid)

def seam(x,y0,y1,w=.253):
    tiling(x-w*.5,y0,x+w*.5,y1,'Band',.006,False)
    for y in np.arange(y0+1.22,y1,1.22):
        tiling(x-w*.5,y-.011,x+w*.5,y+.011,'Shade',.009,False)
def strip(x0,x1,y,w=.253):
    tiling(x0,y-w*.5,x1,y+w*.5,'Band',.012,False)
    for x in np.arange(x0+1.22,x1,1.22):
        tiling(x-.011,y-w*.5,x+.011,y+w*.5,'Shade',.015,False)

def rail(a,b,c,d,fn=grade,height=1.052):
    """Broad rectangular frame, twin posts and lower grid rail with a
    continuous handrail. The top rails are solid for avatar collision."""
    n=max(1,round(hypot(c-a,d-b)/1.973))
    points=[(a+i*(c-a)/n,b+i*(d-b)/n) for i in range(n+1)]
    for x,y in points:
        z=fn(x,y)
        box('Metal',x,y,z+height*.5,.056,.056,height)
        box(DARK,x,y,z+.045,.162,.139,.084)
    for (x,y),(u,v) in pairwise(points):
        z1,z2=fn(x,y),fn(u,v)
        angle=atan2(v-y,u-x)
        l=hypot(v-y,u-x)
        X,Y,Z=(x+u)*.5,(y+v)*.5,(z1+z2)*.5
        for t in (.141,.271,.853,height):
            rod(DARK,(x,y,z1+t),(u,v,z2+t),.024 if t!=height else .041,7)
        for j in (-1,1):
            box(DARK,X+j*.38*(u-x),Y+j*.38*(v-y),Z+.552,.032,.043,.871,angle)
        # A closed upper bar joins the narrow uprights without a solid
        # wall between them. This also avoids stray openings at the corners.
        box('Steel',X,Y,Z+height,l+.032,.087,.037,angle,True)

def approach(south):
    if south:
        xs=[111.48,111.781,112.082,113.85]+[113.85+.336*i for i in range(1,10)]+[117.48,120.592]
        ys=(33.268,36.894)
        zs=[6.133,6.284,6.414]+[6.414+(8.012-6.414)*i/10 for i in range(1,11)]+[8.018]
    else:
        # Fifteen tread lines. The existing deck meets the scan where the
        # lower approach reaches the 6 m elevation near Philosophy Hall.
        xs=[105.23+i*.814 for i in range(16)]+[120.59]
        ys=(85.352,88.697)
        zs=[6.011+(j+1)*(7.992-6.011)/15 for j in range(15)]+[7.992]
    a,b=ys
    for j,((x,u),z) in enumerate(zip(pairwise(xs),zs,strict=True)):
        lo=min(z-.191,max(5.81,z-1.778))
        box('CutStone',(x+u)/2,(a+b)/2,(lo+z)*.5,u-x,b-a,z-lo,collision=True)
        box('Granite',x+.021,(a+b)/2,z-.019,.093,b-a,.059)
        box(SHADOW,x+.071,(a+b)/2,z+.008,.023,b-a,.014)
        for t in [a+.14,b-.14]:
            box('Band',(x+u)/2,t,z+.011,u-x,.24,.019)
    for y in (a,b):
        pts=[(xs[0]-.26,y,6.034)]
        for j,(x,h) in enumerate(zip(xs,zs)):
            if j%3==0 or j==len(zs)-1 or (south and j in (2,3)):
                pts.append((x+.042,y,h))
        pts.append((xs[-1],y,8.033))
        for x,v,z in pts:
            box('Metal',x,v,z+.46,.046,.046,.94)
            box(DULL,x,v,z+.032,.116,.121,.064)
        for (x,v,z),(u,w,h) in pairwise(pts):
            for m,t,r in [(DULL,.47,.019),('Metal',.975,.038)]:
                rod(m,(x,v,z+t),(u,w,h+t),r,8)
            f=Frame((x+u)/2,y,(z+h)*.5)
            f.b('Metal',0,0,.78,u-x+.032,.033,.036,True)
        # Low curb along the stairs, mitred junction to the retaining wall.
        for j,((x,u),z) in enumerate(zip(pairwise(xs),zs)):
            box(ASH,(x+u)*.5,y,z-.046,u-x,.174,.23)

def bridge():
    group(PLAZA+' • Bridge')
    approach(True)
    approach(False)
    # The bridge has two stepped returns around Amsterdam's eastern sidewalk.
    parts=[(120.59,30.535,144.523,88.726),(144.523,32.677,148.48,86.705)]
    for x0,y0,x1,y1 in parts:
        box('CutStone',(x0+x1)/2,(y0+y1)/2,7.519,x1-x0,y1-y0,.792,collision=True)
        tiling(x0,y0,x1,y1)
    for x in (122.05,144.339):
        for j in range(7):
            y=32.328+8.899*j
            if x>140 and j==0:y=33.05
            box('Grey',x,y,4.83,.584,.847,4.703,collision=True)
            box(ASH,x,y,6.912,.799,1.222,.52)
            box('Grey',x,y,2.441,.596,.864,2.884,collision=True)
    for y in np.arange(33,88.55,4.369):
        box('Granite',133.174,y,7.01,22.983,.63,.338)
        for x in (123.195,142.99):box('Glow',x,y,6.814,.715,.303,.042)
    for y,a,b in [(30.516,120.59,144.53),(88.742,120.59,144.53),(32.677,144.52,148.48),(86.705,144.52,148.48)]:
        box(FIN,(a+b)*.5,y,7.58,b-a,.25,.911)
        box('Granite',(a+b)*.5,y,8.044,b-a,.31,.121)
        box('Gate granite',(a+b)*.5,y,7.12,b-a,.231,.051)
        n=round((b-a)/1.238)
        for j in range(1,n):
            box(SHADOW,a+j*(b-a)/n,y,7.598,.014,.255,.775)
        rail(a,y,b,y)
    rail(144.523,30.516,144.523,32.677)
    rail(144.523,86.705,144.523,88.742)
    for b,d in [(30.51,33.268),(36.89,85.352)]:
        rail(120.61,b,120.61,d)
        box(FIN,120.59,(b+d)*.5,7.56,.202,d-b,.946)
    for x in [121.414,128.62,138.33,144.723]:
        seam(x,30.571 if x<144.5 else 32.668,88.714 if x<144.5 else 86.66,.308)
    for y in [31.973,40.348,79.746,87.954]:
        strip(120.59,148.5 if 33<y<86 else 144.52,y,.378)
    for y in [50.356,60.356,70.356]:
        strip(120.59,128.968,y,.213)
        strip(138.,144.735,y,.213)
    # A recessed lawn between two paths, with broad pink coping and
    # small flush lights. Railings remain on the bridge perimeter.
    box('Grass3',133.45,60.14,8.218,8.069,38.12,.168,collision=True)
    for x in (129.318,137.573):
        box('CutStone',x,60.14,8.242,.31,38.754,.323,collision=True)
        box('Gate granite',x,60.14,8.447,.417,38.873,.124,collision=True)
        for y in np.arange(40.93,79.5,1.389):
            box(SHADOW,x,y,8.514,.418,.016,.013)
        for y in (45.62,55.34,65.02,74.69):
            box('Metal',x,y,8.28,.327,.226,.146)
            box('Glow',x,y,8.28,.335,.129,.068)
    for y in (40.963,79.325):
        box('CutStone',133.45,y,8.247,7.975,.314,.29,collision=True)
        box('Gate granite',133.45,y,8.452,7.903,.416,.116,collision=True)
    # Benches along the wall at Philosophy. A row of stepped granite
    # benches frames the crabapple planting on the opposite side.
    for y in np.arange(42.87,79,4.871):
        for x in (122.212,144.16,149.707):
            if x>148 and y<44:continue
            z=grade(x,y)
            for t in (-1,1):
                box(RUST,x,y+t*1.042,z+.204,.427,.254,.426)
            box(RUST,x,y,z+.422,.564,3.218,.145,collision=True)
            box(SAND,x,y,z+.493,.564,3.221,.028)
    # Lawn use sign on wrought-iron feet.
    f=Frame(130.123,78.204,8.304,pi)
    for x in [-.28,.28]:f.b(DARK,x,0,.747,.033,.033,1.494)
    for j in range(2):
        for s in [-1,1]:f.r(DARK,(-s*.272,0,.056+.44*j),(s*.272,0,.463+.44*j),.013)
    f.b(BRONZE,0,0,1.264,.617,.038,.689)
    for j,(t,w) in enumerate([('COLUMBIA',.441),('UNIVERSITY',.369),('REVSON PLAZA',.408)]):
        _text(f,t,0,-.027,1.488-j*.101,w,.046,PEARL,6)
    for y in (31.983,87.981):
        for x in (121.98,128.474,138.46):
            z=grade(x,y)
            box(ASH,x,y,z+.071,.48,.48,.168)
            cone('Metal',x,y,z+.128,.114,.094,3.695,9)
            cone(DARK,x,y,z+3.79,.157,.241,.163,10)
            cone('Lamp',x,y,z+3.982,.236,.231,.132,12)
            cone(DARK,x,y,z+4.056,.241,.271,.047,12)
    group(PLAZA+' • Bronze')
    life_force()
    walkers()
    points()


def pegasus(f):
    """An original scaled silhouette study of the bronze. The wing feathers,
    limbs and the horse's broad muzzle are independent tapered sweeps."""
    group(JGH+' • West Entrance')
    # A tapering metal pier carried up through the stair and the canopy.
    f.cylinder('Gate Bronze',0,.05,9.121,.32,.494,3.801,16,True)
    f.cylinder(PATINA,0,.05,13.08,.563,.853,2.415,12)
    f.cylinder(PATINA,0,.05,15.425,.862,1.351,.45,20)
    f.cylinder(RIDGE,0,.05,15.869,1.392,1.414,.243,20)
    f=f.wall(0,.05,16.02)
    def form(seq,co=PATINA,n=10):
        _sculpt(f,[(x,y,z,r,r*.824) for x,y,z,r in seq],n,co,3)
    form([(.31,.09,.03,.471),(.695,-.19,.83,.71),(.409,-.317,1.816,1.05),
          (.031,-.06,2.462,1.435),(-.191,.17,3.608,1.666),(.223,.17,4.645,1.18),
          (.015,.108,5.618,.639),(-.929,.157,5.867,.341)])
    form([(-1.76,.249,2.4,.53),(-1.969,.101,3.808,.876),(-1.656,-.245,4.622,1.099),
          (-1.915,-.133,5.402,.736),(-2.965,-.027,5.93,.583),(-3.823,-.043,6.265,.383)])
    form([(-3.1,-.079,6.267,.532),(-3.722,-.067,6.911,.328),(-3.83,-.213,6.359,.132)],RIDGE)
    for i in range(4):
        x=-1.14+.49*i
        h=8.765-.245*abs(i-2)-.366*(i==0)
        form([(x+.143,.34,4.544,.663),(x-.378,.354,5.964,.698),
              (x+.347,.265,6.941,.572),(x+.533,.074,h-.33,.396),
              (x+.091,-.025,h,.121)],RIDGE if i==1 else PATINA)
        form([(-1.327+.387*i,-.291,3.817,.482),(-1.934+.359*i,-.93,3.125,.567),
              (-2.349+.424*i,-1.133,2.408,.464),(-2.643+.411*i,-.886,1.382,.337),
              (-2.606+.447*i,-.673,1.124,.085)],OXIDE if i<2 else RIDGE)
    for j in (-1,1):
        # Opposite raised hoof pairs extend outward from the twisting body.
        for i in range(2):
            d=.64 if i else -.59
            q=1.113 if i else -.413
            form([(j*.292,d,3.244,.544),(j*1.862,d,3.308+q,.631),
                  (j*2.236,d*.393,3.734+q,.567),(j*3.167,d,3.933+q,.455),
                  (j*3.849,d,3.431+q,.382),(j*4.249,d,3.208+q,.335),
                  (j*4.701,d,3.175+q,.558),(j*5.085,d,3.264+q,.437)])
    form([(1.481,-.817,.29,.18),(1.248,-.915,1.1,.438),(.302,-1.479,1.59,.485),
          (-.277,-1.662,2.224,.403),(-.423,-1.834,2.838,.628),(.73,-1.174,3.938,.71),
          (1.249,-1.314,4.689,.541)],RIDGE)
    f.sphere(PATINA,1.363,-1.433,4.907,.651,.541,.707,n=12)
    form([(1.36,-1.632,4.739,.241),(1.437,-1.725,5.374,.359),
          (2.178,-1.436,5.869,.22),(2.452,-1.32,5.922,.051)],RIDGE)
    for j in (-1,1):
        form([(-.304,-1.643,2.241,.319),(-.302+j*.713,-1.98,2.841,.36),
              (-.427+j*1.226,-2.1,3.921,.274),(-.493+j*.779,-1.948,4.684,.222),
              (-.273+j*.436,-1.64,5.179,.216)],OXIDE)
        for k in range(4):
            form([(j*(1.87+k*.229),-.771,3.884+k*.37,.162),
                  (j*(2.306+k*.247),-.666,4.14+k*.374,.281),
                  (j*(2.474+k*.241),-.486,4.342+k*.362,.154)],RIDGE)
    for i in range(8):
        a=i*tau/8
        f.sphere(RIDGE,.35+.798*sin(a),-.774-.262*sin(a),.838+.72*cos(a),.261,.18,.308,n=8)

def life_force():
    f=Frame(133.532,48.034,8.302)
    f.cylinder(BRONZE,0,0,.001,.383,.224,.124,18,True)
    f.cylinder('Garden Bronze',0,0,.084,.131,.114,1.086,14,True)
    # Open eye along Amsterdam Avenue. A true hole, even in silhouette.
    a=[(.123,-.409),(.183,-.566),(.282,-.645),(.412,-.631),(.536,-.52),
       (.648,-.281),(.688,0),(.667,.269),(.553,.528),(.429,.63),(.312,.645),
       (.186,.597),(.12,.427),(.112,0),(.123,-.409)]
    for i,((r,t),(q,s)) in enumerate(pairwise(a)):
        pts=lambda j,k,v:(k*cos(j*pi/18),v,1.669+k*sin(j*pi/18))
        for j in range(36):
            f.q('Garden Bronze' if 3<=i<=9 else 'Gate Bronze',pts(j,r,t),pts(j+1,r,t),pts(j+1,q,s),pts(j,q,s))

def points():
    f=Frame(140.854,83.034,grade(140.854,83.034))
    f.cylinder('Granite',0,0,-.027,1.347,1.347,.885,28,True)
    f.cylinder(BRONZE,0,0,.858,1.294,1.288,.061,28)
    # Morph three non-concentric radial lobes from tips at three contact
    # points, united inside an outward-folded midsection.
    for j in range(3):
        g=f.wall(0,0,.919,j*tau/3+.27)
        _sculpt(g,[(.573,.314,.0,.086,.15),(.563,.284,.164,.223,.322),
                   (.457,.23,.492,.327,.508),(.363,.145,.813,.466,.582),
                   (.098,-.065,1.204,.587,.635),(-.156,-.328,1.364,.463,.516),
                   (-.337,-.853,1.437,.297,.297),(-.544,-1.273,1.439,.143,.393),
                   (-.556,-1.392,1.473,.061,.283)],16,'Copper',0)
    _sculpt(f,[(-.066,0,1.869,.601,.672),(-.108,.172,2.188,.559,.601),
              (.016,.317,2.391,.441,.438),(.129,.426,2.627,.186,.229),
              (.131,.447,2.703,.068,.126)],18,'Ur verdigris',0)

def walkers():
    f=Frame(124.091,81.764,grade(124.091,81.764),-2.472)
    f.b('Stony rose',0,0,.448,1.17,1.006,.887,True)
    f.b(ASH,0,0,.952,1.249,1.087,.128)
    f.b('Gate Bronze',0,0,1.04,1.06,.26,.09)
    f.panel(BRONZE,0,-.51,.608,.358,.24)
    for k in (0,1):
        g=f.wall(.121*k,0,1.067+2.014*k,k*2.43)
        def fig(*coords):
            _sculpt(g,[(a,b,c,t,.825*t) for a,b,c,t in coords],9,PATINA,3)
        fig((-.055,0,.982,.142),(0,0,1.118,.189),(.033,.021,1.269,.131),
            (.059,.002,1.539,.195),(.066,0,1.697,.232),(.056,.017,1.759,.079),
            (.073,.016,1.822,.067))
        g.sphere(RIDGE,.064,-.012,1.941,.113,.13,.16,n=10)
        g.sphere(PATINA,.059,.006,2.012,.107,.129,.09,n=10)
        g.sphere(PATINA,.045,-.131,1.932,.031,.043,.028,n=7)
        for s in (-1,1):
            d=(.376 if not k else .19)*s
            fig((d*1.359,-.121,.046,.031),(d,0,.057,.062),(d,0,.184,.051),
                (.724*d,.024,.365,.077),(.618*d,.016,.539,.076),(.322*d,.014,.83,.119),
                (s*.076,.001,1.05,.107))
            h=(.186 if not k else .312)*s*(-1 if not k else 1)
            fig((.038+s*.121,.0,1.679,.091),(.106+s*.261,.027,1.64+h*.411,.076),
                (.076+s*.492,.014,1.559+h*.72,.053),(.083+s*.612,.026,1.542+h*.939,.067),
                (.062+s*.887,-.019,1.454+h,.043),(.051+s*1.071,-.043,1.409+h,.032))

def flight():
    # The stainless-steel triangular work on Greene Hall's back terrace.
    f=Frame(199.54,40.94,8.059,-.54)
    f.b(RUST,0,0,.197,1.28,.56,.412,True)
    a,b,c=(-.243,.394),(.939,2.736),(-.673,1.996)
    for v in (-.134,.134):
        f.t(ALLOY,(a[0],v,a[1]),(b[0],v,b[1]),(c[0],v,c[1]))
    for (x,z),(u,h) in pairwise([a,b,c,a]):
        f.q('Steel',(x,-.134,z),(x,.134,z),(u,.134,h),(u,-.134,h))


WEST_ROWS=[(146.99,y,h,2.591) for y,h in zip([45.283,51.39,57.479,63.644,69.732,75.856],[5.71,6.19,6.52,6.08,6.431,5.991])]
SMALL_ROWS=[(156.827,y,h,1.312) for y,h in zip([51.756,57.93,64.15,70.30],[3.163,3.372,3.308,3.125])]
REAR_ROWS=[(200.846,y,h,1.831) for y,h in zip([46.34,52.514,58.62,64.772,70.911],[4.631,4.99,4.449,4.952,4.11])]
def court_plants():
    group(PLAZA+' • Beds')
    rng=Random(1961)
    for rows,w,side in [(WEST_ROWS,4.719,0),(SMALL_ROWS,3.381,1),(REAR_ROWS,4.247,2)]:
        for x,y,h,r in rows:
            zz=grade(x,y)
            l=[6.184,4.79,4.84][side]
            box('Gate granite',x,y,zz+.23,w,l,.512,collision=True)
            box('Plant soil',x,y,zz+.5,w-.31,l-.38,.065)
            for t in (-1,1):
                box(SAND,x+t*(w-.074)*.5,y,zz+.49,.26,l,.118)
                box(SAND,x,y+t*(l-.172)*.5,zz+.49,w-.29,.229,.116)
            for j in range(round(w*l*1.99)):
                a=x+rng.uniform(-.435,.435)*w
                b=y+rng.uniform(-.445,.445)*l
                sprigs(a,b,zz+.521,.262,rng.uniform(.143,.467),rng,side==2 and j%5==1,9)
            for t in (-1,1):
                for u in (-1,1):
                    a=x+t*(w*.5-.814);b=y+u*(l*.5-.741)
                    ball('Box-shade',a,b,zz+.648,.645,.518,.381,7)
                    ball('Box-leaf',a+.03,b-.047,zz+.812,.591,.472,.291,8)
                    for j in range(8):sprigs(a+.418*cos(j*pi/4),b+.35*sin(j*pi/4),zz+.78,.213,.326,rng,False,6)
    # The long planter flanking the bronze portal carries a low evergreen bed.
    for y in (29.946,46.01):
        hedge(158.97,y,5.93,4.813,.378,9.924,rng,True)
        for i in range(62):
            sprigs(rng.uniform(156.26,161.66),rng.uniform(y-2.102,y+2.184),10.21,.234,rng.uniform(.104,.369),rng,False,7)
    for s in (-1,1):
        y=37.86+s*3.58
        for i in range(42):
            sprigs(rng.uniform(153.848,155.751),rng.uniform(y-.968,y+.968),9.548,.275,.283,rng,False,6)
    group(JGH+' • Garden')
    box('Grass2',199.84,40.95,8.005,8.801,5.014,.091)
    box(RUST,199.84,40.95,8.019,9.19,5.47,.038)
    flight()

def trees(scene):
    """Register full branch geometry and renderer-specific foliage instances."""
    from canopy_field import _sample,TRUNKS
    lookup={(m['name'],m['material'],m['collision']):m for m in scene['meshes']}
    dst=lookup[TRUNKS,'Bark',True]
    with _capture() as pieces:
        for x,y,h,r in WEST_ROWS+SMALL_ROWS+REAR_ROWS:
            _sample(dict(x=x,y=y,z=round(grade(x,y)+.504,3),h=h,r=r,source='Walk'),TOWER)
    for key,m in pieces.items():
        if key not in lookup:
            scene['meshes'].append(m)
            continue
        out=lookup[key]
        offset=len(out['vertices'])//3
        out['vertices'].extend(m['vertices'])
        out['indices'].extend(offset+t for t in m['indices'])
        if 'trees' in m:
            first=len(dst['anchors'])
            for t in m['trees']:
                t['first']+=first
                if t['x']<150:t['species']='cherry'
            dst['trees'].extend(m['trees'])
            dst['anchors'].extend(m['anchors'])
    assert sum(t['count'] for t in dst['trees'])==len(dst['anchors'])

def refine(scene):
    b=next(t for t in scene['buildings'] if t['name']==JGH)
    assert len(PLATES)==len(b['levels'])==len(Z)-1
    b.update(z=list(Z),ground=8.0,survey_datum_m=40.5,door=[W,37.86,9.555],
             level_polygons=[ring(p) for p in PLATES])
    # Preserve the original land parcel as the benchmark mask and retain
    # the original labels for the native floor objects.
    assert all(p.is_valid and p.geom_type=='Polygon' for p in PLATES)
    scene['meshes']=[m for m in scene['meshes'] if m['name'].partition(' • ')[0]!=JGH]
    for s in scene['spawns']:
        if s['name']=='Revson Plaza':
            s.update(x=125.91,y=59,z=round(grade(125.91,59),3),yaw=90)
        if s.get('building')==JGH:
            i=b['levels'].index(s['level'])
            s['z']=Z[i]
            # Keep the two low spawns and the basement above solid backing
            # on the west side of the library, clear of the roof machinery.
            assert PLATES[i].contains(Point(s['x'],s['y']))
    with _capture() as pieces:
        for j,(label,p) in enumerate(zip(b['levels'],PLATES)):
            group(JGH+' • Level '+label)
            poly('Terrazzo' if j==3 else 'Floor',p,Z[j]-.18,.18,True)
        rng=Random(435116)
        group(JGH+' • Facade')
        for x,y,turn,w,count,side in [(W,CY,FACING,N-S,40,'W'),(E,CY,pi/2,N-S,40,'E'),
                                      (CX,S,0,E-W,21,'S'),(CX,N,pi,E-W,21,'N')]:
            high_facade(Frame(x,y,0,turn),w,count,side,rng)
        street_facades()
        roofs()
        terrace()
        bridge()
        court_plants()
    for m in pieces.values():
        a=np.asarray(m['vertices']).reshape(-1,3)
        i=np.asarray(m['indices']).reshape(-1,3)
        p,q,r=a[i].transpose(1,0,2)
        m['indices']=i[np.linalg.norm(np.cross(q-p,r-p),axis=1)>1.e-10].ravel().tolist()
        if m['indices']:
            assert m['material'] in scene['materials'],m['material']
            scene['meshes'].append(m)
    trees(scene)
    return scene
