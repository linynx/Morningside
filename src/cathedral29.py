"""Cathedral of St John the Divine, exterior, in Morningside survey metres.

See NYC LPC LP-2585 pp. 12–14 and Sarah Moses's exterior photographs,
2017 NYC LiDAR (9306), NYC footprint 1215074, and OSM way 271461243.
All relief, tracery, doors and glazing are geometry studies. No photographs
are mapped on the building. The two towers are deliberately unequal.
"""
from itertools import pairwise
from math import pi, tau, sin, cos, atan2, acos, hypot, sqrt
from random import Random
import numpy as np

import geom
from geom import group, quad, tri, box, rod, cone, ball
from landmarks import Frame
from stonework import _capture

# The long ridge turns very slightly to the north toward the apse.
Y = -329.08
X = 165.12
ANGLE = .0062
WEST = Frame(X, Y, 0, -pi/2+ANGLE)
BODY = Frame(X, Y, 0, ANGLE)
STONE='Limestone'
RIM='Columbia_IndianaLimestone'
FACET='Columbia_AgedLimestone'
CAP='CutStone'
GREY='Granite'
COAL='Garden slate'
TRIM='Garden shadow'
PANE='Cathedral Glass'
INK='Close recess'
COPPER='Crossing Copper'
BRONZE='Portal Bronze'
IRON='Close Iron'
BRASS='Rubbed Bronze'
SAND='Sand'
EAVE='Ash roof'
TARNISH='Tracery patina'
GLASS=('Nave Glass','Lancet Glass','Chancel Glass','Ruby Glass','Gold Glass')
GOTHIC='Cathedral • '
ROOF='Campus slate'


def ribbon(f,m,path,w,y):
    """Band in the local facade plane, mitred at joins."""
    def normal(a,b):
        dx,dz=b[0]-a[0],b[1]-a[1]
        d=hypot(dx,dz)
        return -dz/d,dx/d
    dirs=[normal(a,b) for a,b in pairwise(path)]
    sections=[]
    for i,(x,z) in enumerate(path):
        a,b=dirs[max(0,i-1)],dirs[min(len(dirs)-1,i)]
        scale=w*.5/max(.52,1+a[0]*b[0]+a[1]*b[1])
        u,v=(a[0]+b[0])*scale,(a[1]+b[1])*scale
        sections.append(((x-u,y,z-v),(x+u,y,z+v)))
    for (a,b),(c,d) in pairwise(sections):
        f.q(m,a,c,d,b)


def trace(f,x,z,profile,n=24):
    """Concentric exterior and reveal rings of an oculus."""
    for (r,y,m),(s,v,_) in pairwise(profile):
        for i in range(n):
            a,b=-i*tau/n,-(i+1)*tau/n
            p=(x+r*cos(a),y,z+r*sin(a))
            q=(x+r*cos(b),y,z+r*sin(b))
            t=(x+s*cos(b),v,z+s*sin(b))
            u=(x+s*cos(a),v,z+s*sin(a))
            if not r:
                f.t(m,p,t,u)
            else:
                f.q(m,p,q,t,u)


def rose(f,x,y,z,r,n=8,hero=False,petals=True):
    steps=n*(6 if hero else 3)
    trace(f,x,z,[(0,y,PANE),(r*.946,y,TRIM),(r*.95,y-r*.041,RIM),
                 (r*.996,y-r*.043,FACET),(r*1.022,y,None)],steps)
    def pol(a,k):
        return x+r*k*cos(a),z+r*k*sin(a)
    for i in range(n):
        a=tau*i/n
        b=pi/n
        if hero:
            # Each petal has its own leaded sectors. Outer leaves turn
            # between the main spokes rather than ending on the same ray.
            for j in range(4):
                t=a-b+b*.5*j
                for k,(lo,hi) in enumerate(((.155,.46),(.461,.757),(.759,.936))):
                    def pt(theta,frac):
                        u,v=pol(theta,frac)
                        return u,y-.019,v
                    glass=GLASS[(i%3+min(j,3-j)+2*k)%len(GLASS)]
                    f.q(glass,pt(t,lo),pt(t,hi),pt(t+.498*b,hi),pt(t+.498*b,lo))
                ribbon(f,IRON,[pol(t,.17),pol(t,.941)],.046,y-.033)
            for s in (-1,1):
                spec=[(.172,.32),(.305,.648),(.518,.852),(.685,.63),(.778,.026)]
                ribbon(f,RIM,[pol(a+b*s*t,c) for c,t in spec],.137,y-.143)
                branch=[(.494,1),(.687,.863),(.81,.34),(.927,.19)]
                ribbon(f,CAP,[pol(a+b*s*t,c) for c,t in branch],.114,y-.157)
                bud=[(.691,1),(.76,.729),(.868,.714),(.94,.99)]
                ribbon(f,RIM,[pol(a+b*s*t,c) for c,t in bud],.103,y-.144)
                u,v=pol(a+.71*b*s,.847)
                f.sphere(RIM,u,y-.15,v,.092,n=5)
        else:
            ribbon(f,RIM,[pol(a,.14),pol(a,.97)],r*.067,y-r*.026)
            if petals:
                path=[pol(a+t*b,d) for t,d in ((0,.527),(.346,.79),(1,.907),(1.654,.79),(2,.527))]
                ribbon(f,CAP,path,r*.062,y-r*.029)
    c=.161*r
    trace(f,x,z,[(0,y-.053,GLASS[1]),(c,y-.053,RIM),(c*1.17,y-.07,None)],min(36,steps))


def arch(f,x,spring,r,h,profile,n=8,base=None,fill=None):
    """Two-centred pointed arch. Sweep mouldings in depth around both arcs."""
    shift=(h*h-r*r)/(2*r)
    radius=r+shift
    rows=[]
    for off,depth,mat in profile:
        R=radius+off
        span=acos(shift/R)
        row=[]
        for j in range(-n,n+1):
            a=span*(1-abs(j)/n)
            row.append((x+(-1 if j<0 else 1)*(R*cos(a)-shift),
                        depth,spring+R*sin(a)))
        if rows:
            old=rows[-1]
            for j in range(2*n):
                f.q(previous,old[j],old[j+1],row[j+1],row[j])
        if base is not None and rows:
            for i in [0,-1]:
                a,b=rows[-1][i],row[i]
                aa=(a[0],a[1],base)
                bb=(b[0],b[1],base)
                if i==0:f.q(previous,aa,a,b,bb)
                else:f.q(previous,bb,b,a,aa)
        previous=mat
        rows.append(row)
    if fill:
        for a,b in pairwise(rows[0]):
            f.t(fill,(x,profile[0][1],spring),b,a)
        if base is not None:
            f.panel(fill,x,profile[0][1],(base+spring)*.5,r*2,spring-base)
    return rows[-1]


def window(f,x,z,y,r,top,*,single=False,blind=False,fine=False):
    h=r*(1.34 if single else 1.445)
    spring=top-h
    d=min(.206,r*.102)
    profile=[(0,y-.018,TRIM),(.44*d,y-.8*d,FACET),
             (.74*d,y-1.3*d,RIM),(1.36*d,y-1.28*d,GREY),(1.56*d,y,None)]
    arch(f,x,spring,r,h,profile,8 if fine else 5,z,INK if blind else PANE)
    f.b(CAP,x,y-d*.68,z-.04,r*2+d*3.21,d*1.89,.17)
    if blind:return
    if single:
        f.panel(IRON,x,y-.051,(spring+z)*.5,.046,spring-z)
        for i in range(1,4):
            f.panel(TRIM,x,y-.047,z+(spring-z)*i/4,1.96*r,.047)
        return
    for s in [-1,1]:
        u=x+s*.481*r
        high=spring-.151*r
        arch(f,u,high,.446*r,.603*r,[(0,y-.05,RIM),(.061*r,y-d*.63,None)],
             6 if fine else 4,z,GLASS[int(abs(x+s*2.13))%3])
        f.panel(IRON,u,y-.083,(z+high)*.5,.052,high-z)
        count=9 if fine else 5
        for j in range(1,count):
            f.panel(IRON,u,y-.081,z+j*(high-z)/count,.86*r,.045)
        if fine:
            for k in [-1,1]:
                f.panel(IRON,u+k*.228*r,y-.082,(z+high)*.5,.028,high-z)
    f.b(RIM,x,y-.093,(spring+z)*.5,.087*r,.144,spring-z)
    rose(f,x,y-.13,spring+.702*r,.531*r,8 if fine else 6,petals=fine)


def relief(f,x,y,z,h):
    """A small draped figure within an architectural niche."""
    f.b(FACET,x,y,z+.049*h,.286*h,.235*h,.098*h)
    f.cylinder(CAP,x,y,z-.031*h,.088*h,.166*h,h*.072,8)
    shift=sin(x*33.21)*.024
    f.cylinder(RIM,x,y,z+.078*h,.114*h,.083*h,.479*h,9)
    f.cylinder(CAP,x,y,z+.553*h,.098*h,.124*h,.187*h,9)
    f.cylinder(FACET,x,y,z+.731*h,.128*h,.045*h,.053*h,8)
    f.sphere(RIM,x+shift,y-.023*h,z+.858*h,.069*h,.073*h,.092*h,9)
    f.sphere(FACET,x+shift,y+.004*h,z+.893*h,.074*h,.077*h,.071*h,7)
    f.sphere(RIM,x+shift,y-.092*h,z+.852*h,.017*h,.021*h,.027*h,6)
    for k in [-1,1]:
        f.r(RIM,(x+.104*k*h,y,z+.725*h),(x+.126*k*h,y-.031*h,z+.505*h),.042*h,6)
        f.r(CAP,(x+.126*k*h,y-.031*h,z+.505*h),(x-.006*k*h,y-.115*h,z+(.614+.031*k)*h),.037*h,6)
        f.r(CAP,(x+.058*k*h,y-.067*h,z+.514*h),(x+.078*k*h,y-.108*h,z+.128*h),.021*h,5)
        f.r(FACET,(x+.029*k*h,y-.081*h,z+.458*h),(x+.04*k*h,y-.113*h,z+.127*h),.016*h,4)
        f.r(FACET,(x+.081*k*h,y-.033*h,z+.738*h),(x+.068*k*h,y-.089*h,z+.573*h),.023*h,5)


def tablet(f,x,y,z,seed):
    """Tiny tableaux set in the sixty door panels. Different numbers of
    robed figures, halos and gestures suggest the bronze's narrative relief."""
    rng=Random(seed)
    for u in [-.198,.198]:
        f.b(BRASS,x+u,y,z,.015,.023,.861)
    for v in [-.435,.435]:f.b(BRASS,x,y,z+v,.411,.023,.015)
    count=rng.choice([1,2,2,3])
    for i in range(count):
        a=x+(i-(count-1)*.5)*(.337/count)
        t=z-.266+rng.uniform(-.063,.052)
        h=rng.uniform(.28,.476)+(.127 if i==0 else 0)
        r=.108/count+.017
        f.cylinder(BRASS,a,y,t,r*.947,r*.646,h*.766,6)
        f.sphere(BRASS,a,y,t+h*.865,.042,.039,.057,6)
        for k in [-1,1]:
            b=(a+k*r*.45,y-.016,t+h*.646)
            c=(a+k*r*.964,y-.023,t+h*rng.uniform(.376,.866))
            f.r(BRASS,b,c,.019,4)
            f.r(BRASS,c,(a+k*r*.628,y-.064,t+h*rng.uniform(.46,1.04)),.016,4)
        if i==0:f.sphere('Amber Bronze',a,y+.018,t+h*.876,.071,.017,.071,6)
    for j in range(3):
        v=z-.34+j*.041
        f.stroke(BRASS,x-.159,v,x+.151,v+rng.uniform(-.046,.04),y-.029,.019)
    if seed%2:
        for side in [-1,1]:
            f.stroke('Amber Bronze',x+.183*side,z+.184,x,z+.384,y-.024,.019)
            f.stroke('Amber Bronze',x+.161*side,z+.187,x,z+.342,y-.024,.012)


def spire(f,x,y,z,h,w,rich=False):
    """Crocketed stone pinnacle, without a point-degenerate top cone."""
    f.b(TRIM,x,y,z+.036*h,w*1.32,w*1.32,.072*h)
    f.b(FACET,x,y,z+.173*h,w,w,.253*h)
    f.b(COAL,x,y,z+.306*h,w*1.16,w*1.16,.045*h)
    f.cylinder(TARNISH,x,y,z+.325*h,w*.634,w*.064,h*.609,8)
    f.cylinder(FACET,x,y,z+.926*h,w*.112,w*.09,h*.068,6)
    for j in range(1,6 if rich else 4):
        t=j/(6 if rich else 4)
        r=w*(.668-.526*t)
        hh=z+h*(.322+.574*t)
        f.cylinder(TRIM,x,y,hh,r*.812,r,.022*h,6)
        if rich:
            for a in [0,pi*.5,pi,pi*1.5]:
                u=x+cos(a)*r
                v=y+sin(a)*r
                f.r(FACET,(u,v,hh),(u+.109*w*cos(a),v+.109*w*sin(a),hh+.043*h),.091*w,4)
    if rich:
        for s in [-1,1]:
            f.b(CAP,x+.433*w*s,y-.424*w,z+.178*h,.151*w,.161*w,.244*h)
            f.cylinder(TRIM,x+.433*w*s,y-.424*w,z+.285*h,.132*w,.032*w,.137*h,5)


def gable(f,x,y,z,r,h,mat=STONE,rich=False):
    f.t(mat,(x-r,y,z),(x+r,y,z),(x,y,z+h))
    for s in (-1,1):
        f.r(CAP,(x+s*r,y-.06,z),(x,y-.06,z+h),.126 if rich else .086,5)
        f.r(TRIM,(x+s*r,y-.107,z+.122),(x,y-.107,z+h+.122),.077,5)
        if rich:
            for j in range(1,13):
                t=j/13
                u=x+r*(1-t)*s
                a=z+t*h+.196
                f.r(FACET,(u,y-.116,a),(u+.104*s,y-.151,a+.198),.086,5)
    if rich:
        rose(f,x,y-.076,z+.296*h,.139*r,6)
        for s in [-1,1]:
            trace(f,x+s*.28*r,z+.132*h,[(0,y-.094,TRIM),(.23,y-.094,CAP),(.32,y-.146,None)],8)


def door(f,x,y,z,w,h,bronze=False):
    # Teak and iron at the flanks. Fifteen individually framed relief
    # panels per central bronze leaf.
    f.b(INK,x,y+.034,z+h/2,w+.277,.179,h+.155,True)
    for side in [-1,1]:
        p=x+side*w*.249
        f.b(BRONZE if bronze else 'Close teak',p,y-.095,z+.5*h,.484*w,.131,h-.024)
        for j in range(5):
            v=z+(j+.5)*h*.2
            if bronze:
                for i in [-1,0,1]:
                    a=p+i*.151*w
                    f.b(TRIM,a,y-.181,v,.143*w,.055,h*.185)
                    f.b(BRONZE,a,y-.215,v,.125*w,.04,h*.17)
                    tablet(f,a,y-.238,v,int(a*1100+v*31))
            else:
                f.b(IRON,p,y-.175,v,w*.46,.044,.064)
                for i in range(-2,3):f.sphere(BRASS,p+.083*w*i,y-.199,v,.033,n=5)
        for k in [-1,1]:
            f.b(IRON,p+k*w*.228,y-.194,z+h*.5,.063,.062,h)
        f.b(BRASS,x+side*.106,y-.244,z+1.128,.042,.086,.459)
    f.b(RIM,x,y-.057,z+h+.204,w+.297,.338,.323)
    f.b(TRIM,x,y-.149,z+h+.35,w+.415,.257,.084)


def portal(f,x,r,spring,height,depth,center=False,side=False):
    """Compound jambs and archivolts around a genuinely recessed doorway."""
    z=.093
    width=3.63 if center else 2.92 if side else 2.53
    dh=5.48 if center else 4.67 if side else 4.067
    if center or side:
        for sign in (-1,1):
            door(f,x+sign*(width*.5+.312),-.267,z,width,dh,center)
            arch(f,x+sign*(width*.5+.312),z+dh+.51,width*.51,width*.693,
                 [(0,-.263,FACET),(.143,-.41,RIM),(.241,-.46,None)],8,fill=GREY)
        f.cylinder(CAP,x,-.59,z,.488,.301,dh+.53,10)
        f.cylinder(RIM,x,-.59,z,.539,.471,.739,10)
        relief(f,x,-.898,z+2.44,2.45 if center else 2.03)
        for i in range(5):
            a=dh+.16*i
            f.cylinder((RIM,FACET)[i%2],x,-.59,a,.39+.025*i,.441+.027*i,.156,8)
        rose(f,x,-.331,spring+height*.362,1.67 if center else 1.31,7)
    else:
        door(f,x,-.177,z,width,dh)
        arch(f,x,z+dh+.527,1.383,1.695,[(0,-.26,FACET),(.19,-.422,None)],7,fill=GREY)
    inner=r*(.684 if not side else .706)
    prof=[]
    count=6 if center else 5 if side else 4
    for j in range(count):
        t=j/count
        step=(r-inner)/count
        offs=j*step
        y=-.15-depth*t
        prof.extend([(offs,y,FACET),(offs+.27*step,y-.093,RIM),
                     (offs+.63*step,y-.142,CAP),(offs+.74*step,y-.171,TRIM)])
        for k in (-1,1):
            col=x+k*(inner+offs+.054)
            f.cylinder(RIM,col,y-.104,z,.42*step,.41*step,spring-z,8)
            for a,b,scale in [(z,.412,.831),(z+.439,.202,.719),
                              (spring-.382,.241,.611),(spring-.151,.151,.882)]:
                f.cylinder(FACET,col,y-.104,a,scale*step,(scale+.091)*step,b,7)
    prof.append((r-inner,-depth-.15,None))
    contour=arch(f,x,spring,inner,height-(r-inner),prof,16,z)
    # Spandrel actually follows the arch's outer contour, leaving an
    # unobstructed view of both the revealed walls and the doors.
    high=max(t[2] for t in contour)
    for a,b in pairwise(contour):
        aa=(a[0],a[1],high+.205)
        bb=(b[0],b[1],high+.205)
        f.q(STONE,a,b,bb,aa)
    if center or side:
        # Archivolt bead courses run up the same two-centred curves as
        # the deep reveal. The small screen relief sits behind the columns.
        for j in range(count):
            delta=(r-inner)/count
            v=-.15-depth*j/count-.184
            shift=((height-r+inner)**2-inner**2)/(2*inner)
            R=inner+shift+(j+.542)*delta
            span=acos(shift/R)
            for k in [-1,1]:
                for q in range(23):
                    a=span*(q+.5)/23
                    u=x+k*(R*cos(a)-shift)
                    p=spring+R*sin(a)
                    f.sphere(FACET if (q+j)%3 else GREY,u,v,p,.104,.105,.103,6)
                    if j%2:
                        f.stroke(RIM,u-.11,p-.1,u+.104,p+.104,v-.076,.047)
                        f.stroke(RIM,u-.11,p+.104,u+.104,p-.1,v-.077,.047)
        for k in [-1,1]:
            a=x+k*(width*.5+.312)
            b=z+dh+.477
            for i in range(-2,3):
                relief(f,a+i*width*.149,-.454,b,1.425-abs(i)*.265)
            for i in range(14):
                u=a+width*((i+.5)/14-.5)
                f.sphere(RIM,u,-.512,b-.23,.078,.068,.078,6)
            for i in [-1,1]:
                arch(f,a+i*.445*width*.5,b+.433,.468*width*.5,.28*width,
                     [(0,-.496,GREY),(.124,-.533,RIM),(.184,-.51,None)],6)
        if center:
            relief(f,x,-.643,spring+height*.362-1.281,2.172)
            for k in [-1,1]:
                f.r(RIM,(x,-.735,10.251),(x+.93*k,-.716,10.423),.092,6)
    for k in (-1,1):
        u=x+k*(r+.136)
        f.b(STONE,u,-(depth+.15)*.5,(high+z)*.5,.289,depth+.162,high-z+.41)
        if center or side:
            for j in range(4):
                t=j/4
                a=x+k*(inner+(r-inner)*t-.093)
                b=-.56-depth*t
                f.b(CAP,a,b,.543,.674,.831,1.035)
                f.b(RIM,a,b,1.045,.776,.858,.16)
                relief(f,a,b,1.106,2.826 if center else 2.37)
    if center or side:
        # A separate triangular backing leaves the archivolts in relief.
        peak=high+4.157 if center else high+3.248
        y=-depth-.172
        gable(f,x,y-.018,high+.197,r+.28,peak-high-.197,RIM,True)
        if center:
            f.b(FACET,x,y,peak+1.59,.215,.275,3.94)
            f.b(FACET,x,y,peak+2.54,2.456,.27,.186)
            relief(f,x,y-.095,peak+.163,2.658)
        else:relief(f,x,y,peak,1.61)


def courses(f,x,y,w,z0,z1,seed,deep=False):
    """Alternating lengths of ashlar and a darker course at each ledge."""
    rng=Random(seed)
    n=max(1,round((z1-z0)/.614))
    dz=(z1-z0)/n
    for j in range(n):
        z=z0+(j+.5)*dz
        left=x-w/2
        right=x+w/2
        while left<right-.002:
            length=rng.uniform(.784,1.631)
            if right-left<length+.353:length=right-left
            col=rng.choice([STONE,CAP,FACET,STONE,CAP,STONE,RIM,GREY])
            if deep and rng.random()<.48:col=FACET
            f.panel(col,left+length*.5,y,z,length-.022,dz-.022)
            left+=length


def arcades(f,x,y,z,w,n,tall=3.12):
    step=w/n
    f.b(TRIM,x,y+.126,z+tall/2,w,.308,tall)
    f.b(FACET,x,y-.127,z-.091,w+.174,.511,.182)
    f.b(COAL,x,y-.208,z+tall+.141,w+.202,.615,.266)
    for j in range(n):
        a=x-w*.5+step*(j+.5)
        r=.421*step
        arch(f,a,z+tall-r*1.513,r,r*1.267,[(0,y-.058,GREY),(.07,y-.224,CAP),
              (.154,y-.233,None)],4,z,INK)
        f.b(RIM,a-.482*step,y-.206,z+.419*tall,.132,.244,.845*tall)
        for k in [-1,1]:
            f.stroke(CAP,a+k*.398*step,z+.612*tall,a+k*.186*step,z+.777*tall,y-.208,.081)


def west_pier(f,u,edge=False):
    w=2.306 if edge else 1.782
    for lo,hi,d in [(-3.,2.917,4.327),(2.917,12.55,4.155),
                    (12.55,17.33,3.841),(17.33,23.12,2.764),
                    (23.12,36.831,1.866),(36.831,42.733,1.645)]:
        f.b(FACET,u,.465-d*.5,(lo+hi)/2,w,.93+d,hi-lo,lo<4)
        courses(f,u,-d-.012,w,max(lo,-.61),hi,int(199+hi*4+u))
        for side in [-1,1]:
            f.b(RIM,u+side*(w/2-.086),-d+.16,(lo+hi)/2,.162,.368,hi-lo)
        f.b(TRIM,u,-d*.5,hi-.105,w+.169,d+.353,.208)
        f.b(CAP,u,-d*.5,hi+.083,w+.253,d+.394,.166)
    spire(f,u,-3.356,17.225,11.042,1.192,True)
    f.panel(COAL,u,-4.022,15.366,1.14,3.014)
    if u< -13:relief(f,u,-4.069,13.921,2.829)
    for sign in [-1,1]:
        f.cylinder(CAP,u+.59*sign,-4.14,12.48,.117,.087,4.574,7)
        spire(f,u+.593*sign,-4.136,16.814,3.361,.266)
    for t in (.963,3.198,5.266):
        f.b(TRIM,u,-4.188,t,w+.13,.228,.141)
    if not edge:
        window(f,u,28.03,-1.881,.41,35.292,single=True,blind=True)
        spire(f,u,-1.569,39.383,4.62,.736)


def west():
    group(GOTHIC+'West front')
    f=WEST
    # Upper envelope is set back. A separate lower core closes the church
    # behind the five portals so the reveals have full physical depth.
    f.b(FACET,0,7.277,4.164,55.293,14.494,15.748,True)
    f.b(STONE,0,7.222,27.017,55.522,14.444,30.127)
    for u,r,spring,h,d in [(0,6.306,7.151,8.837,3.504),
                            (-21.443,5.681,6.876,7.756,3.28),(21.443,5.681,6.876,7.756,3.28),
                            (-11.277,2.637,5.718,3.528,2.681),(11.277,2.637,5.718,3.528,2.681)]:
        portal(f,u,r,spring,h,d,center=u==0,side=abs(u)>15)
    for sign in (-1,1):
        for u in (7.331,15.058,28.159):west_pier(f,sign*u,edge=u>27)
        x=sign*11.277
        f.b(STONE,x,-1.361,12.36,5.948,2.801,6.059)
        courses(f,x,-2.777,5.854,9.981,15.343,24+sign)
        for u in [-1,1]:
            f.b(CAP,x+u*2.87,-1.373,4.596,.443,2.863,10.802,True)
        f.b(TRIM,x,-1.489,14.468,6.285,3.026,.365)
        for j in range(14):
            f.b(RIM,x+(j-6.5)*.408,-2.976,14.193,.195,.217,.296)
        arcades(f,x,-.319,15.583,5.824,4,3.717)
        window(f,x,20.127,-.054,2.71,35.079,fine=True)
        rose(f,x,-.079,38.581,1.536,8)
        u=sign*21.443
        arcades(f,u,-.42,16.358,10.659,6,3.149)
        for v in [-2.307,2.307]:
            window(f,u+v,20.146,-.059,2.132,34.982,single=True,blind=True)
            window(f,u+v,27.917,-.132,.468,34.017,single=True)
            # The narrow lancets sit in two recessed fields of grey stone.
            courses(f,u+v,-.111,4.219,20.146,27.895,int((u+v)*41),True)
            h=34.982-2.132*1.34
            arch(f,u+v,h,2.116,2.789,[(0,-.094,FACET),(.014,-.095,None)],7,27.881,FACET)
            if sign<0:window(f,u+v,37.201,-.039,.239,40.572,single=True)
            else:
                for k in (-1,1):window(f,u+v+k*.654,37.389,-.038,.458,40.772,single=True)
        courses(f,u,-.021,11.266,35.484,42.086,53+sign)
    for lo,hi,m,d in [(12.15,12.39,FACET,.158),(16.427,16.713,RIM,.465),
                      (19.761,20.079,COAL,.498),(35.763,36.148,TRIM,.439),
                      (36.151,36.366,RIM,.526),(42.062,42.852,FACET,.595)]:
        for s in (-1,1):
            f.b(m,s*17.69,-d*.5,(lo+hi)/2,20.965,d+.119,hi-lo)
    arcades(f,0,-.411,16.937,12.91,8,3.108)
    for s in [-1,1]:
        courses(f,s*11.252,-.034,5.651,20.126,42.182,189+s)
    # Forty-foot great rose and the deep blind pointed arch surrounding it.
    arch(f,0,30.186,6.371,9.366,[(0,-.05,FACET),(.192,-.324,CAP),
        (.326,-.442,RIM),(.473,-.476,TRIM),(.539,-.526,CAP),(.728,-.552,None)],20,20.397,STONE)
    rose(f,0,-.553,27.979,6.096,12,True)
    for s in (-1,1):
        rose(f,s*4.818,-.225,37.96,1.297,6)
    for j in range(-4,5):
        courses(f,j*1.764,-.136,1.749,43.094,52.421-abs(j)*2.272,192+j)
    f.b(COAL,0,-.304,42.216,15.629,.716,.427)
    f.b(CAP,0,-.312,42.565,15.77,.77,.338)
    for j in range(31):
        f.b(RIM,(j-15)*.487,-.596,41.967,.276,.271,.414)
    gable(f,0,-.066,42.633,8.573,11.04,GREY)
    for j in [-2,-1,0,1,2]:
        window(f,j*2.159,43.277,-.167,.617,46.73-abs(j)*.567,single=True)
    rose(f,0,-.266,48.922,1.396,8)


def towers():
    group(GOTHIC+'Narthex towers')
    f=WEST
    for side in [-1,1]:
        x=21.433*side
        h=43.661 if side<0 else 54.242
        f.b(STONE,x,7.105,(h-4)/2,14.104,14.102,h+4,True)
        # A rectangular unfinished crown on the taller southern tower.
        if side>0:
            for face in (f.wall(x,.036,0),f.wall(x,14.177,0,pi),
                         f.wall(x+7.08,7.095,0,pi*.5),f.wall(x-7.08,7.095,0,-pi*.5)):
                courses(face,0,-.069,11.355,43.023,54.162,131)
                for j in (-1,0,1):
                    window(face,j*2.221,43.728,-.076,.742,51.666-abs(j)*1.219,single=True)
                face.b(FACET,0,0,53.45,13.829,.613,.527)
                for k in [-1,1]:
                    face.b(RIM,4.823*k,-.118,53.701,.91,.802,11.339)
        for u in [-1,1]:
            for v in [-1,1]:
                a=x+u*6.253
                b=7.143+v*6.272
                peak=60.313 if side>0 else 43.731
                f.b(FACET,a,b,peak*.5,2.482,2.271,peak)
                f.b(RIM,a+u*.949,b,.51*peak,.973,3.246,.976*peak)
                for k in (11.469,17.465,21.306,36.117,42.543,51.96):
                    if k<peak:f.b(TRIM,a,b,k,2.957,2.846,.276)
                f.b(CAP,a,b,peak-.184,2.831,2.491,.345)
        g=f.wall(x+side*7.058,7.125,0,side*pi/2)
        courses(g,0,-.026,12.48,-2.445,16.18,143)
        courses(g,0,-.031,12.48,20.146,42.533,159)
        window(g,0,2.668,-.043,3.626,15.332,fine=True)
        arcades(g,0,-.249,16.351,10.93,6)
        for j in [-1,1]:
            window(g,j*2.356,20.713,-.059,2.084,34.545,single=True,blind=True)
            arch(g,j*2.356,31.753,2.079,2.776,[(0,-.094,FACET),(.014,-.095,None)],7,20.714,FACET)
            window(g,j*2.356,28.145,-.173,.477,33.741,single=True)
        back=f.wall(x,14.194,0,pi)
        for i in (-1,1):
            window(back,i*2.429,26.238,-.031,1.717,34.281,single=True)
        for z in [2.39,16.166,19.818,35.776,42.291]:
            g.b(TRIM,0,-.071,z,14.147,.454,.266)
            g.b(RIM,0,-.099,z+.218,14.152,.511,.146)
        for v in [-4.891,4.891]:
            g.b(FACET,v,-.462,15.649,1.432,.957,34.832,True)
            spire(g,v,-.569,32.986,6.211,.933)
        f.b(ROOF,x,7.107,h+.034,13.911,13.876,.1)
        if side<0:
            for z in (-1,1):f.b(GREY,x,7.047+z*6.053,h+.328,13.248,.553,.674)


def gabled_roof(f,start,end,r,z,h,mat,seams=0):
    for sign in [-1,1]:
        a=(start,sign*r,z)
        b=(end,sign*r,z)
        c=(end,0,z+h)
        d=(start,0,z+h)
        f.q(mat,*((a,b,c,d) if sign<0 else (a,d,c,b)))
        if seams:
            for i in range(seams):
                x=start+(end-start)*(i+.5)/seams
                f.r(COAL,(x,sign*r,z+.018),(x,0,z+h+.018),.034,4)
    for x in (start,end):
        pts=[(x,-r,z),(x,r,z),(x,0,z+h)]
        f.t(FACET,*(pts[::-1] if x==start else pts))
    f.b(COAL,(start+end)*.5,0,z+h,end-start,.261,.167)


def flying(f,x,strong):
    """Arched bridges with open air below the web and stepped outboard piers."""
    w=1.895 if strong else 1.083
    f.b(FACET,x,-.626,16.111,w,1.34,36.514,True)
    for z in (2.357,16.451,23.235,28.313,34.229):
        f.b(GREY,x,-.718,z,w+.173,1.573,.349)
        f.b(CAP,x,-.746,z+.209,w+.241,1.636,.135)
    f.b(FACET,x,4.762,26.322,w*.94,1.849,20.984)
    f.b(STONE,x,6.295,37.076,w,1.978,6.714)
    spire(f,x,5.964,40.118,11.866 if strong else 6.918,w*.712,strong)
    spire(f,x,-.535,34.388,4.866,.717)
    for lo,hi,bottom,rise in [(.028,4.844,28.475,7.382),(5.582,12.919,36.784,4.423)]:
        for i in range(9):
            def span(j,sign,upper):
                t=j/9
                v=lo+(hi-lo)*t
                z=bottom+(t*rise+1.446 if upper else (sqrt(max(0.,1-(1-t)**2))*.499+t*.501)*rise-.712)
                return x+sign*w*.346,v,z
            for sign in [-1,1]:
                p=span(i,sign,False),span(i+1,sign,False),span(i+1,sign,True),span(i,sign,True)
                f.q(FACET,*(p if sign==1 else p[::-1]))
            f.q(CAP,span(i,-1,True),span(i,1,True),span(i+1,1,True),span(i+1,-1,True))
            f.q(TRIM,span(i,-1,False),span(i+1,-1,False),span(i+1,1,False),span(i,1,False))


def nave():
    f=BODY
    group(GOTHIC+'Nave and side chapels')
    # Lidar puts the repeating piers at campus x 186.9, 195.9,
    # 205.0, 214.1, 223.2, 232.3, and 241.3 m.
    f.b(FACET,49.62,0,5.66,71.621,41.894,21.609,True)
    f.b(STONE,49.793,0,18.2,71.08,31.761,37.31)
    f.b(GREY,48.732,0,37.731,73.402,17.976,8.74)
    gabled_roof(f,1.006,86.111,8.918,41.955,10.806,EAVE,88)
    for sign in [-1,1]:
        g=f.wall(48.919,sign*20.949,0,pi if sign>0 else 0)
        for i in range(8):
            u=-sign*((i-3.5)*9.074)
            courses(g,u,-.029,8.98,-1.891,15.87,59+i)
            courses(g,u,5.048,8.997,17.845,36.574,87+i)
            if i==7:
                door(g,u,-.079,-1.308,2.531,3.746)
                window(g,u,4.171,-.039,2.641,14.716)
            else:window(g,u,2.532,-.039,2.778,14.632,fine=True)
            window(g,u,18.323,5.038,2.909,35.116,fine=True)
            for j in range(3):
                v=u+(j-1)*2.032
                g.panel(TRIM,v,5.011,17.298,1.693,.579)
                for k in [-1,0,1]:
                    g.panel(CAP,v+.552*k,4.977,17.298,.123,.617)
            if i%2==0:
                g.b(COAL,u,13.042,43.61,1.682,1.927,2.052)
                gable(g,u,12.058,44.636,.962,1.116,FACET)
                window(g,u,43.183,12.061,.31,44.391,single=True)
        for i in range(1,8):
            flying(g,(i-4)*9.074,i%2==0)
        for z,y,d,w,m in [(1.905,-.093,.39,.37,CAP),(15.683,-.099,.622,.33,COAL),
                           (16.236,-.063,.511,.217,RIM),(17.793,5.014,.537,.281,TRIM),
                           (36.652,4.961,.613,.533,CAP),(37.239,5.048,.442,.196,COAL),
                           (41.929,11.937,.709,.459,TRIM)]:
            g.b(m,0,y,z,70.974,d,w)
        for y,z,Y2,Z2 in [(.044,16.423,5.148,17.796),(5.096,36.864,12.115,37.537)]:
            g.q(ROOF,(-35.37,y,z),(35.37,y,z),(35.37,Y2,Z2),(-35.37,Y2,Z2))
            for i in range(47):
                u=(i-23)*1.48
                g.r(COAL,(u,y,z+.019),(u,Y2,Z2+.019),.033,4)
        for j in range(48):
            u=(j-23.5)*1.476
            g.panel(TRIM,u,4.743,37.74,1.183,.665)
            g.b(STONE,u+.634,4.763,37.749,.263,.195,.743)
        g.b(CAP,0,4.784,38.159,71.033,.294,.232)


def dome():
    group(GOTHIC+'Crossing and north transept')
    g=BODY.wall(102.612,0,0)
    # The shallow Guastavino crossing cap is held inside the square
    # envelope. The temporary end walls do not have Gothic transept arms.
    g.b(GREY,0,0,11.26,36.97,35.78,33.1,True)
    g.b(FACET,0,0,32.458,36.91,35.78,9.435)
    g.b(ROOF,0,0,37.194,36.96,35.86,.097)
    for sign in [-1,1]:
        wall=g.wall(0,17.917*sign,0,pi if sign>0 else 0)
        arch(wall,0,17.132,13.614,17.021,[(0,-.083,GREY),(.567,-.192,TRIM),
             (.661,-.351,FACET),(1.513,-.742,RIM),(1.927,-.812,None)],15,1.066,COAL)
        for i in range(-3,4):
            window(wall,i*3.506,5.215,-.127,1.359,27.025-.744*i*i,single=True,blind=True)
        for k in [-1,1]:
            wall.b(FACET,16.382*k,-.187,16.342,3.436,1.248,41.555,True)
            for z in (5.335,17.333,24.967,31.371,36.312):
                wall.b(CAP,16.382*k,-.323,z,3.622,1.477,.417)
            g.b(GREY,15.39*k,15.323*sign,39.217,5.985,4.7,4.103)
    # Profile sampled at the east-west centreline of the crossing.
    sections=[(18.17,37.197),(18.12,39.547),(17.512,41.037),
              (16.144,42.773),(14.657,44.416),(12.836,45.809),
              (10.959,47.027),(8.791,48.014),(6.403,48.878),
              (4.257,49.326),(2.266,49.557),(.361,49.716)]
    for k,((r,a),(t,b)) in enumerate(pairwise(sections)):
        for j in range(48):
            u,v=j*tau/48,(j+1)*tau/48
            def p(r,u,h):return r*cos(u),r*sin(u),h
            g.q(COPPER,p(r,u,a),p(r,v,a),p(t,v,b),p(t,u,b))
            if j%2==0:g.r(COAL,p(r+.016,u,a),p(t+.016,u,b),.036,4)
    g.cylinder(COAL,0,0,49.592,.393,.388,.238,12)
    wall=g.wall(0,0,0,pi)
    # Low north transept shoulders wrap the protective barrel canopy.
    for sign in [-1,1]:
        x=16.527*sign
        wall.b(FACET,x,-31.263,4.436,4.494,26.462,17.419,True)
        wall.b(GREY,x,-31.191,12.936,4.81,26.569,.445)
        for j in range(4):
            wall.b(STONE,x+2.375*sign,-21.781-j*6.608,4.357,1.732,1.557,18.137,True)
        wall.b(CAP,x,-42.987,4.434,6.015,4.003,18.427,True)
        courses(wall,x,-45.005,5.932,-2.97,13.531,48+sign)
        for j in range(3):
            wall.b(FACET,x+sign*(j-1)*1.347,-45.116,5.728,.79,.329,14.667)
        wall.b(GREY,x*.496,-46.391,4.227,2.931,4.994,17.418,True)
        wall.b(FACET,x*.61,-45.071,4.317,8.575,1.967,17.47,True)
        courses(wall,x*.61,-46.075,8.568,-3.48,13.041,421+sign)
        courses(wall,x*.496,-48.91,2.91,-3.037,12.926,437+sign)
        for h in (.789,3.056,8.255,12.147):
            wall.b(GREY,x*.61,-46.14,h,8.778,.273,.303)
            wall.b(TRIM,x*.496,-48.954,h,3.051,.226,.221)
    wall.b(TRIM,0,-45.469,4.361,13.637,.366,17.03,True)
    n=26
    for i in range(n):
        def p(j,y):
            a=j*pi/n
            return 14.838*cos(a),y,12.652+8.866*sin(a)
        wall.q('Transept zinc',p(i,-45.492),p(i,-17.771),p(i+1,-17.771),p(i+1,-45.492))
        wall.t('Transept glass',(0,-45.49,12.652),p(i,-45.49),p(i+1,-45.49))
        for j in range(8):
            y=-45.49+j*3.926
            wall.r(IRON,p(i,y),p(i+1,y),.049,4)
        wall.r(TRIM,p(i,-45.514),p(i,-17.747),.026,4)
    for j in range(-9,10):
        h=12.652+8.866*sqrt(1-(j/10)**2)
        wall.b(IRON,j*1.484,-45.524,(h+12.652)*.5,.055,.152,h-12.64)
    wall.b(COAL,0,-45.437,12.748,29.791,.316,.266)
    for j in range(5):
        wall.b(COAL,0,-45.681,2.545+j*1.917,13.67,.119,.091)


def chapel(f,width,length,center=False):
    # Shallow three-sided outer end. Each spoke has a different length
    # so the chapel chevet reads as a cluster rather than a cylinder.
    r=width/2
    w=width*(.49 if center else .41)
    h=17.167 if center else 15.284
    ring=[(-r,length),(r,length),(r,1.771),(w*.5,0),(-w*.5,0),(-r,1.771)]
    geom.poly(STONE,[f.p(x,y,0)[:2] for x,y in ring],-8,h+7.39,True)
    for (u,v),(x,y) in pairwise(ring[1:]):
        g=f.wall((u+x)*.5,(v+y)*.5,0,atan2(v-y,u-x))
        a=hypot(u-x,v-y)
        g.b(FACET,0,0,h-.521,a+.214,.554,.432)
        g.b(CAP,0,0,.896,a+.214,.569,.341)
        g.b(GREY,0,0,1.227,a+.091,.446,.168)
        count=max(1,int(a//3.337))
        for j in range(count):
            o=(j-(count-1)*.5)*a/count
            window(g,o,2.164,-.046,min(2.347,a/count*.325),h-1.263,
                   single=a/count<3.385,fine=center)
        for j in range(max(1,int(a//1.352))):
            g.b(RIM,-a*.5+.447+1.352*j,-.019,h-.071,.781,.417,.517)
        g.b(RIM,a*.5,-.059,4.34,1.036,.948,21.43,True)
        spire(g,a*.5,-.059,h-.534,3.885,.633)
    ridge=(0,length,17.625 if center else 17.201)
    for (x,y),(u,v) in pairwise(ring[1:]):
        f.t(ROOF,(u,v,h-.593),(x,y,h-.593),ridge)
        f.r(COAL,(u,v,h-.529),ridge,.063,4)
    if center:
        gable(f,0,-.294,h-.33,w*.613,3.037,RIM)
        f.b(BRONZE,0,-.201,h+3.231,.104,.124,1.796)
        f.b(BRONZE,0,-.204,h+3.633,.922,.125,.102)


def apse():
    group(GOTHIC+'Choir and seven chapels')
    f=BODY.wall(145.518,0,0)
    # The choir has a lower eave than the nave. Its eastern half turns
    # into seven polygonal sides carrying the radiating chapels.
    f.b(FACET,-12.938,0,12.276,26.036,31.539,40.864,True)
    f.b(GREY,-12.605,0,12.709,25.427,36.388,39.661)
    gabled_roof(f,-25.788,.069,18.276,32.731,13.415,COPPER,34)
    for side in [-1,1]:
        g=f.wall(-12.973,18.254*side,0,pi if side>0 else 0)
        courses(g,0,-.046,24.974,16.876,32.161,245+side)
        for j in [-1,0,1]:
            window(g,j*7.712,18.222,-.063,2.49,31.254)
        # Slightly splayed roofs of the long flanking chapels.
        wing=f.wall(-5.118,side*30.686,0,pi if side>0 else 0)
        wing.b(STONE,0,7.896,3.108,20.775,15.888,22.68,True)
        wing.q(ROOF,(-10.427,-.1,14.301),(10.427,-.1,14.301),(10.427,15.867,17.106),(-10.427,15.867,17.106))
        for j in range(5):
            window(wing,(j-2)*3.975,1.646,-.12,1.377,13.412)
            if j<4:wing.b(FACET,(j-1.5)*3.975,-.015,3.238,.795,1.047,22.87,True)
        for j in [-1,1]:
            wall=wing.wall(j*10.422,7.894,0,pi*.5*j)
            for k in [-1,0,1]:window(wall,k*4.427,1.673,-.031,1.616,13.047)
        for u in [-11.111,-3.809,3.809,11.111]:
            g.b(GREY,u,-.292,18.916,1.837,2.146,29.659)
            spire(g,u,-.696,33.469,5.804,1.124)
        g.b(CAP,0,-.421,32.224,25.89,1.067,.434)
        g.b(COAL,0,-.386,32.698,25.788,1.213,.263)
        for j in [-1,1]:
            u=j*5.733
            g.cylinder(FACET,u,-.102,14.6,1.434,1.344,22.614,9)
            g.cylinder(GREY,u,-.102,36.681,1.593,1.559,.575,9)
            for k in range(8):
                a=k*tau/8
                g.b(STONE,u+1.166*cos(a),-.102+1.166*sin(a),37.604,.648,.698,.878)
    m=pi/7
    r=16.187
    ring=[(r*cos(i*m-pi*.5),r*sin(i*m-pi*.5)) for i in range(8)]
    geom.poly(STONE,[f.p(x,y,0)[:2] for x,y in ring],-8.28,40.846,True)
    for j,((x,y),(u,v)) in enumerate(pairwise(ring)):
        t=(j-3)*m
        g=f.wall((u+x)*.5,(v+y)*.5,0,pi*.5+t)
        w=hypot(u-x,v-y)
        courses(g,0,-.039,w,15.282,32.264,993+j)
        window(g,0,17.766,-.062,2.304,31.427)
        g.b(CAP,0,0,32.243,w+.15,1.045,.714)
        g.b(GREY,w/2,-.104,18.526,1.877,2.525,30.378)
        spire(g,w/2,-.487,33.281,4.938,1.078)
        f.t(COPPER,(x,y,32.607),(u,v,32.607),(0,0,46.151))
        f.r(COAL,(u,v,32.63),(0,0,46.17),.069,5)
        for k in range(1,5):
            a=k/5
            f.r(COAL,(u*a+x*(1-a),v*a+y*(1-a),32.644),(0,0,46.193),.033,4)
        if j in (0,6):
            # Outer two interlock with the flanking chapels.
            length=13.467
            width=9.221
        else:
            length=16.103 if j==3 else 14.761
            width=10.873 if j==3 else 10.263
        chapel(g.wall(0,-length+.213,0),width,length+.519,j==3)
    # Small rooftop trumpeter and outstretched wings.
    f.cylinder(BRONZE,0,0,45.473,.244,.182,1.772,8)
    f.cylinder('Copper',0,0,46.466,.436,.283,2.347,7)
    f.sphere('Copper',0,0,49.049,.249,n=7)
    for side in [-1,1]:
        f.r('Copper',(.027,.221*side,48.653),(.467,.381*side,48.361),.107,6)
        f.r('Copper',(.467,.381*side,48.361),(.874,.079*side,49.14),.086,6)
        f.t('Copper',(-.134,0,48.548),(-.595,side*1.531,49.779),(-.371,.717*side,47.756))
    f.r(BRASS,(.187,0,49.031),(1.416,0,49.316),.063,6)
    f.r(BRASS,(1.347,0,49.308),(1.629,0,49.379),.159,7)


def stairs():
    from park_height29 import ground
    group(GOTHIC+'Amsterdam steps')
    centre=-329.076
    north,south=-301.141,-355.662
    width=north-south
    cy=(north+south)/2
    # Two flights separated by a pause around x 154. The envelope is
    # raised ~0.25 m in places to clear the web terrain's 2 m ramp.
    left=149.412
    deck=-3.046
    stations=sorted(set([south,north,*range(-355,-301)]))
    for j,(a,b) in enumerate(pairwise(stations)):
        p=(147.,a,ground(147.,a)+.021)
        q=(left,a,deck)
        r=(left,b,deck)
        t=(147.,b,ground(147.,b)+.021)
        quad('Sidewalk',p,q,r,t,True)
    runs=[(149.412,153.313,10,1.421),(153.313,154.538,1,0),
          (154.538,157.56,8,1.139),(157.56,159.898,1,0),
          (159.898,161.729,4,.573),(161.729,165.861,1,0)]
    rng=Random(112)
    z=deck
    for start,end,n,h in runs:
        dx=(end-start)/n
        for j in range(n):
            z+=h/n
            x=start+dx*(j+.5)
            box(GREY,x,cy,z-.716,dx,width,1.432,collision=True)
            # Thin stone strips, staggered joints and wear on the noses.
            if h:box(CAP,start+j*dx+.029,cy,z-.023,.064,width+.002,.058)
            y=south
            while y<north-.001:
                k=rng.uniform(1.44,2.59)
                if y+k+.38>north:k=north-y
                m=rng.choice([FACET,GREY,FACET,GREY,'Columbia_Granite',CAP])
                low=start+j*dx+(.061 if h else .004)
                high=start+(j+1)*dx-.005
                quad(m,(low,y+.006,z+.008),(high,y+.006,z+.008),
                     (high,y+k-.006,z+.008),(low,y+k-.006,z+.008))
                y+=k
    # The main rail pairs line up with the flanks of the great portal.
    for y in [south+.264,centre-20.887,centre-7.514,centre+7.514,centre+21.147,north-.264]:
        side=y in (south+.264,north-.264)
        height=deck+.141
        pts=[]
        for a,b,n,h in runs[:-1]:
            m=3 if n>4 else 1
            end=height+h
            for j in range(m):
                t=j/m
                pts.append((a+(b-a)*t,height+t*h))
            height=end
        pts.append((161.729,height))
        if side:
            for (a,v),(b,w) in pairwise(pts):
                for sign in [-1,1]:
                    k=y+sign*.26
                    p=((a,k,v+.187),(b,k,w+.187),(b,k,-4.041),(a,k,-4.041))
                    quad(GREY,*(p if sign>0 else p[::-1]),True)
                quad(CAP,(a,y-.26,v+.187),(b,y-.26,w+.187),(b,y+.26,w+.187),
                     (a,y+.26,v+.187),True)
        for a,v in pts:
            cone(IRON,a,y,v-.185,.034,.031,1.004,8,True)
            cone(TRIM,a,y,v-.154,.063,.039,.185,7)
        for (a,v),(b,w) in pairwise(pts):
            for h,t in [(.521,.021),(.819,.036)]:
                rod(IRON,(a,y,v+h),(b,y,w+h),t,7,True)
        for k in (0,-1):
            x,z=pts[k]
            dx=.248*(1 if k else -1)
            rod(IRON,(x,y,z+.819),(x+dx,y,z+.819),.034,7)
            rod(IRON,(x+dx,y,z+.819),(x+dx,y,z+.636),.034,7)


def grounds():
    """The two garden margins and the north service walk follow the DEM.
    The host scene supplies trees, the avenue and crosswalks."""
    from park_height29 import ground
    from field import sprigs
    group(GOTHIC+'Close')
    rng=Random(1892)
    # Preserve the asphalt service lane and its walk between nave and garden.
    def paved(x0,y0,x1,y1,m):
        def knots(a,b):
            return sorted({a,b,*range(int(a)+1,int(b)+1)})
        def pt(x,y):return x,y,ground(x,y)+.029
        for a,b in pairwise(knots(x0,x1)):
            for u,v in pairwise(knots(y0,y1)):
                quad(m,pt(a,u),pt(b,u),pt(b,v),pt(a,v))
    paved(147,-296.5,242,-291.82,'Road')
    paved(147,-298.2,241,-296.5,'Sidewalk')
    paved(150,-300.15,162.2,-298.21,'Grass2')
    paved(181,-349.61,238,-348.15,'Sidewalk')
    paved(181,-352.41,237,-350.22,'Grass2')
    paved(150.95,-362.2,160.81,-356.98,'Grass2')
    # Arched iron fence on a low masonry wall, photographed on the south.
    def rail(x,y,u,v,base=.49):
        length=hypot(u-x,v-y)
        n=round(length/2.64)
        a=atan2(v-y,u-x)
        for i in range(n):
            t=(i+.5)/n
            xx=x+(u-x)*t
            yy=y+(v-y)*t
            w=length/n
            f=Frame(xx,yy,ground(xx,yy),a)
            f.b(FACET,0,0,base*.5-.123,w+.003,.385,base+.246,True)
            f.b(CAP,0,0,base,w+.001,.488,.078)
            f.cylinder(IRON,-w*.5,0,base,.055,.042,1.547,6,True)
            for j in range(13):
                s=(j+.5)/13
                z=1.341-.31*(2*s-1)**2
                f.b(IRON,w*(s-.5),0,base+z*.5,.024,.024,z)
            for z in (.152,1.011):
                f.b(IRON,0,0,base+z,w,.037,.029)
            for j in range(6):
                def pt(s):
                    return w*(s-.5),0,base+1.341-.31*(2*s-1)**2
                f.r(IRON,pt(j/6),pt((j+1)/6),.022,4)
    rail(180.021,-352.17,231.27,-352.037)
    rail(180.021,-352.17,180.13,-361.438)
    rail(149.087,-356.327,160.457,-356.213)
    rail(149.016,-301.029,160.661,-301.154)
    rail(162.519,-304.819,234.122,-304.357,.317)
    for i in range(136):
        x=rng.uniform(181.12,231.182)
        y=rng.uniform(-351.933,-350.287)
        sprigs(x,y,ground(x,y)+.046,.345,.276,rng,n=7)
    for i in range(26):
        x=rng.uniform(150.991,160.19)
        y=rng.uniform(-361.822,-356.965)
        sprigs(x,y,ground(x,y)+.026,.488,.374,rng,n=11)


def refine(scene):
    scene['materials'].update({k:list(bytes.fromhex(c)) for k,c in [
        (PANE,'2e3941'),(INK,'242428'),(COPPER,'514b4b'),(BRONZE,'3b2d28'),('Amber Bronze','6e5547'),('Close teak','533c30'),
        (IRON,'303332'),(BRASS,'574437'),(EAVE,'595f62'),(TARNISH,'635f5b'),
        ('Transept zinc','85898b'),('Transept glass','42505b'),
        *zip(GLASS,('354352','38414a','45505c','553439','7c6549'))]})
    with _capture() as parts:
        west()
        towers()
        nave()
        dome()
        apse()
        stairs()
        grounds()
    # Sphere pole wedges and bevels can collapse under millimetre packing.
    # Remove those triangles before passing the mesh to the web normal pass.
    for m in parts.values():
        v=np.asarray(m['vertices']).reshape(-1,3)
        t=np.asarray(m['indices']).reshape(-1,3)
        a,b,c=v[t].transpose(1,0,2)
        good=np.linalg.norm(np.cross(b-a,c-a),axis=1)>1.e-9
        if not good.all():
            idx,inv=np.unique(t[good].ravel(),return_inverse=True)
            m.update(vertices=v[idx].ravel().tolist(),indices=inv.ravel().tolist())
        scene['meshes'].append(m)
    return scene
