"""Morningside Park streetball courts and the two southern infields.

Geometry only, without a second playing surface. The two basketball polygons
contain four differently sized courts. Layout from NYS orthoimagery and
Columbia Neighbors' 2021 photos. See output/thirty29/fields/README.md.
"""

from math import ceil, cos, hypot, pi, sin, tau

from shapely.geometry import Point

import geom
from landmarks import Frame
from park29 import design, grade
from stonework import _capture

WHITE = "Park court stripe"
CHALK = "Park infield chalk"
IRON = "Park post Steel"
NET = "Park mesh Iron"
ORANGE = "Park rim"
CORD = "Park net cord"
BAG = "Park canvas"
PALETTE = {WHITE:"f6f3e8",CHALK:"e3d9bc",IRON:"243336",NET:"53605e",
           ORANGE:"d95322",CORD:"d8d8ca",BAG:"fff6d6"}


def _flat(p):
    return (*p,grade(*p)+.019)


def _stripe(a,b,width=.073,material=WHITE):
    """Short strips follow the 1 m park grid even on the pitched sidelines."""
    x,y=a
    dx,dy=b[0]-x,b[1]-y
    d=hypot(dx,dy)
    if d<.001:
        return
    n=ceil(d/.323)
    u,v=dy*width/(2*d),-dx*width/(2*d)
    for i in range(n+1):
        p,q=x+dx*i/n,y+dy*i/n
        right=_flat((p+u,q+v))
        left=_flat((p-u,q-v))
        if i:
            geom.quad(material,last_r,right,left,last_l)
        last_r,last_l=right,left


def _arc(f,x,y,r,start=0,stop=tau,n=32,w=.073,material=WHITE):
    for i in range(n+1):
        a=start+(stop-start)*i/n
        p,q=cos(a),sin(a)
        outer=_flat(f.p(x+p*(r+w*.5),y+q*(r+w*.5),0)[:2])
        inner=_flat(f.p(x+p*(r-w*.5),y+q*(r-w*.5),0)[:2])
        if i:
            geom.quad(material,last_o,outer,inner,last_i)
        last_o,last_i=outer,inner


def _hoop(f):
    # f looks inward along -Y. Leave the clear parts of the backboard open,
    # with the edge frame, white target, support arms and stays in relief.
    f.cylinder(IRON,0,0,-.155,.112,.094,4.261,8,True)
    f.cylinder(IRON,0,0,.008,.159,.146,.145,8)
    f.cylinder(IRON,0,0,4.101,.12,.047,.096,8)
    for z in (3.164,4.075):
        f.b(IRON,0,-.636,z,.092,1.291,.081)
        for s in [-1,1]:
            f.r(IRON,(0,0,z),(s*.762,-1.263,z),.027,5)
    f.r(IRON,(0,0,2.469),(0,-1.127,3.174),.052,6)
    for s in [-1,1]:
        f.b(IRON,s*.894,-1.282,3.612,.057,.066,1.186)
        f.b(WHITE,s*.856,-1.321,3.612,.027,.017,1.134)
        f.b(WHITE,s*.289,-1.323,3.307,.049,.021,.456)
        f.b(IRON,s*.33,-1.298,3.307,.041,.041,.516)
    for h in (3.031,4.199):
        f.b(IRON,0,-1.284,h,1.829,.07,.051)
        f.b(WHITE,0,-1.327,h,1.762,.015,.033)
    for h in (3.102,3.519):
        f.b(WHITE,0,-1.323,h,.595,.021,.047)
    f.b(ORANGE,0,-1.414,3.05,.196,.197,.063)
    f.r(ORANGE,(0,-1.324,2.937),(0,-1.537,3.041),.024,5)
    def ring(a,r=.229,z=3.048):
        return (r*cos(a),-1.708+r*sin(a),z)
    for j in range(18):
        f.r(ORANGE,ring(j*tau/18),ring((j+1)*tau/18),.015,5)
    # The hanging net tapers before flaring slightly at the lower opening.
    for j in range(12):
        a=j*tau/12
        for s in [-1,1]:
            for k in range(4):
                def point(i,offset):
                    angle=a+i*s*pi/12+offset
                    return ring(angle,(.217,.187,.154,.126,.132)[i],3.036-i*.105)
                f.q(CORD,point(k,-.026),point(k+1,-.026),point(k+1,.026),point(k,.026))


def _court(x,y,length,width,angle,practice=False):
    """Local Y is the long axis. Short practice courts have only the key."""
    f=Frame(x,y,0,angle)
    half=length/2
    w=width/2
    def line(g,x0,y0,x1,y1):
        _stripe(g.p(x0,y0,0)[:2],g.p(x1,y1,0)[:2])
    if not practice:
        _arc(f,0,0,min(1.824,length*.073))
        line(f,-w,0,w,0)
    for turn in [0,pi]:
        g=f.wall(0,0,0,turn).wall(0,half,0)
        line(g,-w,0,w,0)
        line(g,w,0,w,-length)
        lane=1.688 if practice else 1.937
        r=min(6.274,w-.306)
        deep=4.79 if practice else 1.27+r-lane
        for s in [-1,1]:
            line(g,s*lane,0,s*lane,-deep)
            for j in range(4):
                v=-1.617-j*.854
                line(g,s*lane,v,s*(lane+(.324 if j==0 else .204)),v)
        line(g,-lane,-deep,lane,-deep)
        _arc(g,0,-deep,lane,pi,tau,16)
        if not practice:
            _arc(g,0,-1.27,r,pi,tau,68)
            for s in [-1,1]:
                line(g,r*s,0,r*s,-1.27)
        a,b,_=g.p(0,.443,0)
        _hoop(Frame(a,b,grade(a,b),g.a))


def _mesh(a,b,height,spacing=.187):
    """Open diamond ribbon net cut exactly to four sides of a fence."""
    x,y=a
    dx,dy=b[0]-x,b[1]-y
    length=hypot(dx,dy)
    z0,z1=grade(x,y),grade(*b)
    for sign in [-1,1]:
        for i in range(1,ceil((length+height)/spacing)):
            d=i*spacing
            t0,t1=max(0,d-height),min(d,length)
            if t1-t0<.028:
                continue
            def p(t,r):
                q=t/length
                h=d-t if sign==1 else height-d+t
                return (x+q*dx,y+q*dy,z0+(z1-z0)*q+h+r+.063)
            geom.quad(NET,p(t0,-.006),p(t1,-.006),p(t1,.006),p(t0,.006))


def _screen(path,height,routes,overhang=False):
    # Avoid putting even a narrow collision post into an adjacent park path.
    def pole(p):
        x,y=p
        z=grade(x,y)
        clear=all(line.distance(Point(p))>2.26 for line in routes)
        geom.cone(IRON,x,y,z-.18,.068,.059,height+.411,6,collision=clear)
        geom.cone(IRON,x,y,z+height+.205,.079,.04,.095,6)
    pole(path[0])
    for a,b in zip(path,path[1:]):
        x,y=a
        dx,dy=b[0]-x,b[1]-y
        d=hypot(dx,dy)
        n=ceil(d/3.618)
        prev=a
        for j in range(1,n+1):
            cur=(x+j*dx/n,y+j*dy/n)
            pole(cur)
            z0,z1=grade(*prev),grade(*cur)
            for h in [.098,height*.56,height+.078]:
                geom.rod(IRON,(*prev,z0+h),(*cur,z1+h),.041,5)
            _mesh(prev,cur,height,.143 if overhang else .212)
            if overhang:
                def lip(p,z):
                    return (p[0]+dy*.875/d,p[1]-dx*.875/d,z+height+.721)
                a1,b1=lip(prev,z0),lip(cur,z1)
                geom.rod(IRON,(*prev,z0+height),a1,.043,5)
                geom.rod(IRON,(*cur,z1+height),b1,.043,5)
                geom.rod(IRON,a1,b1,.04,5)
                for i in range(14):
                    t=i/14
                    u,v=prev[0]+dx*t/n,prev[1]+dy*t/n
                    z=z0*(1-t)+z1*t
                    q=lip((u,v),z)
                    geom.quad(NET,(u,v,z+height),(u,v,z+height+.017),
                              (*q[:2],q[2]+.017),q)
            prev=cur


def _diamond(home,angle,screen,routes):
    f=Frame(*home,0,angle)
    side=18.288
    def p(x,y):
        return f.p(x,y,0)[:2]
    def line(x,y,u,v,w=.093):
        _stripe(p(x,y),p(u,v),w,CHALK)
    for a,b in [(1,0),(0,1)]:
        line(0,0,a*21.68,b*21.68)
        line(a*side,b*side,side,side,.057)
    for u,v in [(side,0),(0,side),(side,side)]:
        x,y=p(u,v)
        f.b(BAG,u,v,grade(x,y)+.039,.391,.391,.092)
    _arc(f,0,0,2.365,0,tau,31,.067,CHALK)
    def plane(x,y):
        return _flat(p(x,y))
    f.q(BAG,plane(.0,.32),plane(-.184,.135),plane(.135,-.184),plane(.32,.0))
    f.t(BAG,plane(-.184,.135),plane(-.183,-.183),plane(.135,-.184))
    for s in [-1,1]:
        g=f.wall(0,0,0,-pi/4)
        for u,v,a,b in [(.411,-.753,1.324,-.753),(1.324,-.753,1.324,.891),
                         (1.324,.891,.411,.891),(.411,.891,.411,-.753)]:
            _stripe(g.p(u*s,v,0)[:2],g.p(a*s,b,0)[:2],.055,CHALK)
    _arc(f,9.145,9.145,1.962,0,tau,32,.073,CHALK)
    x,y=p(9.145,9.145)
    f.wall(9.145,9.145,grade(x,y),-pi/4).b(BAG,0,0,.029,.619,.171,.059)
    _screen(screen,3.715,routes,True)


def refine(scene):
    _,_,_,_,paths,_=design()
    routes=[line for _,_,line in paths]
    scene['materials'].update({m:list(bytes.fromhex(c)) for m,c in PALETTE.items()})
    with _capture() as details:
        # A full north-south court and two shorter practice areas, separated
        # by a fence with passages left clear at both ends.
        geom.group('Park • 165893400 basketball')
        _court(371.609,191.316,22.755,13.422,-.011)
        _court(371.751,209.546,12.256,7.419,-pi/2-.011,True)
        _court(371.843,218.279,12.256,7.419,-pi/2-.011,True)
        for path in [[(365.35,204.184),(378.361,204.035)],
                     [(364.345,180.22),(364.763,222.861),(378.719,222.689)],
                     [(379.497,220.121),(379.339,206.571)],
                     [(379.248,201.452),(379.06,181.187)],
                     [(376.493,179.009),(364.323,179.152)]]:
            _screen(path,3.64,routes)
        geom.group('Park • 165893402 basketball')
        _court(492.664,-274.639,18.587,12.587,-pi/2+.010)
        geom.group('Park • 165893405 ballfield')
        _diamond((502.125,-293.018),pi-.022,
                 [(496.424,-285.96),(503.13,-285.842),(509.853,-293.016),(509.919,-297.153)],routes)
        geom.group('Park • 165893412 ballfield')
        _diamond((438.417,-337.942),-pi/2+.017,
                 [(431.194,-343.035),(431.434,-336.079),(435.528,-331.946),(442.017,-331.837)],routes)
    scene['meshes'].extend(details.values())
    return scene
