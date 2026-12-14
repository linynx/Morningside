"""30 Morningside Drive. Replaces NYC shell 228616 in the web district.

The five street-facing bays, iron vestibule and projecting balconies follow
post-conversion photographs. Main roof levels from the 2017 laser survey.
Local Z is NAVD88 minus 40.5 m. See output/thirty35/README.md.
"""
from math import cos, sin, pi, atan2, hypot
from random import Random


import numpy as np

import geom
from landmarks import _lathe, Frame, _text, LIGHT, STONE, SHADE, ASH, DARK, GLASS, BLUE, PEARL, BRONZE
from stonework import _capture
from park_height29 import ground

W = Frame(0,0,0)
HALF = 11.64
AX = -208.72
IRON = "Thirty Iron"
BRASS = "Thirty Bronze"
REVEAL = "Thirty reveal"
CORNICE = "Jura"
EDGE = "Jura edge"
BASE = "Jura edge"
PALE = "Thirty chalk"
RUST = "Thirty tile"
TILE = "Thirty seam"
GREEN = "Thirty Copper"
PATINA = "Thirty patina"
PANE = "Thirty Glass"
LEAF = "Thirty leaf"
FRESH = "Thirty fresh"
PATH = "Thirty sandstone"
TINTS = {'Thirty fired clay':'824738','Thirty aged clay':'673833','Thirty olives':'919841','Thirty soil':'473b2d','Thirty mat':'544942','Thirty honey':'daba83','Thirty inner pane':'8e8771',IRON:'272b2c',BRASS:'96876c',REVEAL:'52493e',PALE:'ede2cf',RUST:'723d36',
         TILE:'603c34',GREEN:'47766f',PATINA:'79a695',PANE:'6a7875',LEAF:'526329',
         FRESH:'7e8d3e',PATH:'cea87c','Thirty green':'414d1b','Thirty petal':'eacaba','Thirty blush':'c37b76','Thirty ivory':'f6e1d2'}
def block(m,x0,x1,y0,y1,low,high,solid=False):
    W.b(m,(x0+x1)*.5,(y0+y1)*.5,(low+high)*.5,x1-x0,y1-y0,high-low,solid)


def sash(f,u,z,w,h,seed,rich=0):
    # A stone return on three sides, inset black sash and a thicker lower sill.
    f.panel(REVEAL,u,-.016,z,w+.155,h+.141)
    f.panel(IRON,u,-.027,z,w+.069,h+.025)
    f.panel((PANE,BLUE,'Glass4',GLASS,'Glass2',PANE)[seed%6],u,-.044,z,w-.077,h-.079)
    f.panel(IRON,u,-.061,z+h*.096,w,.054)
    if f.x>303 or rich:
        # Black double-hung sash with inner steel return. Visible from
        # oblique street views and at the edge of each individual opening.
        for side in [-1,1]:
            u1=u+side*(w+.021)/2
            f.q(SHADE,(u1,-.056,z-h*.51),(u1,-.184,z-h*.51),
                (u1,-.184,z+h*.51),(u1,-.056,z+h*.51))
            f.b(EDGE,u1+side*.032,-.088,z,.057,.193,h+.109)
            f.b(IRON,u1-side*.029,-.067,z,.045,.057,h+.011)
        f.b(IRON,u,-.084,z+h*.096,w,.046,.043)
        f.b(EDGE,u,-.098,z+h*.5+.032,w+.164,.221,.098)
        f.b(DARK,u,-.104,z-h*.5+.006,w,.057,.037)
    f.b(STONE,u,-.093,z-h/2-.055,w+.249,.207,.112)
    if not rich:
        return
    for side in [-1,1]:
        f.b(EDGE,u+side*(w/2+.14),-.074,z,.15,.158,h+.204)
        f.panel(PALE,u+side*(w/2+.077),-.159,z,.029,h+.084)
    top=z+h/2+.071
    f.b(EDGE,u,-.086,top,w+.422,.178,.142)
    if rich==2:
        # Segmental pediment, keystone and deep projecting eyebrow.
        for i in range(8):
            def p(j,d):
                a=(j/8-.5)*1.707
                return (u+(w*.89+d)*sin(a),-.203,top-.696*w+(w*.94+d)*cos(a))
            f.q(CORNICE,p(i,0),p(i+1,0),p(i+1,.11),p(i,.11))
        f.b(CORNICE,u,-.165,top+.174,w+.477,.332,.068)
        f.b(LIGHT,u,-.219,top+.311,.174,.096,.267)
    else:
        f.b(CORNICE,u,-.171,top+.066,.199,.113,.274)


def railing(f,length,h=1.01,pitch=.154,foot=False,solid=False):
    if foot:
        f.b(STONE,0,0,.063,length,.18,.142,True)
    lo=.14 if foot else .016
    for z,t in [(lo+.079,.037),(h-.153,.036),(h,.048)]:
        f.b(IRON,0,0,z,length,.061,t,solid and z==h)
    n=max(2,round(length/pitch))
    for i in range(n+1):
        x=length*(i/n-.5)
        thick=i%10==0 or i==n
        a=.051 if thick else .024
        f.b(IRON,x,0,(h+lo)/2,a,a,h-lo+.024,solid and (i%4==0 or i==n))
        if thick:
            f.b(DARK,x,0,h+.026,.093,.093,.053)
            f.cylinder(IRON,x,0,h+.053,.058,.005,.161,5)
    f.b(BRASS,0,0,h+.023,length,.051,.009)


def wall(f,width,ornate,front,n=5,inner=False):
    """Typical pavilion section. The roof attic and stair towers have
    independent wall faces. The two major facades each have five bays."""
    height=24.53 if ornate else 23.72
    f.b(BASE,0,.086,(height-5.36)/2,width,.182,height+5.36,True)
    for h,t,d,m in [(-1.2,.289,.31,EDGE),(3.245,.14,.179,CORNICE),
                    (7.634,.20,.265,EDGE),(7.812,.086,.34,CORNICE),
                    (19.58,.171,.24,EDGE),(19.741,.075,.337,CORNICE),
                    (height-.644,.132,.26,STONE),(height-.284,.248,.45,EDGE),
                    (height-.088,.139,.606,CORNICE),(height+.014,.067,.694,SHADE)]:
        f.b(m,0,-d*.43,h,width+d,.99*d,t)
    step=width/n
    # Joints run across solid rustication only.
    for i in range(n+1):
        x=step*(i-n/2)
        length=step-1.654
        for j in range(10):
            left=max(-width/2,x-length/2)
            right=min(width/2,x+length/2)
            f.panel(SHADE,(left+right)/2,-.015,-.924+j*.431,right-left,.025)
        if i in (0,n):
            for k in range(7):
                z=3.496+k*.572
                f.panel(STONE,x+(.364 if i==0 else -.364),-.016,z,.699,.025)
    if front:
        for i in range(round(width/.375)):
            f.b(STONE,-width/2+.24+i*.375,-.23,height-.461,.185,.383,.204)
    for i in range(n):
        x=(i-(n-1)/2)*step
        for j,(z,h) in enumerate([(-2.288,1.269),(1.05,2.708),(5.384,2.905),
                                  (9.77,2.695),(13.753,2.597),(17.754,2.344),
                                  (21.992 if ornate else 21.647,2.908 if ornate else 2.34)]):
            rich=0
            if ornate and j>=2 and front:
                rich=2 if j in [4,6] else 1
            sash(f,x,z,1.422 if j else 1.183,h,3*i+j,rich)
            if j in (2,6) and ornate and front:
                g=f.wall(x,-.231,z-h*.5)
                railing(g,1.476,.553,.157)
            if not j and front:
                for b in range(-3,4):
                    f.panel(IRON,x+b*.149,-.089,z,.032,h)
            if j==1 and front:
                f.b(EDGE,x,-.087,2.536,1.652,.186,.259)
                f.b(CORNICE,x,-.143,2.537,.376,.132,.422)
        if front and ornate:
            f.b(EDGE,x,-.062,11.753,1.617,.128,.957)
            f.panel(STONE,x,-.133,11.753,1.402,.767)
            for j in range(-2,3):
                f.b(CORNICE,x+j*.232,-.174,11.754,.207,.058,.207,False,pi/4)
            f.b(CORNICE,x,-.134,7.448,.32,.246,.49)
        if front and ornate and i<n-1:
            # Diagonal inset stone between the upper arched pediments.
            for j in range(4):
                for k in range(5):
                    u=x+step/2+(j-1.5)*.449
                    z=20.30+.67*k
                    for s in [-1,1]:
                        f.stroke(SHADE,u-s*.224,z-.331,u+s*.224,z+.331,-.026,.014)
    if front and ornate:
        f.b(EDGE,0,-.208,7.801,3.747,.42,.879)
        f.panel(SHADE,0,-.429,7.812,3.392,.638)
        f.panel(CORNICE,0,-.455,7.812,3.254,.509)


def _hip(f,r,t,z,h,m,lines=0):
    for i in range(4):
        g=f.wall(0,0,0,i*pi/2)
        g.q(m,(-r,-r,z),(r,-r,z),(t,-t,z+h),(-t,-t,z+h))
        g.r(GREEN,(-r,-r,z),(-t,-t,z+h),.074 if r>5 else .036,5)
        for j in range(1,lines):
            frac=j/lines
            g.r(TILE if m==RUST else GREEN,((2*frac-1)*r,-r,z),((2*frac-1)*t,-t,z+h),.009,4)
    f.b('Roof',0,0,z+h,t*2,t*2,.073)


def _dormer(f,z):
    f.b(EDGE,0,1.74,z+1.669,5.36,4.613,4.717)
    g=f.wall(0,-.568,z)
    for i in (-1,0,1):
        sash(g,1.382*i,1.787,.91,3.371,i)
        g.panel(IRON,1.382*i,-.07,1.18,.937,.072)
        g.b(IRON,1.382*i,-.107,1.777,.047,.061,3.37)
    for x in [-2.138,-.687,.687,2.138]:
        g.b(CORNICE,x,-.097,1.787,.217,.251,3.691)
        g.b(STONE,x,-.157,3.584,.42,.316,.306)
    g.b(CORNICE,0,-.136,3.923,5.642,.369,.268)
    for j in range(-7,8):
        g.b(EDGE,.333*j,-.212,3.746,.107,.183,.169)
    for s in [-1,1]:
        g.b(STONE,s*2.486,-.126,1.819,.344,.284,3.857)
        g.b(EDGE,s*2.486,-.237,3.527,.415,.312,.231)
        for k in range(3):
            g.panel(SHADE,s*(2.418+.077*k),-.271,1.958,.025,2.693)
    g.t(EDGE,(-2.863,-.16,4),(2.863,-.16,4),(0,-.16,5.418))
    for s in [-1,1]:
        g.r(CORNICE,(s*2.96,-.281,3.964),(0,-.281,5.421),.131,5)
        g.q('Roof',(s*2.995,-.29,4),(s*2.995,4.17,4),(0,4.17,5.501),(0,-.29,5.501))
    g.r(STONE,(0,-.154,4.502),(0,-.232,4.502),.381,14)
    g.r(LIGHT,(0,-.232,4.502),(0,-.29,4.502),.28,14)


def _chimney(f,x,y,z):
    f.b(EDGE,x,y,z-4.33,1.164,1.231,8.66)
    for d,w,h,m in [(-1.11,1.219,.205,STONE),(-.834,1.281,.123,CORNICE),(-.119,1.353,.228,CORNICE),
                    (.019,1.414,.069,SHADE),(.065,1.117,.027,IRON)]:
        f.b(m,x,y,z+d,w,w,h)


def _finial(f):
    # Restored stone urns at the exposed corners of the Plant Pavilion.
    _lathe(f,[(.274,0),(.291,.058),(.181,.102),(.128,.202),(.133,.287),
         (.287,.351),(.357,.479),(.359,.676),(.233,.785),(.256,.84),
         (.194,.896),(.097,.914),(.109,.978),(.074,1.022),(0,1.058)],
         [EDGE,CORNICE,SHADE,STONE,EDGE,CORNICE,EDGE,STONE,CORNICE,
          LIGHT,EDGE,CORNICE,CORNICE,EDGE],10)
    for s in [-1,1]:
        for i in range(7):
            def p(j):
                a=pi*j/7
                return s*(.254+.204*sin(a)),0,.499+.201*cos(a)
            f.r(CORNICE,p(i),p(i+1),.036,5)
    for i in range(9):
        t=2*pi*i/9
        f.r(STONE,(.308*cos(t),.308*sin(t),.406),(.357*cos(t),.357*sin(t),.631),.038,5)


def _east_panel(f,w,axis):
    """A projecting cartouche, iron guards and arched upper sashes."""
    for j in range(5):
        x=(j-2)*w/5
        for side in [-1,1]:
            for a,b in [(8.285,11.287),(12.106,15.537),(16.28,19.114),
                        (20.075,23.379)]:
                f.b(EDGE,x+.993*side,-.079,(a+b)/2,.093,.174,b-a)
            for z in [11.74,15.759,19.473]:
                f.b(STONE,x+.892*side,-.107,z,.154,.227,.472)
        for level in (13.753,21.992):
            spring=level+(1.297 if level<15 else 1.454)
            for k in range(10):
                def pt(i,v,h):
                    u=i/5-1
                    return x+u*.902,v,spring+.219+.284*(1-u*u)+h
                f.q(EDGE,pt(k,-.212,-.047),pt(k+1,-.212,-.047),pt(k+1,-.212,.066),pt(k,-.212,.066))
                f.q(CORNICE,pt(k,-.212,.066),pt(k+1,-.212,.066),pt(k+1,-.017,.066),pt(k,-.017,.066))
        for s in [-1,1]:
            for j in range(5):
                theta=.92*pi*j/4
                f.r(EDGE,(x+.46*s,-.221,11.755),
                     (x+s*(.46-.192*cos(theta)),-.253,11.75+.196*sin(theta)),.052,5)
        if axis:
            # First seven rough-faced courses wrap the corner. The
            # window bays are kept clear, including the lower sills.
            rng=Random(86)
            for side in [-1,1]:
                for i in range(7):
                    a,b=sorted((x+side*.881,x+side*(w/10-.009)))
                    _band(f,a,b,-.321+i*.444,rng,.112)
    for s in [-1,1]:
        f.b(EDGE,s*1.227,-.429,7.733,.293,.249,.309)
        f.r(STONE,(s*1.227,-.539,7.733),(s*1.227,-.612,7.733),.088,9)


def _roof_plate(f,r,t,z0,z1,mat,sides=True):
    """Hipped slopes at the heights fitted to the raw returns along each face."""
    for j in range(4):
        g=f.wall(0,0,0,j*pi/2)
        g.q(mat,(-r,-r,z0),(r,-r,z0),(t,-t,z1),(-t,-t,z1))
        if sides:g.r(GREEN,(r,-r,z0),(t,-t,z1),.041,5)
    if t>0:
        f.q('Roof',(-t,-t,z1),(t,-t,z1),(t,t,z1),(-t,t,z1))


def _oculus(f,u,z,r,slope,radius=.435):
    """Pitched copper collar and oculus glass. The dark ventilator sits inside
    the lip. Back/front rings and rolled cap share a common local frame."""
    h=hypot(1,slope)
    def point(theta,rad,d):
        along=cos(theta)*rad
        return u+rad*sin(theta),-r+(along-d*slope)/h,z+(along*slope+d)/h
    rings=[(radius+.095,.015),(radius+.038,.073),(radius+.004,.211),
           (radius+.012,.224),(radius,.258),(radius-.067,.258),
           (radius-.09,.226),(radius-.093,.196)]
    for i in range(16):
        a,b=i*pi/8,(i+1)*pi/8
        for j,mat in enumerate((GREEN,PATINA,GREEN,GREEN,PATINA,GREEN,IRON)):
            f.q(mat,point(a,*rings[j]),point(b,*rings[j]),
                point(b,*rings[j+1]),point(a,*rings[j+1]))
        f.t(GLASS,point(a,*rings[-1]),point(b,*rings[-1]),point(0,0,.196))
    # A tile-colored drip edge over the bronze fastening at the sill.
    f.r(PATINA,point(pi,radius+.049,.036),point(pi,radius+.23,.086),.086,5)


def _tiles(g,r,t,start,top,ornate,east):
    """Narrow overlaps along the clay courses, moulded hips and rolled caps."""
    delta=r-t
    slope=(top-start)/delta
    n=round(hypot(delta,top-start)/(.231 if ornate else .31))
    for i in range(1,n):
        u=i/n
        d=r-delta*u
        h=start+(top-start)*u
        g.q(TILE,(-d,-d-.009,h),(d,-d-.009,h),(d-.008,-d-.006,h+.014),(-d+.008,-d-.006,h+.014))
        if east:
            # Small patches within a course vary with firing and watermarks.
            length=.554+((17*i)%7)*.213
            left=-d+.105+((i*733)%1153)/1153*(d*2-length-.26)
            right=left+length
            dh=.768*(top-start)/n
            g.q('Thirty fired clay' if i%3 else 'Thirty aged clay',
                (left,-d-.006,h+.013),(right,-d-.006,h+.013),
                (right,-d-.006+dh/slope,h+dh+.013),(left,-d-.006+dh/slope,h+dh+.013))
    g.r(PATINA,(r,-r,start),(t,-t,top),.093 if ornate else .047,6)
    g.r(GREEN,(-t,-t,top+.011),(t,-t,top+.011),.056,6)
    if not ornate:return
    for i in range(1,13):
        fac=i/13
        d=r-fac*delta
        h=start+(top-start)*fac
        g.r(GREEN,(d,-d,h),(d-.067,-d+.067,h+.067*slope),.112,6)
    # Two groups of paired apertures below the dormer and four in the
    # course above. Centers sit on the measured oblique plane.
    for level,xs in [(26.592,((3.864 if east else 4.38),7.514)),(30.773,(1.263,3.868))]:
        reset=r-(level-start)/slope
        for s in [-1,1]:
            for x in xs:
                if east:
                    _oculus(g,x*s,level,reset,slope,.392 if level>28 else .437)
                else:
                    q=(x*s,-reset-.218,level+.165)
                    g.r(PATINA,(x*s,-reset,level),q,.398,10)
                    g.r(IRON,q,(x*s,-reset-.259,level+.194),.296,10)


def _vent(f,x,y,z,w,d,metal=False):
    """Stepped curb and low parapet around the service blocks."""
    m=BASE if not metal else ASH
    f.b(m,x,y,z-2.837,w,d,5.674)
    for h,t,e,color in [(-.674,.071,.092,STONE),(-.093,.05,.081,EDGE),(.023,.08,.177,IRON)]:
        f.b(color,x,y,z+h,w+e,d+e,t)
    f.b('Roof',x,y,z+.078,w-.191,d-.189,.037)
    if metal:
        for j in range(8):
            f.b(IRON,x,y-d/2-.035,z-.806-j*.122,w*.753,.091,.079)
    else:
        for s in [-1,1]:
            for a in [-1,1]:
                f.b(EDGE,x+s*(w/2-.076),y+a*(d/2-.077),z-.158,.271,.274,.274)


def _ornate_cap(g):
    """Paired corner leaves and shallow rosette under the raking cornice.
    The particular relief pattern is illustrative at this image scale."""
    for s in (-1,1):
        for d,z,r,m in [(-.321,4.09,.037,EDGE),(-.294,3.923,.056,SHADE),(-.37,4.008,.053,CORNICE)]:
            g.r(m,(s*2.93,d,z),(0,d,z+1.461),r,6)
        g.r(GREEN,(s*2.971,-.319,4.076),(s*2.971,4.126,4.076),.033,5)
        for k in range(10):
            a=s*(.498+.218*k)
            z=5.225-.494*abs(a)
            g.b(EDGE,a,-.232,z,.121,.127,.114)
        # Narrow copper standing seams above the end bay.
        for i in range(1,7):
            y=-.291+i*.583
            g.r(REVEAL,(s*2.977,y,4.029),(0,y,5.527),.021,5)
        # Relief in the shallow spandrel.
        for i in range(9):
            x=.418+.173*i
            h=.251-.017*i
            anchor=(s*x,-.197,4.115)
            g.t(STONE,anchor,(s*(x+.18),-.267,4.143+h*.4),(s*(x+.057),-.181,4.108+h))
            g.t(EDGE,(s*(x+.057),-.181,4.108+h),(s*(x+.18),-.267,4.143+h*.4),(s*(x+.296),-.186,4.153+h))
        for i in range(7):
            a=i*pi/6
            g.r(STONE,(s*.524,-.211,4.402),
                (s*(.667+.159*cos(a)),-.245,4.422+.169*sin(a)),.033,5)
    g.r(IRON,(0,-.312,5.54),(0,4.176,5.54),.054,5)
    for j in range(14):
        a=j*pi/7
        def p(u,v,r):return sin(u)*r,v,4.527+cos(u)*r
        g.q(EDGE,p(a,-.301,.129),p(a+.104,-.323,.265),
            p(a+.221,-.38,.342),p(a+.331,-.323,.265))
        g.t(CORNICE,p(a,-.301,.129),p(a+.221,-.38,.342),p(a+.415,-.313,.128))
    g.r(EDGE,(0,-.312,4.53),(0,-.401,4.53),.132,10)
    for i in (-2.085,-.687,.687,2.085):
        for s in (-1,1):
            for k in range(4):
                a=k*pi*.25
                g.r(STONE,(i+s*.095,-.291,3.597),
                    (i+s*(.119+.074*cos(a)),-.342,3.613+.083*sin(a)),.031,5)
        g.b(CORNICE,i,-.223,3.387,.316,.111,.087)
        for k in (-1,0,1):
            g.panel(SHADE,i+.051*k,-.226,1.898,.019,2.726)

def _stack_flash(g,sign):
    # Use the overhanging ledge to cast a soft junction shadow at the tiles.
    for s in (-1,1):
        u=s*1.185
        x,_y,_z=g.p(u,0,0)
        z=24.486+(10.569-abs(x-298.768))*1.389
        z-=g.z
        g.b(GREEN,u,0,z+.077,.177,1.673,.239)
        g.b(REVEAL,u,0,z+.193,.197,1.657,.04)
        for j in range(-3,4):
            r=j*.329
            x,_,_=g.p(r,0,0)
            z=24.486+(10.569-abs(x-298.768))*1.389-g.z
            g.q(GREEN,(r-.168,s*.814,z+.233*sign+.252),
                (r+.168,s*.814,z-.233*sign+.252),
                (r+.168,s*.892,z-.233*sign-.065),
                (r-.168,s*.892,z+.233*sign-.065))


def _surround(f,x,y,z,w,d,material,r=.091,h=.129):
    """Continuous stone or metal coping, open in the middle."""
    for s in (-1,1):
        f.b(material,x,y+s*(d-r)*.5,z,w,r,h)
        f.b(material,x+s*(w-r)*.5,y,z,r,d-2*r,h)

def _stack35(f,x,y,z):
    """Stone shaft and deep corbelled cap. The 3 upper envelopes bracket
    the flue groups equally well even on separate east and west swaths.
    The shaft is narrower than the cap where it cuts the tile courses."""
    g=f.wall(x,y,z)
    _stack_flash(g,1 if x>0 else -1)
    g.b(EDGE,0,0,-4.836,2.262,1.459,9.216)
    for j in range(4):
        h=g.wall(0,0,0,j*pi/2)
        w,d=(2.262,1.459) if j%2==0 else (1.459,2.262)
        for s in (-1,1):
            h.b(CORNICE,s*(w*.5-.108),-d*.5-.021,-4.48,.206,.101,8.47)
            h.b(STONE,s*(w*.5-.15),-d*.5-.042,-.67,.199,.12,.678)
        for k in range(13):
            h.panel(SHADE,0,-d*.5-.006,-1.247-k*.414,w-.395,.019)
        # Inset panelled band near the cap
        h.panel(ASH,0,-d*.5-.016,-.699,w-.471,.527)
        h.panel(EDGE,0,-d*.5-.021,-.699,w-.556,.447)
        for k in range(3):
            h.b(STONE,(k-1)*.263,-d*.5-.028,-.718,.051,.053,.419)
    for a,b,c,m in [(-1.272,.094,.04,STONE),(-1.153,.148,.163,CORNICE),
                    (-1.06,.046,.221,SHADE),(-.983,.088,.095,EDGE),
                    (-.377,.167,.201,STONE),(-.284,.052,.336,SHADE),
                    (-.171,.167,.479,CORNICE),(-.092,.054,.57,EDGE)]:
        g.b(m,0,0,a,2.262+c,1.459+c,b)
    g.b(IRON,0,0,-.083,2.483,1.863,.071)
    _surround(g,0,0,-.031,2.658,1.885,EDGE,.117,.126)
    # Three recessed channels in the dark insert. Avoid coplanar caps.
    for i in (-1,0,1):
        g.b(REVEAL,i*.749,0,-.034,.69,1.373,.036)
        _surround(g,i*.749,0,.016,.706,1.414,BRASS,.033,.071)

def _equipment_house(f,x,y,w,d,top,base,*,style='limestone'):
    """A stepped enclosure on a curb with an exposed upper fascia."""
    g=f.wall(x,y,top)
    g.b(EDGE if style=='limestone' else ASH,0,0,(base-top)*.5-.079,w,d,top-base-.158)
    g.b(REVEAL,0,0,-.179,w+.105,d+.105,.085)
    g.b(EDGE,0,0,-.104,w+.18,d+.18,.104)
    g.b('Roof',0,0,-.052,w-.096,d-.096,.051)
    _surround(g,0,0,-.012,w+.231,d+.231,IRON,.168,.104)
    for a in range(4):
        q=g.wall(0,0,0,a*pi/2)
        span,depth=(w,d) if a%2==0 else (d,w)
        off=-depth/2
        if top-base>3:
            q.b(EDGE,0,off-.028,-.448,span+.056,.086,.078)
            q.panel(SHADE,0,off-.018,-.519,span,.02)
            for s in (-1,1):
                q.b(CORNICE,s*(span*.5-.119),off-.012,-1.802,.237,.064,2.821)
        if style=='metal':
            for m in range(1,round(span/.46)):
                q.b(IRON,-span/2+m*span/round(span/.46),off-.023,-1.754,.021,.031,2.293)

def _louver35(g,x,y,z,w,h):
    for s in (-1,1):
        g.b(IRON,x+s*(w-.042)/2,y-.042,z,.064,.106,h+.039)
        g.b(IRON,x,y-.041,z+s*h/2,w+.039,.104,.081)
    g.panel(IRON,x,y-.028,z,w,h)
    for i in range(1,round(h/.084)):
        zh=z-h/2+i*h/round(h/.084)
        g.q(REVEAL,(x-w/2,y-.127,zh-.032),(x+w/2,y-.127,zh-.032),
            (x+w/2,y-.042,zh+.037),(x-w/2,y-.042,zh+.037))
    for i in range(1,round(w/.73)):
        g.b(IRON,x-w*.5+i*w/round(w/.73),y-.131,z,.031,.046,h)

def _flat_deck(f,x0,x1,y0,y1,z,z0,fall):
    """Very low pitch, a linear high point at the inside of the deck."""
    def cap(x,y):return z+fall*((x-x1)+(y-y1))
    p=((x0,y0),(x1,y0),(x1,y1),(x0,y1))
    top=[(x,y,cap(x,y)) for x,y in p]
    f.q('Roof',*top)
    for i,(ax,ay) in enumerate(p):
        bx,by=p[(i+1)%4]
        f.q(BASE,(ax,ay,z0),(bx,by,z0),top[(i+1)%4],top[i])
        f.r(IRON,top[i],top[(i+1)%4],.051,5)
    for j in range(1,round((y1-y0)/1.1)):
        y=y0+j*(y1-y0)/round((y1-y0)/1.1)
        f.q(REVEAL,(x0,y,cap(x0,y)+.008),(x1,y,cap(x1,y)+.008),
            (x1,y+.026,cap(x1,y+.026)+.008),(x0,y+.026,cap(x0,y+.026)+.008))

def _service_north(f):
    # Both design strips cross a shallow SW return dropping ~0.18m over
    # its width and depth. Above it are two offset caps and a low return.
    _flat_deck(f,-12.115,-4.521,-11.293,.376,33.341,25.39,.0118)
    _equipment_house(f,-4.078,-7.587,.979,7.424,34.112,31.335)
    _equipment_house(f,-3.367,-.896,4.021,5.781,38.61,31.291)
    _equipment_house(f,-6.997,-2.692,3.809,4.317,39.433,32.191,style='metal')
    _equipment_house(f,-7.165,1.319,4.307,3.356,35.522,31.439)
    _equipment_house(f,-6.637,.973,2.857,2.418,36.255,34.366,style='metal')
    for j in range(-2,3):
        f.b(ASH,-6.954+.514*j,-2.801,39.522,.442,2.747,.25)
        f.b(REVEAL,-6.954+.514*j,-2.801,39.67,.374,2.617,.052)
        for k in range(5):
            f.b(IRON,-6.954+.514*j,-1.727-k*.533,39.702,.388,.047,.055)
    _louver35(f,-6.995,-4.864,38.307,2.858,1.284)
    _louver35(f.wall(-8.919,-2.686,0,-pi/2),0,0,37.748,2.917,1.726)
    _louver35(f.wall(-6.669,2.192,0,pi),0,0,35.839,2.223,.436)
    # Raised curb of the short access panel at the south face.
    f.b(EDGE,-6.805,-5.159,35.228,1.788,.624,4.222)
    f.b(IRON,-6.805,-5.175,37.333,1.923,.75,.079)
    f.b(REVEAL,-6.805,-5.488,35.864,1.343,.081,2.326)
    f.b(ASH,-6.805,-5.548,35.864,1.217,.056,2.204)
    f.b(IRON,-7.292,-5.65,35.693,.071,.199,.175)
    for i in range(8):
        z=34.737-.183*i
        f.b(ASH,-6.805,-5.643-i*.288,(33.173+z)/2,1.776,.299,z-33.173)
        f.b(IRON,-6.805,-5.735-i*.288,z,1.818,.137,.039)
    for s in (-1,1):
        a=-6.805+s*.956
        for i in (0,1,2):
            f.b(IRON,a,-5.658-i*1.003,35.154-i*.642,.05,.051,1.124)
            f.b(IRON,a,-5.658-i*1.003,34.657-i*.642,.221,.081,.207)
        for k in (0,1):
            f.r(IRON,(a,-5.577,35.714-.423*k),(a,-7.764,34.365-.423*k),.024,5)
    for u in range(8):
        v=-9.585+.82*u
        f.b(EDGE,-12.173,v,30.526,.165,.133,4.339)
    for u in range(4):
        for a in (-1,1):
            f.panel(IRON,-11.17+u*1.677+a*.316,-11.338,30.526,.565,1.786)
            f.panel('Glass2',-11.17+u*1.677+a*.316,-11.354,30.528,.494,1.693)
        f.b(EDGE,-11.17+u*1.677,-11.353,29.544,1.487,.172,.137)
    for y in (-10.871,):
        for s in range(5):
            f.b(IRON,-11.494+s*1.557,y,33.629,.056,.057,1.062)
        for z in (33.748,34.149):
            f.b(IRON,-8.379,y,z,6.237,.06,.05)
    # Bronze exhaust cowls, with two distinct heights along the east edge.
    for x,y,w,d,z in [(6.184,-4.164,1.736,1.351,36.289),
                      (6.314,3.981,1.568,1.357,34.809),(-10.479,6.134,1.948,2.254,35.403)]:
        g=f.wall(x,y,z)
        g.b(EDGE,0,0,-3.585,w,d,5.852)
        g.b(EDGE,0,0,-.746,w+.186,d+.199,.165)
        g.b(GREEN,0,0,-.634,w+.321,d+.33,.081)
        g.b(IRON,0,0,-.365,w-.178,d-.191,.461)
        for s in (-1,1):
            for a in (-1,1):
                g.b(IRON,s*(w/2-.039),a*(d/2-.028),-.36,.082,.081,.538)
        g.b(IRON,0,0,-.112,w+.482,d+.452,.075)
        g.b(PATINA,0,0,-.058,w+.562,d+.536,.044)
        g.b(GREEN,0,0,-.024,w+.404,d+.363,.048)
        if x>0:
            for m in (0,1):g.b(IRON,0,0,-.513+m*.182,w-.082,d-.099,.047)
        else:
            # Continuous support behind the top storey.
            g.b(BASE,0,0,-5.998,w,d,.689)
    for x,y,z in [(3.423,-1.065,33.718),(3.913,-.794,33.569),(.421,3.322,33.88)]:
        f.cylinder(REVEAL,x,y,z-.302,.241,.241,.334,10)
        f.cylinder(IRON,x,y,z,.116,.106,.361,10)
        f.cylinder(STONE,x,y,z+.332,.144,.194,.069,10)

def _north_fascia(f):
    # Projecting strip and shallow standing-seam roof on the north elevation.
    # Apart from this central bay the tile profile returns normally to corners.
    g=f.wall(0,0,0,pi)
    g.b(BASE,0,-10.554,30.311,14.679,1.246,2.839)
    g.b(EDGE,0,-11.177,28.956,14.782,.388,.182)
    g.b(IRON,0,-11.214,31.648,14.86,.202,.196)
    g.b(ASH,0,-11.198,30.521,14.721,.128,2.229)
    for i in (-1,0,1):
        p=g.wall(i*4.79,-11.298,30.321)
        p.panel(IRON,0,-.034,0,4.088,2.126)
        for j in (-1,0,1):
            sash(p,1.317*j,.06,1.204,1.883,j+i,1)
        for s in (-1,1):
            p.b(EDGE,s*2.174,-.098,.002,.375,.246,2.591)
            p.b(STONE,s*2.174,-.153,1.239,.483,.314,.127)
    for j in range(22):
        x0,x1=-7.478+j*.6798,-7.478+(j+1)*.6798
        g.q('Roof',(x0,-11.59,31.727),(x1,-11.59,31.727),(x1,-9.412,32.617),(x0,-9.412,32.617))
        g.q(REVEAL,(x0,-11.59,31.727),(x0,-11.59,31.843),(x1,-11.59,31.843),(x1,-11.59,31.727))
        g.q(REVEAL,(x0,-11.59,31.843),(x1,-11.59,31.843),(x1,-9.412,32.698),(x0,-9.412,32.698))
        g.r(GREEN,(x0,-11.588,31.857),(x0,-9.416,32.719),.019,5)
        g.r(GREEN,(x0,-9.412,32.698),(x1,-9.412,32.698),.034,5)
    for s in (-1,1):
        x=s*7.478
        g.t(REVEAL,(x,-11.588,31.724),(x,-11.588,31.846),(x,-9.411,32.695))
        g.t(REVEAL,(x,-11.588,31.724),(x,-9.411,31.742),(x,-9.411,32.695))
        g.b(GREEN,x,-11.511,31.772,.062,.111,.174)

def _service_south(f):
    # Gray stacked head and the west return are clearly visible between
    # the two western roof planes on the oblique view.
    _flat_deck(f,-11.837,-4.047,-1.723,11.687,28.771,23.728,.0049)
    _equipment_house(f,-6.02,3.159,3.918,5.244,33.105,27.267)
    _equipment_house(f,-7.336,3.195,3.219,2.791,34.958,28.131,style='metal')
    _louver35(f,-7.384,1.769,34.272,2.421,.754)
    _louver35(f.wall(-8.956,3.186,0,-pi/2),0,0,33.559,2.045,1.447)
    for i in (-1,0,1):
        f.b(GREEN,-7.22+i*.679,3.107,35.039,.598,1.627,.195)
        f.b(PATINA,-7.22+i*.679,3.107,35.133,.636,1.664,.065)
    # Low gutter crossing the walkway to the west.
    f.b(ASH,-9.64,5.786,28.993,.336,9.569,.558)
    f.b(IRON,-9.64,5.786,29.301,.38,9.612,.07)
    for i in range(5):
        f.b(GREEN,-9.64,1.206+2.148*i,29.31,.437,.121,.153)
    for i in (-1,1):
        f.b(IRON,-7.502,3.208+2.737*i,33.277,1.466,.166,.479)



def _soffits(f):
    """Northeast top storey with its wide lights, copper flashing,
    paired kitchen windows and four short flues visible over the eaves."""
    for z,w,h,count in [(23.71,22.657,2.184,5),(25.894,20.773,2.986,8),(28.88,20.773,2.883,5)]:
        f.b(BASE,0,0,z+h*.5,w,w,h)
        f.b(EDGE,0,0,z+h,w+.31,w+.31,.211)
        if z>28:
            f.b(PATINA,0,0,z+h+.061,w+.461,w+.461,.147)
            f.b(GREEN,0,0,z+h-.126,w+.282,w+.282,.077)
        for j in range(4):
            g=f.wall(0,0,0,j*pi/2).wall(0,-w/2,0)
            if z>28:
                for i in (-1,0,1):
                    x=i*4.055
                    for k in [-1,0,1]:
                        sash(g,x+k*1.107,z+1.517,.983,1.794,k+j)
                    g.b(EDGE,x,-.143,z+2.514,3.528,.294,.16)
                    g.b(STONE,x,-.143,z+.521,3.514,.285,.123)
                for s in [-1,1]:
                    sash(g,8.139*s,z+1.524,1.721,2.01,j)
                    g.b(IRON,8.139*s,-.057,z+1.524,.057,.061,1.987)
                    g.b(EDGE,9.74*s,-.105,z+1.459,.555,.25,2.761)
                    g.b(CORNICE,9.74*s,-.223,z+2.644,.711,.296,.224)
                for k in range(-16,17):g.b(EDGE,k*.622,-.116,z+h-.238,.142,.286,.156)
            else:
                for i in range(count):
                    x=(i-(count-1)/2)*w/count
                    sash(g,x,z+h*.49,1.044 if count>6 else 1.31,h*.661,i+j)
            if z<25:
                for x in (-10.845,10.845):
                    g.b(CORNICE,x,-.053,z+1.08,.579,.189,2.06)
                for s in [-1,1]:
                    g.b(STONE,8.79*s,-.171,z+h+.054,5.811,.34,.094)
    # Kettle roof. Its old shape contained a too-tall upper glass floor and
    # a full-height green pyramid in the wrong place.
    _roof_plate(f,10.59,.739,31.769,34.415,RUST,False)
    for j in range(4):_tiles(f.wall(0,0,0,j*pi/2),10.59,.739,31.769,34.415,False,True)
    _service_north(f)
    _north_fascia(f)


def _roof(f,ornate):
    if not ornate:
        _soffits(f)
        return
    east=f.x>290
    north=f.y>-210
    start=24.486
    r=10.569
    # The tiled eaves break to a shallow upper field instead of carrying
    # the steep slope all the way to the ridge. Four independent pavilions.
    if east:dx,dy,t,top,ridge=.061,.108,4.462,33.012,34.276
    elif north:dx,dy,t,top,ridge=.392,-.331,4.233,33.284,33.284
    else:dx,dy,t,top,ridge=.23,-.062,4.57,32.859,34.203
    roof=f.wall(dx,dy,0)
    f.b(STONE,0,0,24.407,23.328,23.328,.246)
    _roof_plate(roof,r,t,start,top,RUST,False)
    if ridge>top:_roof_plate(roof,t,.234,top,ridge,'Roof')
    for j in range(4):
        g=f.wall(0,0,0,j*pi/2)
        _tiles(roof.wall(0,0,0,j*pi/2),r,t,start,top,True,east)
        g.b(EDGE,0,-11.501,24.69,23.462,.293,.261)
        g.b(CORNICE,0,-11.521,25.353,23.532,.436,.156)
        g.b(SHADE,0,-11.529,25.268,23.332,.293,.044)
        for k in range(-34,35):
            if abs(k)>8:
                g.b(EDGE,.331*k,-11.5,25.029,.158,.212,.512)
                if east:
                    g.b(CORNICE,.331*k,-11.5,25.211,.187,.245,.087)
                    g.b(CORNICE,.331*k,-11.5,24.851,.187,.245,.094)
        _dormer(g.wall(0,-11.134,0),24.52)
        if east and j in (0,1):_ornate_cap(g.wall(0,-11.702,24.52))
        if east:
            for k in (-10.905,-7.32,-3.691,3.691,7.32,10.905):
                g.b(EDGE,k,-11.531,25.066,.479,.391,.651)
                g.b(CORNICE,k,-11.531,25.39,.556,.486,.168)
            _finial(g.wall(11.019,-11.018,25.438))
        else:
            g.cylinder(EDGE,11.043,-11.041,25.427,.348,.208,.371,8)
            g.cylinder(CORNICE,11.043,-11.041,25.798,.221,.419,.494,8)
            g.cylinder(EDGE,11.043,-11.041,26.292,.431,.138,.201,8)
    if east:
        # The chimneys stand in pairs on the two *east/west* roof slopes.
        # One per quadrant at 90-degree intervals visibly misses both pairs.
        for x,y,h in ((8.094,5.479,34.917),(8.077,-5.451,34.951),(-8.142,-5.377,34.965)):
            _stack35(f,x,y,h)
        _service_south(f)
        for y in (-1,1):
            g=f.wall(0,0,0,y*pi/2)
            for k in range(-5,6):
                g.b(GREEN,k*.797,-4.53,33.058,.061,.211,.108)
    elif north:
        _vent(f,.18,-.777,36.156,4.652,3.843,True)
        for x,y in ((-3.151,5.877),(3.658,5.936),(6.47,-3.779)):
            _chimney(f,x,y,34.542)
        _vent(f,0,-8.201,28.631,19.714,6.817)
    else:
        for s in (-1,1):
            _vent(f,s*4.298,-.052,37.048,5.114,3.568,True)
            _vent(f,s*9.142,.018,28.52,4.601,12.039)
            f.b(GREEN,s*9.161,.018,28.688,4.811,12.162,.187)


def pavilion(cx,cy,north=False,west=False):
    f=Frame(cx,cy,0)
    ornate=west or not north
    f.b(BASE,0,0,9.46,23.11,23.11,29.4,True)
    for a in range(4):
        g=f.wall(0,0,0,a*pi/2).wall(0,-HALF,0)
        outer=(a==2 if north else a==0) or (a==3 if west else a==1)
        wall(g,HALF*2,ornate,outer)
        if not west and ornate and outer:
            _east_panel(g,2*HALF,a in (0,1))
        if not west and a==(0 if north else 2):
            _return(g,2*HALF,5)
    _roof(f,ornate)


def _link(x0,x1,y0,y1,h,axis=0):
    block(BASE,x0,x1,y0,y1,-5.34,h,True)
    block(EDGE,x0-.092,x1+.092,y0-.096,y1+.096,h-.31,h)
    block('Roof',x0,x1,y0,y1,h,h+.054)
    f=Frame((x0+x1)/2,(y0+y1)/2,0)
    for j in [axis,axis+2]:
        w,d=(x1-x0,y1-y0) if not j%2 else (y1-y0,x1-x0)
        g=f.wall(0,0,0,j*pi/2).wall(0,-d/2,0)
        n=max(2,round(w/3.05))
        for i in range(n):
            for k in range(int((h+1)/4)):
                sash(g,w*((i+.5)/n-.5),1.226+k*4.01,1.347,2.458,k-i)
        for z in (3.31,7.72,19.27):
            if z<h:
                g.b(EDGE,0,-.086,z,w,.202,.179)


def _towers(f):
    # Rectangular pavilions. The returned points at 37 m cluster tightly
    # around x 301.8 and y -215.4 / -203.18. The ridge runs east-west.
    for u in (-6.647,5.544):
        g=f.wall(u,3.035,0)
        g.b(BASE,0,0,31.214,3.763,6.193,6.284)
        for z,w,d,h,m in [(34.187,3.906,6.298,.116,EDGE),
                         (34.317,3.996,6.424,.151,CORNICE),(34.452,4.148,6.591,.109,GREEN)]:
            g.b(m,0,0,z,w,d,h)
        for j in range(4):
            k=g.wall(0,0,0,j*pi/2)
            d,w,t,r=(3.33,2.146,.909,1.27) if j%2==0 else (2.146,3.33,1.27,.909)
            k.q(PATINA,(-w,-d,34.477),(w,-d,34.477),(t,-r,37.79),(-t,-r,37.79))
            k.r(GREEN,(w,-d,34.477),(t,-r,37.79),.066,6)
            k.r(GREEN,(t,-r,37.79),(-t,-r,37.79),.069,6)
            for i in range(-4,5):
                k.r(GREEN,(w*i/5,-d-.021,34.477),(t*i/5,-r-.021,37.79),.017,4)
            h=k.wall(0,-(3.1 if j%2==0 else 1.887),0)
            for x in ([-1.441,1.441] if j%2 else [0]):
                sash(h,x,31.677,.913,2.009,j)
                h.b(EDGE,x,-.121,32.758,1.321,.232,.161)
            for x in range(-4,5):
                h.b(STONE,x*(w-.25)/4,-.074,34.037,.223,.233,.184)
        g.b(GREEN,0,0,37.784,1.927,2.636,.12)
        for j in [-1,1]:
            g.r(IRON,(.815*j,-1.26,37.751),(.815*j,-1.26,38.291),.026,6)
        g.r(IRON,(-.837,-1.26,37.96),(.837,-1.26,37.96),.031,6)
    railing(f.wall(-.481,.024,28.891),8.228,1.005)
    f.b(EDGE,0,-.098,24.98,15.412,.237,.183)
    for i in range(-2,3):
        sash(f,2.839*i,23.655,1.625,2.259,i)
    for i in range(-3,4):
        sash(f,-.48+i*1.159,26.645,1.01,1.948,i)
    f.b(PATINA,-.48,-.093,28.887,8.37,.218,.081)
    f.b(EDGE,-.48,-.103,25.318,8.373,.273,.124)


def _flowering_branch(x,y,z,theta,rng,flower):
    """Tapered leaf draped on the shoot, or a dogwood-like rosette."""
    u,v=cos(theta),sin(theta)
    mid=(x,y,z)
    if flower:
        cols=('Thirty petal','Thirty ivory','Thirty blush','Thirty petal')
        for k in range(4):
            a=theta+k*pi/2
            x1,y1=cos(a),sin(a)
            side=rng.uniform(.017,.028)
            dx,dy=x+.041*x1,y+.041*y1
            h=z+rng.uniform(-.012,.049)
            W.q(cols[k],mid,(dx-side*y1,dy+side*x1,h),(x+.069*x1,y+.069*y1,h+.009),
                (dx+side*y1,dy-side*x1,h))
        W.t('Thirty honey',(x-.012,y-.01,z+.007),(x+.01,y+.018,z+.017),(x+.007,y-.018,z+.017))
    else:
        h=rng.uniform(-.072,.062)
        w=rng.uniform(.022,.039)
        length=rng.uniform(.092,.18)
        W.q(rng.choice((LEAF,FRESH,'Thirty green','Thirty olives')),
           mid,(x+length*u*.46-v*w,y+length*v*.46+u*w,z+h*.38-.008),
           (x+length*u,y+length*v,z+h),
           (x+length*u*.53+v*w,y+length*v*.53-u*w,z+h*.46+.017))


def _band(f,x0,x1,z,rng,depth=.123):
    # A tooled block has a recessed top joint, a rough central belt and
    # a dressed bevel. The variation breaks a uniform razor-straight edge.
    w=x1-x0
    if w<.01:return
    d=depth+rng.uniform(-.018,.012)
    rows=[(-.213,.011),(-.177,d*.656),(-.103,d),(.074,d),(.121,d*.636),(.19,.008)]
    n=max(1,round(w/.368))
    def post(i):
        return [(x0+w*i/n,-v+rng.uniform(-.009,.009) if j in (2,3) else -v,
                 z+h+rng.uniform(-.016,.016) if j in (2,3) else z+h) for j,(h,v) in enumerate(rows)]
    p=post(0)
    for i in range(n):
        q=post(i+1)
        for j,m in enumerate((SHADE,STONE,EDGE,CORNICE,EDGE)):
            f.q(m,p[j],q[j],q[j+1],p[j+1])
        if i==0 or i==n-1:
            for strip in ([p,q] if n==1 else [p if i==0 else q]):
                x=strip[0][0]
                for a,b in zip(strip,strip[1:]):
                    f.q(STONE,(x,.001,a[2]),a,b,(x,.001,b[2]))
        p=q


def _inset(f,x,z,w,h,mat=PANE,arched=False):
    """Make a true stone recess around the iron sash."""
    spring=z+h/2
    f.panel(REVEAL,x,-.018,z,w+.106,h+.134)
    f.panel(IRON,x,-.032,z,w+.055,h+.056)
    f.panel(mat,x,-.043,z,w-.072,h-.063)
    f.b(IRON,x,-.062,z+h*.116,w,.041,.061)
    f.b(CORNICE,x,-.095,z-h/2-.085,w+.237,.192,.152)
    for s in [-1,1]:
        f.b(IRON,x+s*(w/2-.015),-.069,z,.044,.083,h+.016)
        f.b(EDGE,x+s*(w/2+.119),-.075,z,.145,.155,h+.18)
        f.b(CORNICE,x+s*(w/2+.184),-.151,z,.049,.031,h+.248)
    if arched:
        for i in range(12):
            def pt(k,y,off):
                u=k/6-1
                return x+(w/2+.032)*u,y,spring+.158*(1-u*u)+off
            f.q(mat,pt(i,-.041,-.063),pt(i+1,-.041,-.063),pt(i+1,-.041,0),pt(i,-.041,0))
            f.q(IRON,pt(i,-.077,-.015),pt(i+1,-.077,-.015),pt(i+1,-.077,.049),pt(i,-.077,.049))
            f.q(EDGE,pt(i,-.077,.049),pt(i+1,-.077,.049),pt(i+1,-.16,.049),pt(i,-.16,.049))
            f.q(CORNICE,pt(i,-.16,.049),pt(i+1,-.16,.049),pt(i+1,-.16,.164),pt(i,-.16,.164))
            f.q(EDGE,pt(i,-.16,.164),pt(i+1,-.16,.164),pt(i+1,-.003,.164),pt(i,-.003,.164))
    else:
        f.b(EDGE,x,-.116,spring+.123,w+.492,.244,.258)
        f.b(CORNICE,x,-.241,spring+.207,w+.702,.309,.116)
        for s in [-1,1]:
            f.b(STONE,x+s*(w/2+.071),-.218,spring-.022,.206,.149,.271)
            f.b(CORNICE,x+s*(w/2+.071),-.281,spring-.022,.146,.046,.174)
            f.b(SHADE,x+s*(w/2+.071),-.308,spring-.022,.094,.013,.112)
    for s in (-1,1):
        f.b(SHADE,x+s*(w/2+.047),-.068,z-h/2-.212,.177,.146,.127)


def _court_stone(f):
    rng=Random(1822)
    # The two return faces carry finish courses through to the garden.
    for side in (-1,1):
        for j in range(7):
            z=-.321+j*.444
            for a,b in [(2.063,5.336),(6.954,7.72)]:
                _band(f,min(side*a,side*b),max(side*a,side*b),z,rng)
        _inset(f,side*6.138,.938,1.273,2.564,PANE)
        f.b(CORNICE,side*4.885,-.149,2.707,5.809,.31,.163)
        f.b(CORNICE,side*4.885,-.131,-.659,5.809,.285,.213)
        f.b(EDGE,side*1.746,-.15,-.115,.529,.344,4.364)
        f.b(CORNICE,side*1.75,-.227,1.696,.592,.474,.609)
        for i in range(5):
            f.b(EDGE,side*1.744,-.328,-.289+i*.393,.505,.039,.38)
        # A pair of oval-head wall washers in front of the court windows.
        x=side*4.276
        f.r(DARK,(x,-.067,4.341),(x,-.468,4.633),.033,8)
        f.b(IRON,x,-.381,4.573,.239,.465,.071)
        f.b(PEARL,x,-.382,4.534,.184,.368,.02)
        f.b(DARK,x,-.065,4.341,.131,.128,.228)
        f.r(DARK,(x,-.076,2.783),(x,-.076,4.318),.016,5)
        f.r(DARK,(x,-.076,2.782),(side*5.426,-.076,2.782),.016,5)
        for x in [2.428,3.968]:
            f.b(IRON,side*x,-.098,-1.967,.987,.19,1.381)
            for k in range(6):
                f.b(DARK,side*x+(k-2.5)*.149,-.257,-1.967,.035,.053,1.422)
            f.b(EDGE,side*x,-.141,-1.179,1.225,.281,.133)
    for j in range(11):
        u=j/5-1
        f.b(EDGE,1.577*u,-.182,1.945+.143*(1-u*u),.312,.369,.604)
    f.b(CORNICE,0,-.223,2.148,.521,.49,.544)
    f.panel(SHADE,0,-.473,2.185,.294,.359)
    f.panel(CORNICE,0,-.478,2.185,.23,.292)


def _return(f,width,n):
    rng=Random(931)
    # Only the exposed court-facing end of each inner elevation.
    # The east end of the north-facing wall is at negative local u.
    axis=-1 if f.c<0 else 1
    w=width/n
    for j in range(7):
        z=-.321+.444*j
        for left,right in [(2*w+.867,2.5*w),(1.215*w,2*w-.89)]:
            a,b=sorted((left*axis,right*axis))
            _band(f,a,b,z,rng)
    x=2*w*axis
    f.b(EDGE,2.015*w*axis,-.107,2.673,4.567,.257,.187)
    f.b(CORNICE,2.015*w*axis,-.132,-.659,4.589,.304,.212)
    f.b(IRON,x,-.103,-2.184,1.249,.094,1.338)
    for u in range(-3,4):
        f.b(IRON,x+u*.166,-.163,-2.189,.032,.037,1.387)
    if axis<0:
        g=f.wall(x,-.407,3.884)
        g.b(EDGE,0,0,-.114,2.35,.881,.238)
        g.b(CORNICE,0,-.398,.017,2.488,.165,.104)
        railing(g.wall(0,-.395,0),2.32,.732,.139)
        for s in [-1,1]:
            railing(g.wall(s*1.09,-.016,0,pi/2),.805,.732,.156)
            g.r(EDGE,(.83*s,.327,-.72),(.83*s,-.271,-.19),.112,6)
            g.b(EDGE,.83*s,.252,-.411,.258,.294,.614)


def _corbel(f,x,z):
    g=f.wall(x,0,z)
    # Shallow arc extruded across each limestone knee. The two volutes
    # and stepped block beneath catch light from the court.
    def pt(j,s):
        a=pi*j/24
        return .144*s,-.219-2.841*(1-cos(a)),-1.579+1.258*sin(a)
    for i in range(12):
        g.q(CORNICE,pt(i,-1),pt(i,1),pt(i+1,1),pt(i+1,-1))
        for s in [-1,1]:
            a,b=pt(i,s),pt(i+1,s)
            g.q(EDGE,a,b,(b[0],b[1],-.223),(a[0],a[1],-.223))
    for d,h,w,v,m in [(-.177,-1.469,.407,.379,EDGE),(-.166,-1.654,.399,.291,STONE),
                       (-.247,-1.327,.477,.089,CORNICE),(-.215,-1.903,.391,.263,EDGE)]:
        g.b(m,0,d,h,w,-d*1.87,v)
    for s in [-1,1]:
        g.b(CORNICE,s*.112,-.416,-1.61,.088,.114,.355)
        g.r(CORNICE,(s*.096,-.327,-1.994),(s*.096,-.499,-1.994),.068,8)
    g.r(CORNICE,(-.211,-.444,-1.463),(.211,-.444,-1.463),.146,12)
    g.r(SHADE,(-.224,-.444,-1.463),(.224,-.444,-1.463),.089,10)
    g.r(EDGE,(-.231,-.444,-1.463),(.231,-.444,-1.463),.043,10)
    g.b(CORNICE,0,-.464,-1.312,.427,.409,.099)


def _balconies(f):
    for i,z in enumerate([7.43,11.153,14.866,18.503,22.1]):
        depth=3.31
        f.b(EDGE,0,-1.643,z-.106,10.221,depth,.207)
        f.b(CORNICE,0,-3.298,z-.092,10.451,.121,.236)
        f.b(IRON,0,-3.386,z+.014,10.473,.083,.079)
        railing(f.wall(0,-3.274,z),10.194,.974,.176)
        for s in [-1,1]:
            railing(f.wall(s*5.076,-1.643,z,pi/2),depth,.974,.176)
        # Paired kicker rails and iron rings just below the top bar.
        for j in range(-26,27):
            x=j*.176
            for k in range(6):
                a=k*pi/3
                b=a+pi/3
                f.stroke(IRON,x+.056*cos(a),z+.728+.058*sin(a),
                         x+.056*cos(b),z+.728+.058*sin(b),-3.297,.013)
        for j in range(-5,6):
            f.b(CORNICE,j*.938,-1.653,z-.267,.072,3.254,.12)
        for j in (-1.5,-.5,.5,1.5):
            x=j*2.814
            f.b(STONE,x,-1.59,z-.311,.215,3.263,.259)
            _corbel(f,x,z)
        f.b(CORNICE,0,-2.497,z-.438,9.11,.149,.159)
        for j in [-1,0,1]:
            _inset(f,2.814*j,z-1.856,1.362,2.562,
                   (PANE,BLUE,'Glass4',GLASS,'Glass2',PANE)[(j+i)%6],True)
        for s in [-1,1]:
            sash(f,6.133*s,z-1.849,1.178,2.246,i)
    _court_stone(f)


def _scroll(f,x,z,r,s):
    a=None
    for i in range(17):
        theta=i*.477
        rad=r*(1.-i*.05)
        b=(x+s*(r-rad*cos(theta)),0,z+rad*sin(theta))
        if a:
            f.r(IRON,a,b,.018-i*.00044,5)
        a=b


def _vestibule(f):
    """Three glazed faces and the shadowed flight seen behind closed doors.
    The real glass skin is in vestibule.js. All posts are self supporting.
    Only the street-side walk is public in the game."""
    # Six shallow treads behind the street doors, leading to a second
    # closed pair. No replica of the apartments or resident lobby beyond.
    f.b(EDGE,0,-1.46,-2.751,2.69,2.854,.639,True)
    f.b('Thirty mat',0,-2.323,-2.414,1.794,.984,.022)
    for i in range(6):
        top=-2.426+.144*(i+1)
        y=-1.796+i*.257
        f.b('Columbia_Marble',0,y,top-.492,2.461,.257,.984)
        f.b(CORNICE,0,y-.126,top-.016,2.464,.04,.034)
        f.b(BRASS,0,y-.11,top+.003,2.445,.014,.005)
    f.b(EDGE,0,-.16,-1.961,2.443,.344,.797)
    f.b(IRON,0,-.084,-.167,2.142,.139,2.776)
    for s in [-1,1]:
        for face,x,w in [('leaf',.372,.664),('fixed',.904,.262)]:
            f.panel('Thirty inner pane',s*x,-.157,-.452,w,1.998)
            f.panel(PANE,s*x,-.159,-.486,w-.054,1.732)
            f.panel('Thirty honey',s*x,-.164,.117,w-.079,.679)
            f.b(BRASS,s*x,-.174,-.901,w,.024,.036)
            f.b(BRASS,s*x,-.174,-1.419,w,.024,.095)
            f.panel('Thirty honey',s*x,-.157,.919,w,.531)
        f.b(BRASS,s*.119,-.229,-.496,.031,.067,.485)
        f.b(BRASS,s*.741,-.186,-.176,.053,.058,2.789)
        f.b(EDGE,s*1.137,-.184,-.428,.147,.335,3.304)
        for d in [0,1]:
            y=-.427-1.242*d
            z=-1.522-.774*d
            f.r(IRON,(s*1.091,y,z),(s*1.091,y,z+.924),.02,7)
        f.r(BRASS,(s*1.091,-.306,-.548),(s*1.091,-1.851,-1.458),.026,8)
        f.r(BRASS,(s*1.091,-1.851,-1.458),(s*1.091,-2.101,-1.458),.026,8)
    f.b(BRASS,0,-.175,.588,2.129,.032,.067)
    f.b(BRASS,0,-.177,-.455,.033,.045,2.109)
    # Black riveted metal and narrow transom lights. The front lower
    # cross-rails carry the collision on either half of the double door.
    for s in [-1,1]:
        for y in [-.123,-2.785]:
            f.b(IRON,s*1.345,y,-.573,.097,.111,3.775,True)
            for z in (-2.364,-1.836,.418,1.017,1.123):
                f.b(DARK,s*1.345,y,z,.137,.142,.074)
        f.b(IRON,s*1.341,-1.448,-2.106,.078,2.754,.635,True)
        for i in range(1,4):
            f.b(IRON,s*1.343,-2.79+i*.677,-.327,.043,.035,2.964)
        for z in (-2.379,-1.833,.448,1.171):
            f.b(DARK,s*1.342,-1.451,z,.086,2.739,.081)
        for x in (.022,.896,.941):
            f.b(IRON,s*x,-2.829,-.969,.039,.048,2.831,x!=.941)
        f.b(IRON,s*.463,-2.829,-2.318,.882,.046,.169)
        f.b(IRON,s*1.13,-2.829,-2.117,.364,.063,.569,True)
        f.b(IRON,s*.464,-2.828,-1.451,.88,.043,.032,True)
        f.b(IRON,s*.656,-2.817,.818,.038,.054,.722)
        f.b(IRON,s*1.141,-2.831,-1.842,.372,.068,.065)
        for z in [-2.106,-1.196,.07]:
            f.cylinder(BRASS,s*.917,-2.876,z,.018,.018,.102,7)
        for z in [-1.527,-.954]:
            f.r(BRASS,(s*.107,-2.833,z),(s*.107,-2.936,z),.012,7)
            f.r(BRASS,(s*.107,-2.858,z),(s*.107,-2.873,z),.032,9)
        f.r(BRASS,(s*.107,-2.936,-1.554),(s*.107,-2.936,-.916),.017,9)
        f.b(DARK,s*1.234,-2.884,-1.115,.104,.048,.293)
        f.b(BRASS,s*1.234,-2.913,-1.087,.075,.015,.164)
        for k in range(4):
            f.b(IRON,s*1.234,-2.924,-1.039-k*.014,.052,.004,.004)
        f.r(PEARL,(s*1.234,-2.917,-1.125),(s*1.234,-2.925,-1.125),.014,7)
    for z in (-2.396,.447,1.176):
        f.b(IRON,0,-2.826,z,2.725,.088,.072)
    f.b(IRON,0,-2.827,.832,.041,.048,.709)
    # Narrow bronze transom numeral. Main entry mark is intentionally
    # restrained and aligned with the photographed iron muntins.
    f.b(DARK,0,-2.879,.525,.386,.034,.169)
    _text(f,'30',0,-2.902,.531,.161,.112,PALE,5)
    # The projecting canopy is concave in plan on both sides and bows
    # forward across its leading edge. The soffit follows a shallow vault.
    def pt(u,d,h=0,lip=0):
        t=max(0.,(d-2.674)/1.636)
        half=1.569+.433*t*t+lip
        return u*half,-d-.498*t*(1-u*u)-lip,1.237+.193*(1-u*u)+h
    depths=[0,.605,1.229,1.906,2.674,2.919,3.19,3.455,3.753,4.02,4.31]
    for i in range(20):
        u=i/10-1
        for j,(lo,hi) in enumerate(zip(depths,depths[1:])):
            for h,m in [(0,IRON),(.142,'Roof')]:
                f.q(m,pt(u,lo,h),pt(u,hi,h),pt(u+.1,hi,h),pt(u+.1,lo,h))
            if i%4==0:
                f.r(DARK,pt(u,lo,.003),pt(u,hi,.003),.026,6)
        for d in [.14,1.127,2.035,2.862,3.657,4.277]:
            f.r(DARK,pt(u,d),pt(u+.1,d),.036,6)
    # Laminated mouldings along the curved fascia and side gutters.
    def fascia(a,b):
        rings=[(-.018,.014),(.019,.03),(.031,.004),(.093,.004),(.149,.049),(.179,.051)]
        for j,((h,d),(hh,dd)) in enumerate(zip(rings,rings[1:])):
            m=[IRON,DARK,IRON,DARK,IRON][j]
            f.q(m,pt(*a,h,d),pt(*b,h,d),pt(*b,hh,dd),pt(*a,hh,dd))
    for i in range(20):
        fascia((i/10-1,4.31),((i+1)/10-1,4.31))
    for s in [-1,1]:
        for a,b in zip(depths,depths[1:]):
            fascia((s,a),(s,b))
        # Pair of cast-iron cantilever brackets seen from the court.
        for side in [1.285,1.41]:
            g=f.wall(side*s,-2.817,0,-pi/2)
            for j in range(10):
                def q(k):
                    a=(pi/2)*k/10
                    return 1.638-1.64*cos(a),0,.259+.948*sin(a)
                g.r(IRON,q(j),q(j+1),.029,6)
            g.b(IRON,.812,0,1.191,1.723,.057,.058)
            for x,h,r in [(.076,.969,.198),(.48,1.051,.128),(.783,1.113,.061)]:
                _scroll(g,x,h,r,1)
            _scroll(g,1.563,1.142,.106,-1)
            _scroll(g,.06,.562,.088,1)
            for u,z in [(.067,.369),(.252,.832),(.514,1.015),(.974,1.17),(1.356,1.189)]:
                g.r(BRASS,(u,-.057,z),(u,.055,z),.021,7)
        g=f.wall(1.354*s,-2.817,0,-pi/2)
        g.b(IRON,.011,0,.831,.128,.112,.949)
        g.r(IRON,(1.034,0,1.182),(1.413,0,1.352),.052,8)
        g.r(IRON,(.002,0,.599),(-1.336,0,1.204),.04,6)
        _scroll(g,-.184,.949,.204,-1)
        _scroll(g,-.642,1.072,.122,-1)
        for j in [1.05,2.01,3.18,4.005]:
            x=.803*s
            f.cylinder(DARK,x,-j,1.183,.082,.053,.215,10)
            f.cylinder(BRASS,x,-j,1.16,.074,.083,.023,10)
            f.cylinder(PEARL,x,-j,1.145,.058,.058,.016,10)
        # Thin folded steel planting boxes, small clipped shrubs.
        x,y=1.223*s,-3.232
        f.b(IRON,x,y,-2.142,.494,.484,.576)
        f.b(DARK,x,y,-1.866,.513,.503,.047)
        f.b('Thirty soil',x,y,-1.831,.447,.448,.018)
        f.sphere(LEAF,x,y,-1.618,.198,.199,.266,10)
        rng=Random(845+int(s))
        for k in range(371):
            t=k*2.397
            h=2*k/371-1
            r=.234*(1.-h*h)**.5
            a,b,c=x+r*cos(t),y+r*sin(t),-1.633+.303*h
            size=rng.uniform(.016,.039)
            f.t(rng.choice((LEAF,FRESH,'Thirty green')),(a-size,b-.018,c),(a+size,b+.018,c),
                (a+.043*cos(t),b+.044*sin(t),c+.045))


def _east():
    f=Frame(304.9,AX,0,pi/2)
    f.b(BASE,0,3.086,11.792,15.478,6.172,33.972,True)
    f.b(EDGE,0,3.115,28.774,15.374,6.357,.287)
    _towers(f)
    _balconies(f)
    _vestibule(f)


def _turf(y0,y1,a,b):
    # Use the same triangulated street grade at each edge. The planting is
    # thin ground cover. Only the paths, edging and railings add collision.
    nx,ny=round(max(.5,b-a)/.707),max(2,round((y1-y0)/.738))
    for j in range(ny):
        yy=y0+(y1-y0)*j/ny
        yy1=y0+(y1-y0)*(j+1)/ny
        left=a if a>=310 else (a if -216.51<yy< -201.95 else 310.37)
        def pt(i,y):
            right=b if b<315 else max(310.34,318.257-.257*(y-AX))
            x=left+(right-left)*i/nx
            return (x,y,ground(x,y)+.04)
        if pt(nx,yy1)[0]<left+.02:
            continue
        for i in range(nx):
            W.q('Grass',pt(i,yy),pt(i+1,yy),pt(i+1,yy1),pt(i,yy1))


def _hedge(x0,y0,x1,y1,w,h,rng):
    """Hand-trimmed rounded shrubs. Keep the lower branches and mulch
    visible between adjoining plants along the grade."""
    d=hypot(x1-x0,y1-y0)
    n=max(1,round(d/.465))
    for j in range(n):
        x=x0+(x1-x0)*(j+.5)/n
        y=y0+(y1-y0)*(j+.5)/n
        f=Frame(x,y,ground(x,y),atan2(y1-y0,x1-x0))
        height=h*rng.uniform(.89,1.069)
        f.b('Thirty soil',0,0,.013,d/n+.002,w*1.306,.105)
        for side in (-1,1):
            z=height*rng.uniform(.429,.549)
            f.sphere('Thirty green' if side==1 else LEAF,
                     rng.uniform(-.058,.058),side*w*.194,z,d/n*.69,w*.342,height*.387,6)
        for i in range(98):
            a=i*2.39995
            u=rng.uniform(-.83,1)
            fac=(1-u*u)**.5
            dx,dy=cos(a)*fac,sin(a)*fac
            t=height*(.464+u*.458)
            xx,yy=dx*d/n*.731,dy*w*.523
            mat=rng.choice((LEAF,LEAF,'Thirty green')) if u<0 else rng.choice((LEAF,'Thirty fresh','Thirty fresh'))
            r=rng.uniform(.026,.075)
            p=(xx-r*dy,yy+r*dx,t)
            q=(xx+r*dy,yy-r*dx,t)
            v=(xx+r*.941*dx,yy+r*.948*dy,t+r*.838)
            f.t(mat,p,q,v)
            if i%2:
                f.t(mat,p,(xx-.021*dx,yy-.021*dy,t-r),q)


def _fence(x0,y0,x1,y1):
    n=max(1,round(hypot(x1-x0,y1-y0)/1.51))
    for i in range(n):
        a=i/n
        b=(i+1)/n
        x,y=x0*(1-a)+x1*a,y0*(1-a)+y1*a
        xx,yy=x0*(1-b)+x1*b,y0*(1-b)+y1*b
        f=Frame((x+xx)/2,(y+yy)/2,ground((x+xx)/2,(y+yy)/2),atan2(yy-y,xx-x))
        railing(f,hypot(xx-x,yy-y),1.09,.152,True,True)


def _swirl(f,x,z,r,s=1,drift=0,a=0):
    """Connected flat iron scroll cut from a thin strip."""
    prev=None
    for j in range(16):
        t=j*.417
        rad=r*(1.-j*.049)
        theta=t+a
        p=(x+s*rad*cos(theta),z+rad*sin(theta)+drift*j/15)
        if prev:
            f.stroke(IRON,*prev,*p,-.011,.0158-.00036*j)
        prev=p


def _newel(f):
    for s in [-1,1]:
        f.b(IRON,s*.071,0,.621,.024,.047,1.256)
        _swirl(f,.018*s,.985,.074,-s)
        _swirl(f,.015*s,.477,.074,-s)
        _swirl(f,.021*s,1.113,.053,s)
        _swirl(f,.025*s,.217,.05,s)
        _swirl(f,.066*s,1.283,.041,s)
        f.stroke(IRON,s*.078,1.24,0,1.406,-.006,.017)
    for z,w,h in [(.107,.187,.039),(1.162,.169,.026),(1.224,.217,.027),(1.264,.127,.016)]:
        f.b(DARK,0,0,z,w,.077,h)
    _lathe(f,[(.039,1.256),(.022,1.355),(.037,1.402),(.026,1.434),
               (.046,1.483),(.022,1.506),(.011,1.549),(0,1.579)],IRON,7)
    f.stroke(IRON,-.076,.551,.074,.928,-.018,.018)
    f.stroke(IRON,.076,.551,-.074,.928,-.018,.018)
    f.r(BRASS,(0,-.029,.739),(0,.028,.739),.026,7)


def _iron_walk(x0,x1,y,z0,z1):
    """The path edge slopes continuously. Piers are the only steps."""
    fall=(z1-z0)/(x1-x0)
    def at(x):return z0+(x-x0)*fall
    for i in range(6):
        xa=x0+(x1-x0)*i/6
        xb=x0+(x1-x0)*(i+1)/6
        for a,b,depth,mat in [(-.239,.089,.213,EDGE),(.089,.136,.247,CORNICE)]:
            for c,d in [(-depth*.5,depth*.5)]:
                for v in (c,d):
                    W.q(mat,(xa,y+v,at(xa)+a),(xb,y+v,at(xb)+a),
                        (xb,y+v,at(xb)+b),(xa,y+v,at(xa)+b),True)
                W.q(mat,(xa,y+c,at(xa)+b),(xb,y+c,at(xb)+b),
                    (xb,y+d,at(xb)+b),(xa,y+d,at(xa)+b),True)
    posts=[x0,x0+1.349,x0+3.529,x0+5.642,x1]
    for i,(xa,xb) in enumerate(zip(posts,posts[1:])):
        h=1.114 if i<3 else .874
        for z,r in [(.207,.017),(h-.147,.011),(h,.022)]:
            W.r(IRON,(xa,y,at(xa)+z),(xb,y,at(xb)+z),r,6,z==h)
        n=round((xb-xa)/.169)
        for j in range(1,n):
            x=xa+(xb-xa)*j/n
            g=Frame(x,y,at(x))
            g.b(IRON,0,0,(h+.143)*.5,.021,.027,h-.143,j%3==0)
            g.cylinder(IRON,0,0,h,.029,.014,.067,5)
            g.cylinder(IRON,0,0,h+.067,.021,.003,.059,5)
            for s in [-1,1]:
                _swirl(g,.042*s,h-.082,.044,s,0,pi)
            if j%2:
                g.b(DARK,0,0,.212,.038,.049,.058)
                g.b(DARK,0,0,h-.149,.037,.042,.049)
        if i:
            _newel(Frame(xa,y,at(xa)))
        for x in (xa,xb):
            g=Frame(x,y,at(x))
            g.b(IRON,0,0,.643,.036,.054,1.142,True)
            g.b(EDGE,0,0,.044,.215,.258,.221,True)


def _walk_steps(x0,x1,y,z0,z1):
    # Cast posts frame three stone steps. Follow the approach grade.
    _iron_walk(x0,x1,y,z0,z1)
    g=Frame(308.289,y,-2.426)
    for z0 in (.142,.242,.969,1.088):
        g.b(IRON,0,0,z0,1.379,.034,.034,z0==1.088)
    for j in range(-5,6):
        x=.126*j
        g.b(IRON,x,0,.585,.021,.028,1.077,j%2==0)
        if j!=5:_swirl(g,x+.063,1.031,.056)
    for j in range(3):
        x=308.918+(j+.5)*.425
        z=-2.426-(j+1)*.15075
        W.b(EDGE,x,y,z-.161,.428,.251,.574,True)
        W.b(CORNICE,x,y,z+.104,.429,.297,.055)
    for x,z in [(308.93,-2.424),(310.2,-3.029),(x1,z1)]:
        _newel(Frame(x,y,z))
    g=Frame(309.549,y,-2.409)
    for x,h in [(-.63,1.08),(.63,.51)]:
        g.b(IRON,x,0,(h-.55)*.5,.043,.049,h+.55,True)
    for bias in [.005,.135]:
        g.r(IRON,(-.63,0,1.08-bias),(.63,0,.51-bias),.022,6)
    for j in range(1,10):
        x=-.63+j*.126
        h=1.084-.057*j
        g.b(IRON,x,0,h-.521,.019,.022,1.031)


def _entry_walk():
    x0,x1=310.193,318.252
    z0=-3.029
    z1=ground(x1,AX)+.029
    half=1.752
    # The old DEM rises behind the projecting glass vestibule. Bridge its
    # last metre with a small landing, and three treads down to the court.
    block(EDGE,306.93,308.918,AX-2.003,AX+2.003,-3.382,-2.426,True)
    for j in range(3):
        top=-2.426-(j+1)*.15075
        x=308.918+.425*j
        block(EDGE,x,x+.425,AX-1.746,AX+1.746,-3.384,top,True)
        block(CORNICE,x+.318,x+.434,AX-1.748,AX+1.748,top-.046,top)
    def pt(u,s):
        return (x0+(x1-x0)*u,AX+s*half,z0+(z1-z0)*u)
    for i in [-1,0,1]:
        a=(2*i-1)/3
        b=(2*i+1)/3
        for j in range(8):
            v,uu=j/8,(j+1)/8
            W.q(PATH,pt(v,a),pt(uu,a),pt(uu,b),pt(v,b),True)
            p,q=pt(v,a),pt(v,b)
            W.r(SHADE,p,q,.009,4)
        if i!=1:
            W.r(SHADE,pt(0,b),pt(1,b),.009,4)
    for s in [-1,1]:
        y=AX+s*half
        _walk_steps(x0,x1,y+s*.091,z0,z1)


def _ornamental_tree(x,y,rng):
    z=ground(x,y)
    W.r(BRONZE,(x,y,z),(x+.095,y,z+1.817),.068,7)
    for i in range(11):
        az=i*2.399
        limb=(x+.462*cos(az),y+.462*sin(az),z+1.876+rng.random()*.442)
        W.r(BRONZE,(x+.069,y,z+.936),limb,.027,5)
        for j in range(4):
            t=az+rng.uniform(-.68,.68)
            p=(limb[0]+.539*cos(t),limb[1]+.539*sin(t),limb[2]+rng.uniform(.273,.958))
            W.r(BRONZE,limb,p,.013,4)
            for k in range(4):
                angle=t+rng.uniform(-1.23,1.23)
                a,b,c=(p[0]+rng.uniform(.113,.305)*cos(angle),
                       p[1]+rng.uniform(.113,.305)*sin(angle),p[2]+rng.uniform(-.087,.33))
                W.r(BRONZE,p,(a,b,c),.006,4)
                for m in range(6):
                    theta=m*2.394+rng.uniform(-.938,.938)
                    xx=a+.128*cos(theta)
                    yy=b+.128*sin(theta)
                    zz=c+rng.uniform(-.103,.155)
                    _flowering_branch(xx,yy,zz,theta,rng,m%4==0)


def _garden():
    rng=Random(30)
    _entry_walk()
    _turf(-239.34,-216.5,310.37,324)
    _turf(-216.5,AX-1.84,305,324)
    _turf(AX+1.84,-201.87,305,324)
    _turf(-201.87,-178.37,310.37,324)
    for s in [-1,1]:
        y=AX+2.415*s
        _hedge(309.271,y,317.005-s*.807,y,.691,.628,rng)
        _ornamental_tree(308.354,AX+3.471*s,rng)
        _hedge(306.25,AX+s*5.475,310.15,AX+s*5.475,.547,.715,rng)
    _fence(310.351,-239.43,325.974,-239.43)
    _fence(325.974,-239.43,318.823,AX-1.87)
    _fence(317.864,AX+1.87,310.454,-178.63)
    _hedge(324.96,-238.88,318.089,AX-2.974,.507,.617,rng)
    _hedge(317.183,AX+2.882,310.806,-182.454,.487,.619,rng)
    _hedge(310.74,-238.862,325.188,-238.862,.569,.547,rng)


def refine(scene):
    scene['materials'].update({key:list(bytes.fromhex(val)) for key,val in TINTS.items()})
    with _capture() as parts:
        geom.group('Morningside Drive • 30 pavilions')
        pavilion(298.707,-228.366)
        pavilion(298.702,-190.09,north=True)
        pavilion(260.47,-228.178,west=True)
        pavilion(260.403,-189.756,north=True,west=True)
        # The 2014 shell also covered the historic west pair and links
        # around the central court. Model the connecting ranges separately.
        _link(271.973,287.254,-225.126,-216.943,24.632)
        _link(271.911,287.235,-201.431,-192.102,20.127)
        _link(247.064,257.14,-216.65,-201.277,29.72,1)
        _link(250.618,255.997,-214.234,-203.638,34.038,1)
        block('Roof',273.21,285.982,-215.763,-202.89,-4.557,5.986,True)
        block('Roof',274.111,285.171,-214.876,-203.913,5.986,7.754)
        geom.group('Morningside Drive • 30 entrance')
        _east()
        geom.group('Morningside Drive • 30 front garden')
        _garden()
    for mesh in parts.values():
        v=np.reshape(mesh['vertices'],(-1,3))
        t=np.reshape(mesh['indices'],(-1,3))
        a,b,c=v[t].transpose(1,0,2)
        ok=np.linalg.norm(np.cross(b-a,c-a),axis=1)>1.e-9
        if not ok.all():
            mesh['indices']=t[ok].ravel().tolist()
        scene['meshes'].append(mesh)
    return scene
