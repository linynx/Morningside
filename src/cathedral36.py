"""St John the Divine, West 113th Street, north transept.

The unfinished Gothic masonry carries a modern enclosure. Coordinates are
survey metres, NAVD88 - 40.50 m. See output/transept36 for supporting data.
"""
from itertools import pairwise
from math import cos, pi, sin, sqrt, tau
from random import Random

import numpy as np

from geom import box, group, quad
from cathedral29 import BODY, COAL, ROOF, window, arch
from cathedral34 import (
    GOTHIC, GREY, RIM, IVORY, CAP, FACET, OX, ASH, IRON, BRASS, TRIM, COPPER,
    west, towers, nave, apse, grounds, _capture, GLASS, PANE, STONE, INK,
    EAVE, BLUE, BRONZE, TARNISH, GOLD, DEEP, DARK, WASH, RED, GILT, WINE,
    MORTAR, WORN, JOINT, RAIL, stairs, cheeks, footings,
)

# Relative to the crossing, the barrel centreline shifts .27 m from
# one end to the other. Local +X is west (right when facing the door).
FRONT = BODY.wall(102.612 + 1.16, 47.18, 0, pi-.0094)
MAIN = GOTHIC+'Crossing and north transept'
SCREEN = GOTHIC+'Transept glazing'
SKIN = 'Transept curtain Glass'
PURLIN = 'Transept stainless Metal'
FRAME = 'Transept mullion Metal'
REVEAL = 'Transept pale enamel'
SHADOW = 'Transept granite joint'
STONESET = (GREY,CAP,GREY,FACET,GREY,STONE,CAP,FACET,GREY,ASH,FACET,CAP)


# Retain V29's central crossing and the copper dome, outside this survey.
def crossing():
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


def arc(t, d, r, z):
    return r*cos(t),d,z+r*sin(t)


def annulus(f,m,a,b,r,z,d,R,Z,D):
    f.q(m,arc(a,d,r,z),arc(a,D,R,Z),arc(b,D,R,Z),arc(b,d,r,z))


def barrel(f):
    # A half-cylinder fits the returns between the two narrow flat roofs.
    # The curved lower lip hangs below the springing of the roof proper.
    n=96
    for i in range(n):
        a,b=i*pi/n,(i+1)*pi/n
        p=lambda t,y,k=0:arc(t,y,8.59+k,12.899-.0034*y)
        f.q('Transept zinc',p(a,-.193),p(b,-.193),p(b,29.45),p(a,29.45))
        if i%2==0:
            f.r(EAVE,p(a,-.207,.016),p(a,29.42,.016),.025,4)
        for y in (-.194,.22,4.291,8.371,12.451,16.531,20.611,24.691,28.771):
            f.q(EAVE,p(a,y-.033,.01),p(b,y-.033,.01),p(b,y+.033,.01),p(a,y+.033,.01))
        # Exterior stone ring, a black reveal, aluminium rain lip, the
        # faceted fan of tapered panels, then the inner glass rebate.
        for m,h,j in (
            (DEEP,(8.232,11.704,-.225),(8.59,12.899,-.193)),
            (INK,(8.188,11.704,-.222),(8.254,11.704,-.224)),
            (PURLIN,(8.214,11.704,-.651),(8.224,11.704,-.221)),
            (REVEAL,(8.126,11.704,-.664),(8.214,11.704,-.651)),
            (FRAME,(8.114,11.704,-.621),(8.126,11.704,-.664)),
            (REVEAL,(6.342,11.704,-.129),(8.114,11.704,-.621)),
            (PURLIN,(6.265,11.704,-.145),(6.342,11.704,-.129)),
            (FRAME,(6.206,11.704,.114),(6.265,11.704,-.145)),
        ):
            annulus(f,m,a,b,*h,*j)
        if i%4==0:
            f.r(FRAME,arc(a,-.139,6.336,11.704),arc(a,-.626,8.098,11.704),.017,5)
    # The stone edge of the unfinished arch is toothed. The three
    # courses step in at the glazed head, each with its own radial joints.
    rng=Random(3746)
    for i in range(3):
        for j in range(64):
            a,b=pi*(j+.027)/64,pi*(j+.973)/64
            r=.01+i/3; t=(i+1)/3-.006
            A=8.258+r*.325;B=8.258+t*.325
            z=11.705+r*1.19;Z=11.705+t*1.19
            d=-.37-.105*i-rng.uniform(.014,.097)
            mat=rng.choice((GREY,ASH,WASH,TARNISH,GREY,FACET,ASH,DEEP))
            annulus(f,mat,a,b,A,z,d,B,Z,d)
            annulus(f,DEEP,a,b,A,z,-.199,A,z,d)
            annulus(f,mat,a,b,B,Z,d,B,Z,-.192)
            for angle in (a,b):
                f.q(ASH,arc(angle,d,A,z),arc(angle,d,B,Z),arc(angle,-.191,B,Z),arc(angle,-.21,A,z))
            if j%2==i%2:
                # Outer radial seams catch the light on the otherwise
                # blackened, deeply ridged masonry at this elevation.
                f.r(FACET,arc(a+.012,d-.011,A,z),arc(a+.012,d-.011,B,Z),.019,5)
            if i==1 and j%3==1:
                f.r(TRIM,arc(a+.006,d-.016,A,z),arc(a+.006,d-.016,B,Z),.022,5)
    for k in (-1,1):
        f.b(TRIM,8.381*k,14.39,12.117,.403,29.18,1.617)
        f.b(REVEAL,7.238*k,-.095,11.63,1.985,.403,.168)
        f.b(ASH,8.416*k,1.37,11.663,.54,3.22,.834)
        # A visible vaulted soffit and a dark back plane terminate the
        # reflection study without adding rooms to the public model.
        f.b(DARK,k*6.273,2.554,9.071,.21,5.071,6.74)
    for j in range(48):
        a,b=pi*j/48,pi*(j+1)/48
        f.q(DARK,arc(a,.103,6.211,11.704),arc(a,5.4,6.211,11.704),
            arc(b,5.4,6.211,11.704),arc(b,.103,6.211,11.704))
        f.t(INK,(0,5.38,11.604),arc(a,5.38,6.27,11.704),arc(b,5.38,6.27,11.704))
    f.b(DARK,0,5.432,8.9,12.528,.14,5.829)
    f.b(TRIM,0,2.646,5.992,12.88,5.392,.255)


def lantern(f):
    # Twelve clear bays, a central post with two sweeping branches,
    # one continuous fanlight and two transom lines, c. Dec 2017.
    r,z=6.238,11.704
    group(SCREEN)
    # Fit curved spandrel glass to the ring. Keep the glass in its own
    # batch so reflections and tint never affect the metal shadows.
    for i in range(48):
        a,b=pi*i/48,pi*(i+1)/48
        f.q(SKIN,(r*cos(b),0,6.069),(r*cos(a),0,6.069),arc(a,0,r,z),arc(b,0,r,z))
    group(MAIN)
    for i in range(-6,7):
        x=i*r/6
        h=z+sqrt(max(0,r*r-x*x))
        f.b(PURLIN,x,.036,(h+6.063)/2,.063,.205,h-5.988)
        f.b(FRAME,x,-.071,(h+6.068)/2,.031,.023,h-6.023)
    for h in (6.091,z,15.103):
        w=2*sqrt(r*r-max(0,h-z)**2)
        f.b(PURLIN,0,.04,h,w,.188,.078)
        f.b(FRAME,0,-.059,h,w,.019,.028)
    f.b(REVEAL,0,.247,11.932,.258,.233,11.933)
    for side in (-1,1):
        def branch(t):
            u=1-t
            return side*(.092+.48*t*t*u*3+3.405*t*t*t),.251,11.27+5.772*(1-u**1.47)
        for j in range(25):
            p,q=branch(j/25),branch((j+1)/25)
            f.r(REVEAL,p,q,.089,8)
    # Regular stone spandrel pockets beneath the full-width transom.
    f.b(ASH,0,.37,5.59,13.24,.792,1.098,True)
    for z,h,y in ((5.044,.142,-.087),(5.162,.079,-.125),(5.989,.15,-.123),(6.084,.049,-.169)):
        f.b(CAP,0,y,z,13.03,.187,h)
    for n in range(-5,6):
        f.b(GREY,n*1.27,-.127,5.575,.173,.232,.757)
        f.b(FACET,n*1.27,-.176,5.575,.096,.167,.746)
    for j in range(-5,5):
        x=(j+.5)*1.27
        f.b(WASH,x,-.04,5.581,1.135,.063,.751)
        f.b(GREY,x,-.088,5.551,1.029,.053,.591)
        f.b(FACET,x,-.136,5.211,1.107,.091,.098)
    for y in (.616,2.05,3.669):
        f.b(INK,0,y,5.137,11.157,.08,.329)
    f.b(SHADOW,0,2.42,5.299,11.18,4.226,.513)
    for i in range(-3,4):
        f.b(BRASS,1.457*i,2.079,5.001,.058,4.06,.124)


def courses(f,w,h,mats,seed=37,start=.31,d=.014,rows=None):
    # Low-relief rustication. Head joints are staggered independently.
    rnd=Random(seed)
    if rows is None:rows=round((h-start)/.384)
    for row in range(rows):
        z=start+(h-start)*row/rows+.006
        g=start+(h-start)*(row+1)/rows-.005
        x=-w*.5
        while x<w*.5-.001:
            x1=x+rnd.uniform(.496,1.113)
            if x1>w*.5-.386:x1=w*.5
            m=rnd.choice(mats)
            l,r=x+.005,x1-.005
            y=-d*rnd.uniform(.84,1.56)
            p=[(l,y,z),(r,y,z),(r,y,g),(l,y,g)]
            f.q(m,*p)
            # The reveal under an ashlar stands out against the darker bed.
            if d>.016:
                f.q(m,p[3],p[2],(r,.001,g),(l,.001,g))
                f.q(ASH,p[0],p[3],(l,.001,g),(l,.001,z))
                f.q(ASH,p[2],p[1],(r,.001,z),(r,.001,g))
            x=x1


def roundel(f):
    # Blank roundels framed by a square panel on the projecting piers.
    x,z=0,8.311
    f.b(SHADOW,x,-.055,z,1.377,.061,1.363)
    f.b(CAP,x,-.078,z,1.318,.042,1.299)
    for j in range(32):
        a,b=tau*j/32,tau*(j+1)/32
        f.t(GREY,(x,-.109,z),arc(a,-.109,.455,z),arc(b,-.109,.455,z))
        for m,r,y,R,Y in ((DEEP,.452,-.111,.463,-.154),(WORN,.463,-.154,.497,-.191),
                           (GREY,.497,-.191,.521,-.192),(RIM,.521,-.192,.555,-.117),
                           (ASH,.555,-.117,.587,-.111)):
            annulus(f,m,a,b,r,z,y,R,z,Y)
    for k in (-1,1):
        for n in (-1,1):
            f.b(ASH,k*.544,-.119,z+n*.53,.093,.072,.098,False,pi/4)


def piers(f):
    # Change from the splayed basement plinths to narrow coped shafts.
    # A belt at about 5.9 m follows around the outer return to the aisles.
    for side in (-1,1):
        x=side*7.977
        for cz,base,w,d in ((5.535,-.861,2.899,5.884),(9.715,-.745,2.559,5.606)):
            if cz<6:lo,hi=-.37,5.74
            else:lo,hi=5.74,11.323
            f.b(SHADOW,x,base+d/2,(hi+lo)/2,w,d,hi-lo,True)
            g=f.wall(x,base,0)
            courses(g,w,hi,STONESET,78+side+int(cz),max(.289,lo),.032)
            for sign in (-1,1):
                g=f.wall(x+sign*w*.5,base+d/2,0,sign*pi/2)
                courses(g,d,hi,STONESET,114+sign+int(cz),max(.295,lo),.021)
        # Section around the piers. Only the base is needed for contacts.
        for z,w,base,h,m in (
            (.417,3.221,-1.048,.381,GREY),(.632,3.147,-1.009,.072,ASH),
            (.724,3.048,-.953,.123,CAP),(.802,2.992,-.917,.053,FACET),
            (5.359,3.033,-.962,.139,ASH),(5.482,3.184,-1.046,.114,GREY),
            (5.639,3.234,-1.103,.198,CAP),(5.987,3.047,-.961,.523,GREY),
            (6.249,2.973,-.913,.083,STONE),(6.339,2.815,-.846,.099,CAP),
            (9.479,2.709,-.832,.159,ASH),(9.582,2.792,-.867,.058,WORN),
            (9.785,2.682,-.812,.369,FACET),(11.161,2.692,-.816,.279,GREY),
            (11.347,2.826,-.907,.101,IRON),(11.399,2.758,-.889,.044,EAVE)):
            f.b(m,x,(base+4.8)*.5,z,w,4.8-base,h,z<.56)
        roundel(f.wall(x,-.749,0))
        # Limestone returns rake toward the weather doors beneath the
        # transept window. Emphasize the shadow line between the jambs.
        for j in range(4):
            u=6.428-j*.313
            y=.23+j*.391
            f.b(SHADOW,u*side,(4.29+y)/2,2.542,.403,4.29-y,5.052,True)
            for k in range(12):
                z=.295+(k+.5)*.39
                f.b(STONESET[(5*k+side+j)%len(STONESET)],u*side,y+.195,z,.457,.465,.381)
            for h in (.423,4.862):
                f.b(CAP,u*side,y+.211,h,.496,.551,.273)
        f.b(FACET,5.436*side,3.075,2.619,.335,3.028,4.953,True)
        f.b(SHADOW,5.878*side,1.741,5.276,1.403,3.825,.588)
        f.b(WORN,5.824*side,-.089,4.962,1.528,.142,.14)
        a=f.wall(5.267*side,2.743,0,-side*pi/2)
        courses(a,2.286,4.852,STONESET,305,.31,.018,12)


def entry(f):
    # Paired doors at the rear of the recess are visible through the
    # stair axis. The photograph shows work in progress. Their finish,
    # the ironmongery and the reveals remain interpretations.
    f.b(DARK,0,4.767,2.54,11.562,.387,5.303,True)
    f.b(GREY,0,3.997,2.568,1.073,1.373,4.945,True)
    courses(f.wall(0,3.302,0),1.078,4.963,(STONE,FACET,CAP),108,.251,.022)
    for k in (-1,1):
        f.b(STONE,k*.485,3.301,2.638,.106,.144,4.79)
        f.b(ASH,k*4.053,4.121,2.438,2.59,.244,5.475,True)
        courses(f.wall(k*4.065,3.998,0),2.605,4.966,(FACET,GREY,CAP),71+k,.284,.023)
        for j in (-1,1):
            x=k*(1.704+j*.532)
            f.b(BRONZE,x,3.962,1.723,1.036,.137,2.815,True)
            for t in (-1,1):
                f.b(BRASS,x+t*.457,3.877,1.764,.071,.082,2.647)
            for h in (.499,1.403,2.969):
                f.b(BRASS,x,3.859,h,.874,.064,.112)
            for h,H in ((.969,.686),(2.195,1.336)):
                f.b(INK,x,3.869,h,.794,.042,H)
                f.b('Close teak',x,3.843,h,.719,.034,H-.101)
            p=x-k*j*.352
            f.r(GILT,(p,3.712,1.231),(p,3.712,1.931),.019,8)
            for h in (1.252,1.91):
                f.r(BRASS,(p,3.724,h),(p,3.844,h),.026,8)
            f.b(TARNISH,x,3.853,.402,.969,.039,.128)
        for j in (-1,1):
            f.b(BRASS,k*(1.704+j*1.093),3.913,1.735,.076,.203,2.942)
        f.b(GREY,k*1.704,3.977,3.239,2.347,.551,.214)
        f.b(SHADOW,k*1.704,4.098,4.06,2.362,.394,1.56)
        courses(f.wall(k*1.704,3.892,0),2.293,4.953,(GREY,FACET,CAP),91+k,3.349,.023,4)
        f.b(IRON,k*1.704,3.42,.281,2.286,.831,.042)
        f.b(TARNISH,k*1.704,3.811,.313,2.279,.182,.033)
        for j in range(14):
            f.b(BRASS,k*1.704,3.042+j*.048,.303,2.147,.017,.004)
        f.b(IRON,k*4.07,3.887,2.426,.533,.174,.142)
        f.b("Columbia_Opal",k*4.07,3.804,2.375,.416,.028,.047)
        # Concealed upper junction, canopy and paired high-level lights.
        f.b(TRIM,k*1.655,2.319,4.97,.472,.601,.098)
        f.b("Columbia_Opal",k*1.655,2.319,4.907,.348,.476,.032)


def aisles(f):
    # The narrower barrel terminates on two shallow roof falls. The
    # northern end of each shoulder steps back roughly four metres.
    for k in (-1,1):
        cx=k*12.485
        f.b(SHADOW,k*11.673,17.333,3.782,10.783,24.723,15.736,True)
        f.b(ASH,k*7.662,15.926,4.098,2.723,25.118,16.697,True)
        f.b(SHADOW,cx,4.964,3.583,8.882,.618,15.307,True)
        edge=f.wall(cx,4.654,0)
        courses(edge,8.848,11.251,STONESET,160+k,.121,.016)
        for z,w,m in ((.416,.324,GREY),(4.851,.248,FACET),(5.049,.112,CAP),
                      (9.608,.293,FACET),(10.737,.166,ASH),(11.227,.176,CAP)):
            edge.b(m,0,-.049,z,9.024,.285,w)
        # Outer buttresses, set low beneath the flashed aisle cap.
        for j in range(3):
            x=(10.057+3.145*j)*k
            f.b(GREY,x,4.612,4.807,1.19,.956,9.94,True)
            courses(f.wall(x,4.131,0),1.186,9.806,STONESET,203+j,.267,.023)
            f.b(CAP,x,4.482,4.934,1.375,1.071,.246)
            f.b(FACET,x,4.613,10.396,.962,.776,1.487)
        g=f.wall(17.068*k,17.421,0,k*pi/2)
        courses(g,24.741,11.292,(GREY,CAP,FACET,ASH),387+k,-3.071,.013)
        for j in range(4):
            y=6.476+6.795*j
            f.b(GREY,k*17.454,y,3.554,1.063,1.521,14.85,True)
            f.b(CAP,k*17.409,y,10.973,1.187,1.693,.267)
            for z in (.48,5.08,9.71):
                f.b(FACET,k*17.438,y,z,1.211,1.699,.253)
        def roof(x,y,dz=0):return k*x,y,12.869-.042*(x-8.32)+dz
        for j in range(14):
            x=8.315+j*.64
            a,b=x,x+.64
            d,e=4.639,29.475
            p=(roof(a,d),roof(b,d),roof(b,e),roof(a,e))
            f.q(EAVE,*(p if k==1 else p[::-1]))
            for y,h in ((d,11.319),(e,11.198)):
                q=(roof(a,y),(k*a,y,h),(k*b,y,h),roof(b,y))
                f.q(GREY,*(q if (y==d)==(k==1) else q[::-1]))
            f.r(IRON,roof(a,d,.012),roof(a,e,.012),.027,4)
            f.r(COAL,roof(a,d),roof(b,d),.054,4)
        f.b(EAVE,17.181*k,17.181,11.746,.201,24.964,1.576)
        f.b(IRON,17.226*k,17.101,12.483,.255,25.174,.153)
        # Downpipes tie the wing to its rain gutter.
        for y in (7.634,14.43,21.223,28.01):
            f.r(TARNISH,(k*17.26,y,-3.871),(k*17.26,y,12.454),.104,7)
            for h in range(0,12,2):
                f.cylinder(IRON,17.26*k,y,h,.121,.121,.089,8)
        # Narrow clerestory just inside the cap at the foot of the vault.
        f.b(EAVE,8.372*k,2.243,12.248,.457,4.825,1.426)
        f.b(SHADOW,6.384*k,2.741,8.853,.246,5.469,6.298)
        f.b(DARK,6.384*k,1.286,11.931,.264,2.559,.885)


def east_fall(f):
    # This conspicuous plane over the eastern aisle is asymmetric. The
    # survey's three modelling strips give z = 45.05 - 1.05 * northing
    # where northing is relative to the crossing centre. The old model
    # left this as a low shelf, like the aisle on the opposite side.
    left,right=-18.127,-13.685
    def p(x,y):return x,y,45.05-1.05*(47.18-y)
    front,summit=17.414,28.002
    for j in range(9):
        x=left+(right-left)*j/9
        u=left+(right-left)*(j+1)/9
        f.q(COAL,p(x,front),p(u,front),p(u,summit),p(x,summit))
        f.r(EAVE,p(x,front),p(x,summit),.037,4)
    for k in range(2):
        x=(left,right)[k]
        pts=((x,front,11.844),(x,summit,11.844),p(x,summit),p(x,front))
        f.q(FACET,*(pts if k else pts[::-1]))
        f.r(ASH,p(x,front),p(x,summit),.137,4)
    x,w=(left+right)*.5,right-left
    f.b(GREY,x,front+.06,12.85,w,.254,2.08)
    f.b(ASH,x,front+.067,13.701,w+.039,.334,.213)
    # Blunt upper return into the temporary wall of the crossing.
    f.b(GREY,x,summit+.652,19.446,w,1.41,14.799)
    f.b(FACET,x,summit-.111,26.729,w+.12,.258,.326)
    f.b(ASH,x,summit+.479,26.953,w+.092,1.606,.143)


def apron():
    # Continue the exact northern edge of the adjoining Enclave landing.
    # The sloped platform has a shallow fall to the building. Stop the
    # terrace before the grass grades down at the outside of the choir.
    from park_height29 import ground
    def floor(x,y):
        z=.2582+.0038*(-278.03-y)
        return max(z,ground(x,y)+.008)
    for a,b,ny in ((250.26,252.72,6),(252.72,257.52,8),(257.52,278.28,8),(278.28,284.63,4),(284.63,285.73,2)):
        n=round((b-a)/1.234)
        for i in range(n):
            x=a+(b-a)*i/n;u=a+(b-a)*(i+1)/n
            for j in range(ny):
                y=-278.03-1.031*j;v=y-1.031
                pts=((x,v),(u,v),(u,y),(x,y))
                quad('Sidewalk',*((q,w,floor(q,w)) for q,w in pts),True)
                for L in (((x,v),(u,v),(u,v+.011),(x,v+.011)),
                          ((x,v+.011),(x+.012,v+.011),(x+.012,y),(x,y))):
                    quad(SHADOW,*((q,w,floor(q,w)+.004) for q,w in L))
                if j==ny-1:
                    quad(GREY,(x,v,floor(x,v)),(x,v,-.801),(u,v,-.801),(u,v,floor(u,v)))
    for x,ny in ((250.26,6),(252.72,8),(278.28,8),(284.63,4),(285.73,2)):
        y=-278.03-ny*1.031
        quad(GREY,(x,y,floor(x,y)),(x,-278.03,floor(x,-278.03)),(x,-278.03,-.81),(x,y,-.81))
    for i in range(8):
        x=263.201+i*1.328
        y=-280.097;z=floor(x+.63,y)+.006
        box(IRON,x+.653,y,z,1.322,.094,.006)
        for j in range(17):
            box(TARNISH,x+.034+j*.076,y,z+.004,.016,.086,.005)


def dome():
    crossing()
    group(MAIN)
    for fn in (barrel,lantern,piers,entry,aisles,east_fall):
        fn(FRONT)
    apron()


def refine(scene):
    scene['materials'].update({k:list(bytes.fromhex(c)) for k,c in [
        (MORTAR,"615e59"),(WORN,"c3beb4"),(JOINT,"514c45"),(RAIL,"47716d"),(IVORY,'d8cdbc'),(ASH,'897f78'),(WASH,'625953'),(DEEP,'433d3b'),(DARK,'283139'),
        (WINE,'291e1c'),(GOLD,'8d664b'),(OX,'55554a'),(RED,'955b4a'),(BLUE,'4d6976'),(GILT,'af895d'),
        (PANE,'2e3941'),(INK,'242428'),(COPPER,'514b4b'),(BRONZE,'3b2d28'),('Amber Bronze','6e5547'),('Close teak','533c30'),
        (IRON,'303332'),(BRASS,'574437'),(EAVE,'595f62'),(TARNISH,'635f5b'),
        ('Transept zinc','85898b'),(SKIN,'486578'),(PURLIN,'8e9397'),
        (REVEAL,'d1d2d1'),(SHADOW,'686663'),(FRAME,'43494d'),
        *zip(GLASS,('354352','38414a','45505c','553439','7c6549'))]})
    with _capture() as parts:
        west()
        footings()
        towers()
        nave()
        dome()
        apse()
        stairs()
        cheeks()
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
