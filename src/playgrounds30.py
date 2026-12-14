"""Playground 123 and the middle recreation terraces of Morningside Park.

The plan is read against NYS orthoimagery after the 2019 / 2021 rebuilds.
Re-use the park's metre grid and the existing paths, trees, comfort stations
and basketball courts. Interactive interiors and equipment rides are outside
this exterior pass. See output/playgrounds30 for references and checks.
"""
from itertools import pairwise
from math import atan2, ceil, cos, hypot, pi, sin, tau
from random import Random

import numpy as np
import shapely as shp
from shapely.geometry import Point, Polygon, box as rect

from geom import group, tri, quad, box, rod, cone, ball
from landmarks import Frame, _text
from park29 import grade, design, sampler
from stonework import _capture, _weld

MINT='Park teal rubber'
JADE='Park recycled green'
SAGE='Park light rubber'
DUNE='Park sand rubber'
BARK='Park alluvium'
DARK='Park pickle Iron'
GREEN='Park powder green'
LIME='Park lime posts'
WHITE='Park porcelain'
STEEL='Park slide Steel'
SATIN='Park satin Metal'
CORD='Park climbing rope'
SEAT='Park sling'
SEAM='Park grout'
YELLOW='Park yellow grip'
BLUE='Park blue grip'
PALETTE={MINT:'388789', JADE:'357464', SAGE:'78aa90', DUNE:'baa57e',
         BARK:'594d41',DARK:'263532', GREEN:'118064',LIME:'9ec824',
         WHITE:'e0e1d8',STEEL:'c8cace',SATIN:'868f8d',CORD:'b03435',
         SEAT:'292d2c',SEAM:'656158',YELLOW:'dca037',BLUE:'35709e'}
NORTH='Park • Playground 123'
MIDDLE='Park • 117th Street'
WALL='Park • Handball terrace'


def _rounded(a,b,x,y,r):
    return rect(a+r,b+r,x-r,y-r).buffer(r,quad_segs=6)


def _mat(m,shape,h=.036):
    """Clip the finish to each *drawn* terrain triangle. No duplicate
    collision plate and no skirt extending over an adjacent park walk."""
    x0,y0,x1,y1=shape.bounds
    yy,xx=np.mgrid[int(y0):ceil(y1),int(x0):ceil(x1)]
    pts=np.stack([xx.ravel(),yy.ravel()],-1)
    tiles=shp.polygons(np.vstack([pts[:,None,:]+delta for delta in
                       ([(0,0),(1,0),(0,1)],[(1,1),(0,1),(1,0)])]))
    parts=shp.get_parts(shp.intersection(tiles,shape))
    A=design()[-1]
    for part in parts[shp.area(parts)>.00015]:
        coords=np.array(part.exterior.coords)[:-1]
        points=np.column_stack([coords,sampler(A,*coords.T)+h])
        if not part.exterior.is_ccw:
            points=points[::-1]
        for j in range(2,len(points)):
            tri(m,points[0],points[j-1],points[j])


def _curve(m,pts,r,n=6,solid=False):
    for a,b in pairwise(pts):rod(m,a,b,r,n,solid)


def _post(x,y,h,m=STEEL,r=.055,z=None,solid=True):
    floor=grade(x,y)
    z=floor if z is None else z
    cone(m,x,y,floor-.14,r,r,z+h-floor+.14,8,solid)
    cone(DARK,x,y,floor+.032,1.72*r,1.49*r,.054,8)
    ball(m,x,y,z+h,r,r,r,7)


def _chute(x,y,z,a,reach,drop,enclosed=True,r=.436):
    """Rolled stainless steel tube into an open low trough, with collars.
    Construct the sections normal to the tangent, not stacked cylinders."""
    def point(d,u,h):return (x+d*cos(a)-u*sin(a),y+d*sin(a)+u*cos(a),z+h)
    def center(t):
        if enclosed:
            return np.interp(t,[0,.09,.21,.32,.81,.92,1],
                              [0,.048,.176,.32,.91,.99,1])*drop
        return drop*t*t*(3-2*t)
    def profile(t,phi):
        slope=atan2(center(min(1,t+.02))-center(max(t-.02,0)),
                    reach*(min(1,t+.02)-max(t-.02,0)))
        return point(t*reach-r*sin(slope)*cos(phi),r*sin(phi),
                     -center(t)-r*cos(slope)*cos(phi))
    for k in range(20):
        lo,hi=k/20,(k+1)/20
        full=enclosed and k<8
        left,right=(-10,10) if full else (-4,4)
        for j in range(left,right):
            p,q=j*pi/10,(j+1)*pi/10
            quad(STEEL,profile(lo,p),profile(lo,q),profile(hi,q),profile(hi,p))
        if k in ((0,4,8,20) if enclosed else (0,)):
            _curve(SATIN,[profile(lo,j*pi/10) for j in range(-10 if enclosed else -4,
                                                            11 if enclosed else 5)],.024,5)
        if not full:
            for j in (-4,4):
                rod(SATIN,profile(lo,j*pi/10),profile(hi,j*pi/10),.026,6)
        if k%2==0:
            rod(STEEL,profile(lo,0),profile(lo+.1,0),.047,6,True)
    _curve(SATIN,[profile(1,j*pi/10) for j in range(-4,5)],.036,6)
    for t in (.47,.9):
        u,v,w=profile(t,0)
        rod(SATIN,(u,v,grade(u,v)),(u,v,w),.059,6,True)


def _tower():
    # South end of the older children's mat. Retaining cheek and accessible
    # lower platform against the handball terrace, with a separate low slide.
    x,y=369.26,478.54
    z=-29.095
    box('CutStone',367.81,477.94,z-.649,15.48,6.58,1.298,collision=True)
    box('Sidewalk',367.81,477.94,z+.014,15.48,6.58,.028,collision=True)
    for j in range(10):
        box(SEAM,360.41+j*1.56,481.235,z-.472,.012,.012,.97)
    for a,b in [(360.19,362.37),(364.11,366.37),(368.52,375.39)]:
        for u in np.linspace(a,b,max(2,ceil(b-a)+1)):_post(u,481.017,1.032,STEEL,.044,z)
        for h in (.24,.972):rod(GREEN,(a,481.017,z+h),(b,481.017,z+h),.037,7)
    for u in (360.18,375.43):
        for v in np.linspace(475,481,5):_post(u,v,1.01,STEEL,.043,z)
        rod(GREEN,(u,475,z+.97),(u,481,z+.97),.033,7)
    # The spiral is low and wide, wrapping the mast once and a quarter.
    stops=48
    def at(t,r,h=0):
        a=pi+tau*1.22*(1-t)
        return (x+r*cos(a),y+r*sin(a),z+.117+2.704*t+h)
    for i in range(stops):
        u=i/stops;v=(i+1)/stops
        quad(BARK,at(u,.744),at(v,.744),at(v,2.007),at(u,2.007),True)
        for r in (.74,2.0):
            quad(GREEN,at(u,r,-.127),at(v,r,-.127),at(v,r,.126),at(u,r,.126))
            for h in (.216,1.058):
                rod(GREEN,at(u,r,h),at(v,r,h),.038,6)
            for f in (u,(u+v)/2):
                rod(GREEN,at(f,r,.119),at(f,r,1.048),.016,5)
            if i%6==0:
                px,py,pz=at(u,r)
                _post(px,py,1.24,STEEL,.073,pz)
                for h in (.163,1.04):cone(GREEN,px,py,pz+h,.104,.104,.072,7)
    for h in (.32,1.16,2.01,2.76):
        for a in np.linspace(0,tau,7)[:-1]:
            rod(GREEN,(x,y,z+h),(x+.79*cos(a),y+.79*sin(a),z+h),.049,6)
    _post(x,y,4.26,STEEL,.119,z)
    for v in (-.703,.703):
        _post(x-1.38+v,y,4.12,STEEL,.069,z)
    for r in (.53,.586):
        _curve(STEEL,[(x-1.38+r*cos(a),y,z+3.296+r*sin(a)) for a in np.linspace(0,tau,25)],.062)
    _chute(x-1.38,y+.034,z+3.296,pi*.486,6.47,3.576,True,.459)
    _chute(363.27,481.21,z+.376,pi*.55,2.57,.69,False,.513)
    for x0 in [362.32,364.09]:
        for j in range(4):
            ball('Ravine gneiss',x0,481.58+.601*j,z-.29-.221*j,.516,.744,.435,8)
    # Shallow stair down behind the platform, facing the cross path.
    for i in range(5):
        box('Granite',369.08,474.45-.39*i,z-.157*i-.145,3.091,.394,.32,collision=True)


def _net(x,y):
    z=grade(x,y)+.055
    _post(x,y,5.36,SATIN,.086,z)
    cone(STEEL,x,y,z+5.151,.135,.124,.159,8)
    # Six radiating stays, diamond rings and a low radial web. Rope is
    # intentionally nonblocking. The mast and anchors have physical feet.
    def node(i,j):
        a=tau*(i/12+.021*(j%2))
        t=j/6
        r=(.186+4.606*t**1.35)*(1 if i%2==0 else .781)
        return (x+r*cos(a),y+r*sin(a),z+.43+4.72*(1-t)**1.43+(.134 if i%2 else 0.))
    for i in range(12):
        a=tau*i/12
        _curve(CORD,[node(i,j) for j in range(7)],.026 if i%2==0 else .016,5)
        for j in range(1,7):
            p=node(i,j)
            rod(CORD,p,node(i+1,j),.017,5)
            if j>1:rod(CORD,p,node(i+1 if j%2 else i-1,j-1),.014,5)
            ball(SATIN,*p,.046,.046,.046,5)
        if i%2==0:
            u,v=x+5.18*cos(a),y+5.18*sin(a)
            _post(u,v,.177,SATIN,.085)
            anchor=(u,v,grade(u,v)+.151)
            rod(CORD,node(i,6),anchor,.023,6)
            rod(CORD,node(i,0),anchor,.024,6)


def _swing(x,y,angle=0,green=GREEN):
    z=grade(x,y)+.058
    f=Frame(x,y,z,angle)
    for u in (-3,0,3):
        for s in (-1,1):
            a,b,_=f.p(u,s*1.157,0)
            rod(STEEL,(a,b,grade(a,b)-.084),f.p(u,0,2.924),.061,8,True)
        ball(green,*f.p(u,0,2.853),.154,.138,.134,8)
    rod(green,f.p(-3.133,0,2.903),f.p(3.133,0,2.903),.074,9)
    for i,u in enumerate((-1.483,1.454)):
        for s in (-1,1):
            top=f.p(u+s*.51,0,2.89);base=f.p(u+s*.341,.083,.578)
            rod(DARK,top,base,.016,5)
            for t in np.linspace(0,1,10):
                rod(SATIN,f.p(u+s*(.51-.169*t)-.023,.083*t,2.89-2.312*t),
                    f.p(u+s*(.51-.169*t)+.023,.083*t,2.89-2.312*t),.011,5)
        if i==0:
            f.b(SEAT,u,.084,.56,.696,.31,.071)
        else:
            f.b(BLUE,u,.084,.529,.658,.591,.109)
            f.b(BLUE,u,.334,.868,.638,.116,.658)
            for s in (-1,1):f.b(BLUE,u+s*.29,.091,.686,.096,.58,.252)
            f.b(YELLOW,u,-.124,.702,.095,.14,.311)
            f.b(YELLOW,u,-.17,.837,.625,.082,.088)


def _small():
    # A separate transfer deck, a double chute and music/activity panels.
    x,y=320.41,526.08
    z=grade(x,y)
    box(SEAM,x,y,z+.309,4.043,3.04,.643,collision=True)
    for j in range(19):
        box('Oak',x+(j-9)*.211,y,z+.645,.203,3.024,.038)
    for side in (-1,1):
        for j in range(4):
            a=(j*.25+.5*(1-side))*pi/2
            b=((j+1)*.25+.5*(1-side))*pi/2
            rod(GREEN,(x-1.962,y+.738*cos(a),z+1.401+.476*sin(a)),
                (x-1.962,y+.738*cos(b),z+1.401+.476*sin(b)),.046,6)
        rod(GREEN,(x-1.962,y+side*.729,z+.686),(x-1.962,y+side*.729,z+1.445),.054,6)
    for u in (-1.92,-.746,.746,1.92):
        for v in (-1.436,1.436):_post(x+u,y+v,1.798,STEEL,.055,z)
    for v in (-1.434,1.434):
        rod(STEEL,(x-1.919,y+v,z+1.735),(x+1.919,y+v,z+1.735),.045,7)
        for j in range(18):
            u=x-1.845+j*.216
            if abs(u-x)<.723:continue
            rod(SATIN,(u,y+v,z+.673),(u,y+v,z+1.708),.018,5)
        box(GREEN,x,y+v,z+1.22,1.479,.084,.959)
        for j in range(5):
            ball((YELLOW,BLUE,STEEL,CORD,WHITE)[j],x-.523+.264*j,y+v*1.062,
                 z+1.207+.122*sin(j*1.53),.102,.058,.102,7)
    for v in (-.389,.389):_chute(x-1.988,y+v,z+1.044,pi,2.67,.529,False,.371)
    for v in (-.824,.824):
        for t in np.linspace(0,1,7):
            a=x+2.02+t*4.73
            _post(a,y+v,1.605-.578*t,STEEL,.034,z)
        rod(GREEN,(x+2,y+v,z+1.605),(x+6.754,y+v,z+1.014),.046,7)
    for j in range(18):
        t=j/18
        box('Oak',x+2.149+t*4.73,y,z+.64-.587*t,.266,1.591,.066,collision=True)
    _swing(319.935,510.65,pi*.5)


def _seat(x,y,a):
    f=Frame(x,y,grade(x,y),a)
    for u in (-.697,.697):
        f.b(DARK,u,0,.204,.069,.438,.635,True)
        rod(DARK,f.p(u,.176,.325),f.p(u,.283,.932),.034,6)
        rod(DARK,f.p(u,-.203,.484),f.p(u,-.225,.713),.026,5)
        rod(DARK,f.p(u,-.225,.713),f.p(u,.213,.713),.024,5)
    for j in range(5):
        f.b('Oak',0,-.229+j*.106,.507,1.83,.092,.047,True)
    for j in range(4):
        f.b('Oak',0,.183+j*.018,.596+j*.095,1.837,.052,.081)


def _sign(x,y,a,text):
    f=Frame(x,y,grade(x,y),a)
    for u in (-.589,.589):
        f.b(DARK,u,0,.971,.061,.073,2.28)
        f.b(SATIN,u,-.05,1.314,.114,.036,.042)
    f.b(DARK,0,0,1.709,1.231,.083,.673)
    f.b(JADE,0,-.049,1.709,1.164,.033,.603)
    _text(f,'NYC PARKS',0,-.069,1.831,.648,.097,WHITE,4)
    _text(f,text,0,-.069,1.592,1.019,.084,WHITE,4)


def _games(x,y,chess=False):
    z=grade(x,y)
    if chess:
        cone('Granite',x,y,z-.189,.209,.17,.931,8,True)
        box('CutStone',x,y,z+.798,.922,.922,.128,collision=True)
        for row in range(8):
            for col in range(8):
                box(DARK if (row+col)%2 else WHITE,x+(col-3.5)*.084,
                    y+(row-3.5)*.084,z+.865,.084,.084,.008)
        for s in (-1,1):
            _post(x+s*.84,y,.457,DARK,.081,z)
            box('CutStone',x+s*.84,y,z+.478,.426,.523,.128,collision=True)
    else:
        for s in (-1,1):
            box('Granite',x+s*.82,y,z+.327,.247,.923,.874,collision=True)
        box(JADE,x,y,z+.788,2.74,1.532,.103,collision=True)
        for side in (-1,1):
            box(WHITE,x,y+side*.74,z+.844,2.704,.027,.007)
            box(WHITE,x+side*1.345,y,z+.844,.026,1.49,.007)
        box(WHITE,x,y,z+.844,2.714,.017,.007)
        box(SATIN,x,y,z+.919,.046,1.692,.159)
        for j in range(34):box(DARK,x-.025,y-.82+j*.049,z+.918,.014,.018,.122)


def _climb(x,y):
    z=grade(x,y)+.063
    # Two lime hoops rising through the pale structural arch frames.
    for u in (-1.53,1.53):
        arch=[(x+u,y-2.302*cos(t),z+3.33*sin(t)) for t in np.linspace(0,pi,27)]
        _curve(WHITE,arch,.089,8,True)
        for v in (-2.302,2.302):_post(x+u,y+v,.236,SATIN,.113,z)
    for v,h in ((-.983,1.979),(.983,2.293)):
        ring=[(x+1.936*cos(a),y+v+.29*cos(a),z+h+.274*sin(a))
              for a in np.linspace(0,tau,29)]
        _curve(LIME,ring,.058,7)
        for u in (-1.28,1.28):_post(x+u,y+v,2.334,LIME,.061,z)
        for u in (-.748,0,.748):
            rod(SEAT,(x+u,y+v-.297,z+.323),(x+u,y+v+.316,z+h),.025,6)
            for j in range(3):
                rod(CORD,(x+u-.263,y+v-.263+.163*j,z+.519+.39*j),
                    (x+u+.262,y+v-.263+.163*j,z+.519+.39*j),.024,6)
    for j in range(8):
        a=.485+j*.307
        rod(STEEL,(x-1.52,y-2.302*cos(a),z+3.33*sin(a)),
            (x+1.52,y-2.302*cos(a),z+3.33*sin(a)),.035,7)


def _outdoor_gym():
    # The pale rectangular fitness pad is south of the game tables.
    for i in range(3):
        x=378.853
        y=116.853+i*3.666
        z=grade(x,y)
        _post(x,y,1.71,DARK,.116,z)
        for s in (-1,1):
            rod(LIME,(x,y,z+1.311),(x+s*.627,y,z+1.275),.041,6)
            rod(DARK,(x+s*.627,y,z+1.275),(x+s*.845,y,z+.509),.052,6)
            if i==0:
                cone(STEEL,x+s*.861,y,z+.461,.346,.359,.049,12)
                cone(LIME,x+s*.861,y,z+.501,.279,.279,.018,12)
            elif i==1:
                for j in (-1,1):
                    _curve(STEEL,[(x+s*.836,y+j*.246,z+.303),(x+s*1.12,y+j*.246,z+.276),
                                  (x+s*1.35,y+j*.246,z+1.59)],.034)
                    box(SEAT,x+s*1.14,y+j*.245,z+.284,.476,.207,.091)
            else:
                a=x+s*.811
                _curve(LIME,[(a+.34*cos(q),y,z+.994+.34*sin(q)) for q in np.linspace(0,tau,21)],.035,7)
                box(DARK,x+s*1.118,y,z+.476,.441,.491,.107,collision=True)
                _post(x+s*1.118,y,.411,STEEL,.052,z)
    for j in range(3):
        h=1.93+j*.265
        y=136.073+j*1.633
        for u in (373.645,375.403):_post(u,y,h,DARK,.064)
        z=grade(374.5,y)
        rod(LIME,(373.642,y,z+h),(375.405,y,z+h),.042,6)


def _wall(points,high=.626):
    """Rough-coursed schist with individually staggered exposed faces."""
    rng=Random(123)
    for (a,b),(c,d) in pairwise(points):
        span=hypot(c-a,d-b)
        n=max(1,round(span/1.53))
        angle=atan2(d-b,c-a)
        for i in range(n):
            u=(i+.5)/n
            x=a+u*(c-a);y=b+u*(d-b)
            z=grade(x,y)
            f=Frame(x,y,z,angle)
            w=span/n
            f.b(SEAM,0,0,high*.5-.317,w+.009,.389,high+.544,True)
            for j in range(4):
                breaks=[-.5*w,rng.uniform(-.276,.27)*w,.5*w]
                for l,r in pairwise(breaks):
                    h=(high+.191)*.25
                    m=rng.choice(('Schist','Ravine gneiss','Ravine granite','Ravine seam'))
                    f.b(m,(l+r)*.5,rng.uniform(-.013,.013),j*h+h*.5-.242,r-l-.021,
                        .432+rng.random()*.05,h-.016)
            f.b('Cap granite',0,0,high,w-.012,.522,.108,True)


def _railing(points,height=1.073):
    for (a,b),(c,d) in pairwise(points):
        span=hypot(c-a,d-b)
        n=ceil(span/2.17)
        u=(c-a)/n;v=(d-b)/n
        for i in range(n):
            x=a+u*i;y=b+v*i
            z=grade(x,y);h=grade(x+u,y+v)
            _post(x,y,height+.062,DARK,.043,z,False)
            for k in (.179,height-.041):
                rod(DARK,(x,y,z+k),(x+u,y+v,h+k),.023,5)
            for j in range(1,10):
                t=.1*j
                cone(DARK,x+t*u,y+t*v,z+t*(h-z)+.164,.016,.016,height-.085,5)


def _north():
    group(NORTH)
    # The post-renovation eastern play pad extends outside the 2011 OSM
    # playground outline. Its eastern boundary is visible in the orthophoto.
    pad=Polygon([(357.27,468.27),(372.14,468.21),(377.15,472.85),
                 (377.53,509.42),(375.61,513.65),(370.81,515.36),
                 (367.83,513.55),(367.43,506.72),(365.81,504.94),
                 (356.87,504.96),(353.46,501.66),(354.31,495.23),(358.14,492.56)])
    pad=pad.buffer(1.11).buffer(-1.11)
    _mat('Sidewalk',pad.buffer(1.15,quad_segs=3),.027)
    _mat(MINT,pad,.053)
    _mat(DUNE,pad.intersection(Point(352.96,500.86).buffer(7.665,quad_segs=10)),.066)
    _mat(JADE,Point(367.78,495.6).buffer(5.682,quad_segs=12),.066)
    _tower()
    _net(367.78,495.6)
    for a,b in ((355.47,499.57),(370.88,510.27)):
        for s in (-1,1):
            _post(a+s*.981,b,.927,STEEL,.05)
        z=grade(a,b)
        _curve(GREEN,[(a-.981,b,z+.912),(a-.716,b+.092,z+1.045),
                      (a+.712,b-.093,z+1.045),(a+.981,b,z+.912)],.043,7)
        for k in range(9):
            u=a-.523+k*.129
            rod((YELLOW,BLUE,CORD)[k%3],(u-.041,b-.123*(u-a),z+1.045),
                (u+.041,b-.123*(u-a),z+1.045),.111,8)
    _seat(356.51,507.46,.25)
    _seat(379.11,489.05,-pi/2)
    _seat(379.22,496.12,-pi/2)
    _railing([(357.1,469.18),(366.01,466.55),(376.84,468.7),(378.36,472.11),
              (378.38,484.36)])
    _railing([(378.61,502.13),(378.67,510.19),(375.48,514.31),(370.35,516.877)])
    _wall([(353.51,506.33),(358.94,506.19),(363.2,506.21)])
    _sign(378.541,500.067,pi/2,'PLAYGROUND 123')

    # Separate equipment and swing apron on the west side.
    small=Polygon([(312.8,518.57),(315.26,500.45),(324.25,500.95),(325.55,505.14),
                   (326.18,521.06),(331.07,524.18),(332.48,533.91),
                   (324.98,536.26),(317.04,533.33),(313.15,527.59)])
    _mat('Sidewalk',small.buffer(.903),.029)
    _mat(JADE,small,.051)
    _mat(MINT,Point(320.92,526.161).buffer(6.42),.068)
    _small()
    _seat(329.43,528.54,-pi/2)
    _seat(326.24,516.44,-pi/2)
    _wall([(328.44,508.01),(327.99,517.56),(327.47,521.03)])
    _railing([(314.56,505.88),(313.21,516.03),(312.01,520.63),(313.94,527.41)])

    # Wall shared by four OSM handball pads. Keep the other game artwork.
    group(WALL)
    z=grade(368.2,454.17)
    box('CutStone',368.45,454.167,z+2.284,16.501,.266,5.172,collision=True)
    for j in (0,1,2,3,4):box('Band',360.2+j*4.122,454.167,z+2.367,.032,.283,4.959)
    box('Cap granite',368.45,454.167,z+4.87,16.567,.328,.125)
    for h in (.921,2.112,3.313,4.482):
        box(SEAM,368.45,454.167,z+h,16.491,.277,.014)
    for i in range(6):
        cone(DARK,360.226+3.292*i,454.17,z+4.861,.041,.038,2.498,7)
    for j in range(12):
        rod(DARK,(360.226,454.17,z+4.906+j*.214),(376.688,454.17,z+4.906+j*.214),.012,4)


def _station():
    # NYC OTI 776134, a 1956 comfort station. Keep the surveyed envelope
    # and its existing city-shell collision. A restrained service elevation
    # hides the procedural apartment windows. Door trim and grilles inferred.
    x,y=371.73,124.756
    z=-28.31
    box('Granite',x,y,z+.135,6.463,6.586,.563)
    box('BrickRed',x,y,z+2.585,6.354,6.467,4.544)
    for h,w,d,t,m in [(3.717,6.439,6.517,.129,'Band'),(4.784,6.475,6.619,.168,'CutStone'),
                      (4.927,6.644,6.763,.152,'Ivory'),(5.026,6.763,6.879,.063,DARK)]:
        box(m,x,y,z+h,w,d,t)
    for i in range(4):
        f=Frame(x,y,z,i*pi/2)
        gap=-3.256 if i%2==0 else -3.201
        for u in (-2.602,-1.861,-1.12,-.374,.374,1.12,1.861,2.602):
            f.b(DARK,u,gap,4.226,.648,.137,.641)
            for j in range(5):
                f.b(SATIN,u,gap-.075,3.986+j*.106,.557,.043,.034)
        if i%2:continue
        f.b('CutStone',0,gap,2.849,2.953,.512,.163)
        f.b(DARK,0,gap-.038,1.365,1.783,.203,2.747)
        f.b(JADE,0,gap-.149,1.249,1.537,.043,2.426)
        for j in range(4):
            f.b(DARK,0,gap-.18,1.895+j*.131,1.335,.041,.064)
        f.b(SATIN,-.564,gap-.191,1.189,.039,.062,.391)
        f.b(DARK,0,gap-.09,3.251,2.716,.153,.559)
        _text(f,'NYC PARKS',0,gap-.17,3.245,1.833,.207,WHITE,3)


def _middle():
    group(MIDDLE)
    # Existing buildings at (371.7,124.7) and (341.1,511) are intentionally
    # left intact. Stay south of the 118th Street staircase and courts.
    mat=_rounded(372.93,132.33,382.58,146.67,2.51)
    _mat('Sidewalk',mat.buffer(.829),.026)
    _mat(SAGE,mat,.052)
    _mat(JADE,Point(377.752,143.139).buffer(3.489),.066)
    _mat(MINT,Point(378.902,136.606).buffer(3.415),.066)
    _climb(377.75,143.01)
    _swing(379.14,136.27,pi/2,LIME)
    _mat(MINT,_rounded(376.986,114.57,382.56,127.986,1.073),.045)
    _outdoor_gym()
    # The game tables sit in a separate hardscape bay. Keep the dark
    # outline clear of the path at its western corners.
    terrace=_rounded(375.72,147.16,382.58,155.74,1.049)
    _mat('Sidewalk',terrace,.047)
    _mat('Sidewalk',_rounded(375.85,113.91,383.11,128.51,1.48),.026)
    _games(379.84,149.83)
    for y in (152.42,154.29):
        _games(380.667,y,True)
    _seat(372.67,142.53,pi/2)
    _seat(372.56,137.17,pi/2)
    _seat(377.06,151.17,pi/2)
    _seat(377.07,154.13,pi/2)
    _wall([(382.291,150.78),(382.349,155.37),(382.178,162.32)])
    _railing([(382.247,146.42),(382.251,141.23),(382.32,132.22)])
    _sign(381.24,131.786,0,'MORNINGSIDE PARK')
    _station()
    # Clumps of sedges mark the curved edge of the planting pocket.
    from field import sprigs
    rng=Random(2021)
    for j in range(72):
        x=rng.uniform(370.27,371.52)
        y=rng.uniform(136.51,145.85)
        sprigs(x,y,grade(x,y),.183,.34,rng,n=8)
    for j in range(56):
        x=rng.uniform(381.56,382.86)
        y=rng.uniform(156.32,161.56)
        sprigs(x,y,grade(x,y),.18,.42,rng,n=7)


def refine(scene):
    scene['materials'].update({k:list(bytes.fromhex(v)) for k,v in PALETTE.items()})
    with _capture() as parts:
        _north()
        _middle()
    for m in parts.values():_weld(m,sharp=True)
    scene['meshes'].extend(parts.values())
    return scene
