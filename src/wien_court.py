"""Exterior of the Wien court cluster in the Morningside frame.

NYC 2014 and the four 2017 laser tiles separate Wien's terrace, nine-storey
ends and tower. Keep the original survey parcels for comparison, including
the shared DoITT 47114 seam between Faculty House and Wien. Interior levels
are diagrammatic only. The residential common spaces are recut to fit.
"""
from math import pi, tau, sin, cos, sqrt, atan2, hypot
from itertools import pairwise
from random import Random

import numpy as np
import shapely
from shapely import box as rect, Polygon
from shapely.geometry.polygon import orient

from geom import group, box, cone, poly, quad
from landmarks import Frame, _text, _arch, ASH, SHADE, STONE, LIGHT, DARK, BRONZE, WOOD, PATINA, GILT
from stonework import _capture
import commons

WIEN = "Wien Hall"
FAC = "Faculty House"
PRES = "President's House"
HALLS = (WIEN, FAC, PRES)
S = 'CutStone'
R = 'BrickBrown'
IRON = 'Graphite Steel'
PEARL = 'Court pearl'
RED = 'BrickClaret'

# Level z is top of finish floor. A few centimetres of basement return
# below the lowest plate keep the plinth continuous against the path.
Z = {
    WIEN: [-.65, 3.26, 6.79, 9.97, 13.04, 15.89, 19., 21.79, 24.78,
           27.69, 31.14, 34.46, 37.53, 41.19],
    FAC: [-1.25, 2.12, 5.99, 11.12, 15.36, 20.55, 25.74],
    PRES: [.47, 5.93, 10.61, 14.39, 18.02],
}
FRONT = {WIEN: 'W', FAC: 'N', PRES: 'E'}
DOOR = {WIEN: [232.61, 42.23, 3.26], FAC: [270.20, 73.88, 2.12], PRES: [282.78, 24.61, .47]}

# South and north 9-floor ends, central 12-floor bar, projecting loggia.
SOUTH = rect(231.84, 12.35, 248.23, 23.94)
NORTH = rect(231.91, 62.59, 248.23, 73.67)
BAR = rect(236.34, 22.24, 248.23, 62.65)
MID = SOUTH.union(NORTH).union(BAR)
LOGGIA = rect(232.61, 23.94, 236.34, 62.59)
LOW = MID.union(LOGGIA).union(rect(248.23, 46.52, 249.30, 71.12))
BAY = [(274.2, 44.99), (274.19, 49.06), (283.16, 49.06),
       (283.16, 57.28), (283.77, 61.6), (283.16, 64.72)]
FMAIN = Polygon([(257.64, 45.87), (265.38, 45.87), (265.38, 44.99),
                 (267.4, 44.2), (269.3, 43.87), (270.20, 43.8),
                 (271.64, 44.2), *BAY, (283.16, 73.88), (257.64, 73.88)])
FHOOD = rect(249.30, 46.52, 253.82, 64.44)
FBASE = FMAIN.union(rect(249.30, 46.52, 257.64, 48.02)).union(FHOOD).union(rect(249.30, 64.44, 253.87, 68.28))
FLOFT = rect(257.64, 48.87, 265.91, 60.51)
FUPPER = FMAIN.intersection(rect(257, 40, 280.12, 73.12))
PMASS = rect(270.94, 12.12, 282.78, 36.54)
PEND = rect(264.12, 29.99, 270.94, 36.19)
PLANS = {
    WIEN: [LOW]*3 + [MID]*7 + [BAR]*3,
    FAC: [FBASE]*2 + [FMAIN]*2 + [FUPPER, FLOFT],
    PRES: [PMASS.union(PEND)]*2 + [PMASS]*2
}

def ring(p):
    return [[round(x, 3), round(y, 3)] for x, y in orient(p).exterior.coords[:-1]]

def faces(p):
    for (x,y),(u,v) in pairwise(orient(p).exterior.coords):
        yield Frame(.5*(x+u), .5*(y+v), 0, atan2(v-y, u-x)), hypot(v-y,u-x)

def courses(f, w, lo, hi, pitch=.38):
    n=round((hi-lo)/pitch)
    for j in range(1,n):
        f.panel('Shade',0,-.163,lo+(hi-lo)*j/n,w,.025)

def wall(f, w, lo, hi, material=R):
    f.b(material,0,0,(lo+hi)*.5,w+.012,.32,hi-lo,True)

def line(f, w, z, h, mat=S, depth=.11):
    f.b(mat,0,-.158-depth*.5,z,w+.046,depth,h)

def teeth(f,w,z,pitch=.206,depth=.346):
    n=round(w/pitch)
    for j in range(n):
        f.b(STONE,((j+.5)/n-.5)*w,-depth,z,.52*pitch,.147,.133)

def cornice(f,w,z,detail=True):
    line(f,w,z-.459,.103,ASH,.123)
    line(f,w,z-.393,.043,STONE,.182)
    line(f,w,z-.223,.151,SHADE,.233)
    line(f,w,z-.139,.054,S,.298)
    line(f,w,z-.062,.108,STONE,.424)
    line(f,w,z,.044,ASH,.458)
    if detail:teeth(f,w,z-.29)

def pane(f,x,lo,hi,w,rng,mat=PEARL,split=1,style='sash'):
    # fenestration.js identifies these skin, backing and .32 m wall triples.
    mid=(lo+hi)/2
    h=hi-lo
    f.panel('Ink',x,-.175,mid,w+.135,h+.135)
    f.panel(rng.choice(('Glass0','Glass1','Glass1','Glass3','Glass2')),x,-.185,mid,w,h)
    for k in (-1,1):
        f.b(mat,x+k*(w*.5+.033),-.208,mid,.065,.092,h+.154)
    f.panel(mat,x,-.217,hi+.009,w+.083,.068)
    f.b(S,x,-.229,lo-.031,w+.236,.171,.094)
    for k in range(1,split):
        f.b(mat,x+w*(k/split-.5),-.224,mid,.064,.062,h)
    if style=='sash':
        f.b(mat,x,-.235,mid+.061,w,.069,.061)
    elif style=='tall':
        f.b(mat,x,-.233,hi-.439,w,.082,.091)
        f.panel(mat,x,-.217,lo+h*.39,w,.038)
    elif style=='fan':
        for k in range(1,7):
            f.panel(mat,x,-.239,lo+h*k/7,w,.034)
        for j in range(6):
            f.panel(mat,x+w*((j+.5)/6-.5),-.243,mid,.036,h)

def roundhead(f,x,z,r,m=R,trim=RED,fan=False):
    # Recessed brick arch, shadow lip and springers. Larger transoms have a
    # segmented fanlight with separate glazing bars and limestone keystones.
    _arch(f,x,-.184,z,r,.103,m,trim,n=18 if fan else 10)
    if fan:
        for j in range(1,12):
            a=pi*j/12
            f.stroke(IRON,x,z,x+r*cos(a),z+r*sin(a),-.229,.036)
        for k in (.31,.62,.93):
            for j in range(15):
                u,v=pi*j/15,pi*(j+1)/15
                f.stroke(IRON,x+r*k*cos(u),z+r*k*sin(u),x+r*k*cos(v),z+r*k*sin(v),-.231,.031)
        f.b(PEARL,x,-.246,z+r+.04,.173,.135,.286)
        for s in (-1,1):f.b(S,x+s*(r+.048),-.216,z,.198,.112,.17)
    else:
        f.panel('Garden shadow',x,-.206,z+.071,r*1.74,.069)
        if r>.715:
            f.q(PEARL,(x,-.224,z+.155),(x+.112,-.224,z+.267),(x,-.224,z+.379),(x-.112,-.224,z+.267))

def spindle(f,x,z):
    # Baluster silhouette visible against the sky and the recessed terrace.
    def p(s,r,h):return x+s*r,-.219,z+h
    shape=[(.107,.058),(.051,.192),(.083,.294),(.046,.526),(.081,.648)]
    for (a,b),(c,d) in pairwise(shape):
        f.q(STONE,p(-1,a,b),p(1,a,b),p(1,c,d),p(-1,c,d))

def balustrade(f,x,z,w,count=0):
    g=f.wall(x,0,z)
    line(g,w,.052,.122,S,.165)
    line(g,w,.7,.151,S,.178)
    line(g,w,.784,.042,LIGHT,.22)
    count=count or max(1,round(w/.276))
    for k in range(count):
        spindle(g,((k+.5)/count-.5)*w,0)
    for s in (-1,1):g.b(STONE,s*w/2,-.246,.353,.122,.186,.66)

def lantern(f,x,y,z):
    f.b(IRON,x,y-.048,z-.388,.102,.108,.161)
    f.r(DARK,(x,y-.039,z-.423),(x,y-.326,z-.199),.028,7)
    f.cylinder(IRON,x,y-.329,z-.288,.069,.144,.076,6)
    f.cylinder('Lamp',x,y-.329,z-.221,.113,.139,.415,6)
    f.cylinder(IRON,x,y-.329,z+.198,.185,.039,.153,6)
    f.cylinder(IRON,x,y-.329,z+.341,.042,.019,.099,6)
    for j in range(6):
        a=pi*j/3
        f.r(IRON,(x+.118*cos(a),y-.329+.118*sin(a),z-.216),
            (x+.148*cos(a),y-.329+.148*sin(a),z+.195),.016,5)

def leaves(f,z,mat=WOOD,w=1.86,two=True):
    # Closed leaves. Wood stiles, inset panels, a full-width transom and
    # individually curved pulls. Bronze grilles identify Faculty House.
    metal=mat==BRONZE
    h=2.535
    f.b(DARK,0,-.186,z+h/2,w+.102,.061,h,True)
    for j,(a,b) in enumerate(((-.5,0 if two else .156),(0 if two else .156,.5))):
        u,d=(a+b)*w*.5,w*(b-a)
        f.b(mat,u,-.229,z+1.131,d-.013,.059,2.262)
        f.panel('Glass3',u,-.265,z+1.375,d-.211,1.49)
        for k in (-1,1):
            f.b(mat,u+k*(d/2-.086),-.272,z+1.36,.068,.056,1.60)
        for v in (.125,.553,.64,2.125):
            f.b(mat,u,-.279,z+v,d-.191,.06,.053)
        if metal:
            for t in range(5):f.b(BRONZE,u+(d-.226)*(t/4-.5),-.297,z+1.378,.024,.036,1.476)
            for t in (-1,1):f.stroke(BRONZE,u,.733+z,u+t*.259,1.305+z,-.319,.024)
        else:
            f.b(WOOD,u,-.276,z+.338,d-.293,.042,.344)
            f.b('Oak',u,-.299,z+.338,d-.326,.024,.308)
        x=u+(1 if not j else -1)*(d/2-.115)
        for v in (.897,1.177):
            f.r('Brass',(x,-.268,z+v),(x,-.399,z+v),.018,6)
        f.r('Brass',(x,-.399,z+.897),(x,-.399,z+1.177),.021,7)
    f.panel('GlassGold' if not metal else 'Glass2',0,-.232,z+2.394,w-.139,.224)
    f.b(mat,0,-.248,z+2.55,w+.136,.099,.086)
    for k in (-1,1):
        f.b(mat,k*(w+.073)*.5,-.252,z+1.27,.102,.134,2.551)
    f.b(ASH,0,-.269,z+.012,w+.183,.234,.024)


def clipped_shrub(f, x, z, rng):
    # Octagonal rims in the metal boxes, a dark inner crown and individual
    # leaf clusters on an imperfect hemisphere.
    g=f.wall(x,-1.31,z)
    g.b(IRON,0,0,.423,1.265,1.196,.854,True)
    for v,w in ((.066,1.324),(.768,1.308),(.84,1.378)):
        g.b(DARK,0,0,v,w,w-.074,.069)
    for k in range(4):
        side=g.wall(0,0,0,k*pi/2)
        for sx in (-1,1):
            side.b(BRONZE,sx*.566,-.612,.438,.05,.077,.619)
            side.b(IRON,sx*.538,-.64,.442,.022,.029,.531)
        for j in range(5):
            u=(j-2)*.201
            for i in (1,-1):
                side.stroke('Steel',u-i*.096,.149,u+i*.096,.681,-.634,.012)
    g.sphere('Yew dark',0,0,1.06,.758,.741,.697,n=14)
    for i in range(534):
        a=i*2.39996
        h=rng.uniform(-.327,.999)
        d=sqrt(1-h*h)
        r=.739+rng.uniform(-.039,.037)
        u,v=r*d*cos(a),r*d*sin(a)
        t=1.045+.748*h
        col=rng.choice(('Yew green','Yew light','Yew dark','Box-shade','Box-leaf'))
        g.sphere(col,u,v,t,.068,.064,.069,n=4)
        for j in range(2):
            a0=a+j*pi+.569
            c,s=.04*cos(a0),.04*sin(a0)
            sh=.043+h*.017
            g.q('Box-light' if j==1 and i%5==0 else 'Yew green',
                (u,v,t),(u+c-s,v+s+c,t+sh),(u+2*c,v+2*s,t+sh*1.46),(u+c+s,v+s-c,t+sh))

def wien_entrance(f,rng):
    # Segmental pediment reaches z=13.10 in the return profile, including
    # the cheek and cornice. Central recess is flat behind the wooden doors.
    z=3.26
    for s in (-1,1):
        f.b(STONE,s*2.654,-.363,6.878,2.735,.396,7.467,True)
        for k in range(1,15):
            f.panel('Shade',s*2.654,-.563,3.288+k*.473,2.735,.026)
        f.b(ASH,s*2.661,-.465,3.528,2.73,.253,.708)
        for x in (1.393,3.866):
            for k in range(13):
                f.b(STONE,s*x,-.564,3.957+k*.492,.307,.119,.473)
            f.b(ASH,s*x,-.522,3.537,.318,.247,.701)
        g=f.wall(s*2.763,-.401,0)
        for h in (4.07,7.507):
            g.b(SHADE,0,-.177,h+.639,1.115,.088,1.596)
            g.b(PEARL,0,-.228,h+.662,.924,.071,1.463)
            g.panel('Glass1',0,-.266,h+.659,.771,1.297)
            g.b(PEARL,0,-.277,h+.638,.802,.05,.063)
            g.b(STONE,0,-.272,h-.055,1.121,.125,.079)
        g.b('Grey',0,-.398,5.116,.695,.371,.392)
        g.b(DARK,0,-.589,5.116,.607,.028,.322)
        for j in range(6):g.panel('Steel',0,-.606,4.999+j*.047,.569,.017)
        lantern(f,s*1.95,-.582,6.468)
        clipped_shrub(f,s*2.49,z,rng)
    f.b('Stony rose',0,-.292,7.445,2.746,.238,3.584)
    leaves(f,z,w=1.579,two=False)
    for s in (-1,1):
        f.b(STONE,s*1.067,-.312,4.814,.464,.312,3.084)
        f.b(STONE,s*.937,-.472,4.707,.114,.085,2.886)
    for h,w,d in [(5.99,2.089,.174),(6.31,2.206,.143),(6.437,2.37,.078),(6.97,2.64,.118),(7.093,2.6,.107)]:
        f.b(S,0,-.425,h,w,.247,d)
    _text(f,'Wien Hall',0,-.239,z+2.39,.716,.092,BRONZE,1)
    f.b(PEARL,0,-.428,7.828,.924,.089,1.488)
    f.panel('Glass2',0,-.477,7.829,.744,1.288)
    f.panel(PEARL,0,-.481,7.829,.744,.057)
    # Dressed voussoirs and the engraved name plate.
    for i in range(9):
        a=i*pi/9+.008
        b=(i+1)*pi/9-.008
        f.q(STONE if i%2 else S,
            (1.898*cos(a),-.589,7.218+1.845*sin(a)),(1.898*cos(b),-.589,7.218+1.845*sin(b)),
            (1.196*cos(b),-.589,7.218+1.433*sin(b)),(1.196*cos(a),-.589,7.218+1.433*sin(a)))
        f.q(ASH,(1.196*cos(a),-.589,7.218+1.433*sin(a)),(1.196*cos(b),-.589,7.218+1.433*sin(b)),
            (1.196*cos(b),-.409,7.218+1.433*sin(b)),(1.196*cos(a),-.409,7.218+1.433*sin(a)))
    f.b(STONE,0,-.366,9.819,8.072,.425,1.581)
    for v,w,h in ((9.099,8.071,.069),(9.544,3.017,.412),(9.941,8.154,.087),(10.139,8.281,.096)):
        f.b(STONE,0,-.609,v,w,.152,h)
    f.b(ASH,0,-.697,9.544,2.826,.052,.299)
    f.b(LIGHT,0,-.727,9.544,2.786,.047,.264)
    _text(f,'WIEN HALL',0,-.755,9.548,1.957,.198,BRONZE,8)
    for s in (-1,1):
        f.b(STONE,2.841*s,-.493,10.485,2.632,.495,.965)
        cornice(f.wall(s*2.783,-.414,0),2.757,10.963)
    def pt(i,v,dh):
        u=(i/16-1)*4.233
        return (u,v,10.974+1.967*(1-(u/4.233)**2)+dh)
    for j in range(32):
        a,b=pt(j,-.617,0),pt(j+1,-.617,0)
        f.q(STONE,(a[0],-.617,10.38),(b[0],-.617,10.38),b,a)
        for left,right,m in [(-.352,-.206,SHADE),(-.206,-.111,S),(-.111,.064,STONE),(.064,.093,ASH)]:
            v=-.919-left*.271
            f.q(m,pt(j,v,left),pt(j+1,v,left),pt(j+1,v,right),pt(j,v,right))
            f.q(m,pt(j,v,right),pt(j+1,v,right),pt(j+1,-.613,right),pt(j,-.613,right))
        f.q(ASH,pt(j,-.945,.094),pt(j+1,-.945,.094),pt(j+1,.694,.094),pt(j,.694,.094))
        f.q(SHADE,pt(j,.693,.092),pt(j+1,.693,.092),(b[0],.693,10.397),(a[0],.693,10.397))
        u,v,h=pt(j+.5,-.7,-.374)
        f.b(LIGHT,u,v,h,.102,.162,.159)
    # Oval stone cartouche, rolled scrolls, relief crown and leaf garlands.
    f.sphere(S,0,-.755,11.17,.794,.233,1.112,n=16)
    f.sphere(SHADE,0,-.9,11.17,.535,.106,.778,n=16)
    for i in range(26):
        a,b=i*tau/26,(i+1)*tau/26
        f.r(STONE,(.563*cos(a),-1.01,11.17+.824*sin(a)),(.563*cos(b),-1.01,11.17+.824*sin(b)),.062,6)
    f.b(PEARL,0,-1.035,11.045,.396,.064,.066)
    for i in range(-2,3):
        f.stroke(LIGHT,.077*i,11.085,.113*i,11.34-.042*abs(i),-1.036,.041)
        f.sphere(LIGHT,.113*i,-1.035,11.34-.042*abs(i),.043,n=6)
    for s in (-1,1):
        for i in range(8):
            u=.533+i*.206
            f.sphere(STONE,s*u,-.748,11.618-.187*sin((i-1)*.682),.144,.113,.163,n=7)
        for j in (0,1,2):
            f.sphere(STONE,s*(.377+.305*j),-.868,10.552+.699*j,.191,.15,.212,n=8)
        for k in range(2):
            u=.556+.386*k
            for j in range(12):
                a=j*pi/7
                f.sphere(SHADE,s*(u+.148*cos(a)),-.977,11.791-k*1.386+.149*sin(a),.049,n=6)

def loggia(rng):
    f=Frame(232.61,42.23,0,-pi/2)
    wall(f.wall(-1.035,0,0),38.65,Z[WIEN][0]-.2,10.03,R)
    wien_entrance(f,rng)
    for s,n,w in ((1,3,14.09),(-1,3,16.16)):
        step=w/n
        g=f.wall((4.144+w/2)*s,0,0)
        line(g,w,3.477,.459,ASH,.17)
        line(g,w,3.821,.197,S,.185)
        line(g,w,9.594,.199,S,.146)
        line(g,w,9.787,.136,STONE,.251)
        line(g,w,9.928,.128,ASH,.26)
        for j in range(n):
            x=step*(j+.5-n/2)
            r=1.368 if s>0 else 1.451
            pane(g,x,3.96,7.207,2*r,rng,IRON,3,'fan')
            roundhead(g,x,7.225,r,'Glass3',RED,True)
            g.b(IRON,x,-.263,7.197,2*r+.025,.121,.142)
            balustrade(g,x,10.001,step-.341)
            for sign in (-1,1):
                g.b(RED,x+sign*(r+.13),-.182,5.569,.159,.055,3.245)
                g.b(S,x+sign*(step/2-.085),-.223,10.423,.178,.25,.814)
        for j in range(5):
            u=s*(4.099+step*(j//3)+rng.uniform(.017,.211))
            # Slender climbing vines concentrated at the masonry joints.
            for i in range(rng.randint(22,83)):
                q=9.908-i*.073
                v=u+.169*sin(i*.146+j)+.093*sin(i*.36)+.013*i*.24
                f.stroke('Bark',v,q,v+.029*cos(i*.146+j),q-.096,-.339,.017)
                for k in range(rng.randint(2,6)):
                    a=rng.uniform(-.073,.073)
                    x=v+rng.uniform(-.204,.204)
                    dz=rng.uniform(-.059,.047)
                    f.q(rng.choice(('Yew green','Yew dark','Box-leaf','Box-light')),
                        (x,-.34,q+dz),(x+.036,-.359,q+dz-.063),
                        (x+a,-.374,q+dz-.138),(x-.05,-.375,q+dz-.069))
    poly('Roof',LOGGIA,9.817,.155,True)


def wien_row(f,w,i,rng):
    # Window spacing follows the long elevation, with narrow return bays
    # at each wing. Alternating arched courses at the dormitory levels.
    n=(6 if 15<w<17 else 4 if 9<w<13 else 1 if w<5 else round(w/2.46))
    if w<1.79:return
    pitch=min(w/n,2.78)
    z=Z[WIEN][i]
    arch=i in (4,6,8,11)
    lo=z+(.44 if i in (4,8,11) else .52)
    h=1.573 if arch else (1.821 if i in (9,10) else 1.638)
    if i==1 and f.y>73:lo=4.47;h=1.723
    width=1.042 if w>2.4 else .779
    for j in range(n):
        u=(j+.5-n/2)*pitch
        if i==10 and f.y<23 and f.x>236 and u>-.65:continue
        pane(f,u,lo,lo+h,width,rng)
        if arch:
            roundhead(f,u,lo+h+.092,.693,RED,R)
            for s in (-1,1):
                f.b(RED,u+s*.693,-.191,lo+h*.5,.108,.086,h+.178)
        else:
            f.panel(RED,u,-.166,lo+h+.188,width+.193,.25)
            f.b(STONE,u,-.197,lo+h+.194,.148,.089,.237)
        if i<=9 and rng.random()<.054:
            u-=.206
            f.b('Grey',u,-.378,lo+.173,.552,.429,.346)
            f.b('Steel',u,-.604,lo+.173,.472,.035,.272)
            for k in range(4):f.panel(ASH,u,-.627,lo+.089+k*.051,.446,.017)
    if i in (4,6,8):
        line(f,w,z+.159,.125)
    if i==9:
        line(f,w,z+.107,.196,STONE,.166)
        line(f,w,z+.253,.066,ASH,.164)

def wien(rng):
    group(WIEN+' • Facade')
    loggia(rng)
    for f,w in faces(LOW.simplify(.001)):
        if abs(f.x-232.61)<.1:continue
        wall(f,w,-.851,9.97)
        if f.y>62 and f.x<232 or 46.5<f.y<71 and f.x>248:continue
        line(f,w,3.211,.374,S,.122)
        line(f,w,9.718,.139,STONE,.142)
        line(f,w,9.851,.104,S,.204)
        for i in (1,2):wien_row(f,w,i,rng)
    for plan,start,end,bottom,top in ((MID,3,10,9.97,31.14),(BAR,10,13,31.14,41.19)):
        for f,w in faces(plan.simplify(.001)):
            wall(f,w,bottom,top)
            for i in range(start,end):wien_row(f,w,i,rng)
            if start==3:
                line(f,w,30.505,.174,ASH,.208)
                line(f,w,30.697,.139,STONE,.389)
                line(f,w,30.851,.095,S,.326)
                if abs(f.x-236.34)>.3 and abs(f.x-248.23)>.29:
                    line(f,w,31.27,.481,'Brick',.095)
                    line(f,w,31.551,.115,S,.175)
            else:
                line(f,w,31.412,.166,STONE,.114)
                line(f,w,37.929,.119,S,.104)
                cornice(f,w,40.72)
                line(f,w,41.094,.59,RED,.065)
                line(f,w,41.418,.103,S,.098)
                f.b(RED,0,.387,41.762,w,.381,1.185)
                f.b(S,0,.387,42.361,w+.131,.419,.097)
    # The east wall steps back three quarters of a metre behind this collar.
    poly('Roof',LOW.difference(MID),9.811,.172,True)
    group(WIEN+' • Roof')
    for site,z in ((MID.difference(BAR),31.14),(BAR,41.19)):
        poly('Roof',site,z-.157,.157,True)
    for stem in [SOUTH.difference(BAR),NORTH.difference(BAR)]:
        for f,w in faces(stem):
            if f.x>248 and w>2:
                line(f,w,31.235,.385,RED,.08)
            if f.y>62.4 and f.y<63.01 and f.x<236.02 or 23.9<f.y<24 and f.x<236.02:continue
            f.b(RED,0,.04,31.39,w,.142,.512)
            f.b(ASH,0,.051,31.648,w+.078,.209,.084)
    # Copper penthouse and clerestory, stepped return and rooftop vents.
    mech=rect(238.43,37.1,243.46,47.79).union(rect(243.46,38.68,245.81,46.25))
    for f,w in faces(mech):
        wall(f,w,41.09,44.574,'BrickBrown')
        line(f,w,44.54,.135,'CopperDark',.122)
        for j in range(int(w/2)):
            x=(j+.5-int(w/2)/2)*2
            f.b('Steel',x,-.195,42.83,1.241,.109,1.625)
            for k in range(9):f.panel(IRON,x,-.26,42.165+.166*k,1.11,.083)
    poly('Copper',mech.buffer(.261,join_style=2),44.541,.134,True)
    for f,w in faces(rect(238.13,36.82,243.73,48.075)):
        a,b=(f.p(-w/2,0,44.666),f.p(w/2,0,44.666))
        def ridge(p):return (240.93, min(45.283,max(39.623,p[1])),45.792)
        c,d=ridge(b),ridge(a)
        quad('CopperDark',a,b,c,d,True)
    for x,y,w,d,z,cap in ((242.74,32.921,3.099,8.522,41.19,43.446),
                           (240.106,34.81,4.416,2.183,41.19,42.58),
                           (241.1,60.5,4.176,1.085,41.19,42.81),
                           (243.84,18.757,7.036,4.532,31.14,32.22)):
        box('Steel',x,y,(z+cap)/2,w,d,cap-z,collision=True)
        box('Grey',x,y,cap,w+.074,d+.097,.099)
    for k in range(3):
        x=241.003+k*2.056
        box('CopperDark',x,18.952,32.941,1.979,4.088,1.421)
        box('Copper',x,18.952,33.657,2.082,4.163,.134)
        for j in range(6):box('Steel',x,16.898,32.476+.181*j,1.753,.062,.083)
    for i in range(4):
        y=29.673+2.159*i
        cone('Grey',242.738,y,43.485,.812,.766,.131,18)
        cone(IRON,242.738,y,43.617,.694,.692,.054,18)
        cone('Steel',242.738,y,43.665,.184,.153,.176,9)
        for j in range(5):
            box('Grey',242.738,y,43.676,.048,1.395,.028,pi*j/5)
    for y in (24,26,49,56,58):
        for x in [237.6,246.2]:
            box('Grey',x,y,41.318,.613,.417,.299)
            cone(IRON,x,y,41.46,.126,.099,.463,8)

def classical_row(f,w,z1,z2,first,rng,n,grain=R,arch=True,balcony=True):
    step=w/n
    for j in range(n):
        u=step*(j+.5-n/2)
        size=min(1.384,.476*step)
        pane(f,u,z1,z2,size,rng,PEARL,2 if first else 1,'tall' if first else 'sash')
        if arch:
            r=size/2+.263
            roundhead(f,u,z2+.176,r,grain,RED)
            for k in (-1,1):f.b(RED,u+k*(r+.016),-.178,(z1+z2)/2,.166,.075,z2-z1+.386)
        if balcony:balustrade(f,u,z1-.889,size+.874,8)
        if not first:
            f.b(RED,u,-.184,z2+.146,size+.207,.089,.186)
        if first:
            for q in (-1,1):
                f.panel(PEARL,u+q*size*.246,-.214,(z1+z2)/2,.023,z2-z1)

def ashlar_window(f,x,a,b,w,rng,bars=False):
    pane(f,x,a,b,w,rng,S,2,'sash')
    f.b(STONE,x,-.202,b+.166,w+.36,.141,.19)
    for s in (-1,1):
        f.b(SHADE,x+s*(w+.198)/2,-.211,(a+b)/2,.111,.137,b-a+.241)
    if bars:
        for k in range(9):
            f.b(IRON,x+(k-4)*w/9,-.33,(a+b)/2,.018,.023,b-a+.128)
        for z in [a+.302,b-.281]:
            f.b(IRON,x,-.33,z,w+.038,.043,.028)

def rustication(f,w,lo,hi,gaps):
    # Rusticated horizontal courses stop either side of the tall windows.
    n=round((hi-lo)/.317)
    pitch=(hi-lo)/n
    for j in range(n):
        z=lo+(j+.5)*pitch
        spans=[-w*.5]
        for x,width,a,b in sorted(gaps):
            if a-pitch*.67<=z<=b+pitch*.67:
                spans.extend([max(-w*.5,x-width*.5-.148),min(w*.5,x+width*.5+.148)])
        spans.append(w*.5)
        for l,r in zip(spans[::2],spans[1::2]):
            if r-l>.056:f.b(S,(l+r)/2,-.191,z,r-l,.067,pitch-.031)

def faculty_entrance(f):
    leaves(f,2.12,BRONZE,1.72)
    for s in (-1,1):
        x=s*1.183
        f.b(S,x,-.303,3.481,.481,.386,2.941)
        for j in range(8):
            f.b(STONE,x,-.492,2.306+j*.346,.527,.114,.316)
        f.b(ASH,x,-.366,2.246,.589,.519,.301)
    f.b(STONE,0,-.35,4.798,2.995,.39,.248)
    # Bronze and milk glass canopy, webbed iron brackets.
    f.b('Court sky',0,-.987,5.074,3.606,1.573,.071)
    for x in (-1.797,0,1.797):
        f.b(IRON,x,-.992,5.096,.067,1.653,.142)
    for y in (-.291,-1.084,-1.796):f.b(DARK,0,y,5.086,3.641,.059,.163)
    for s in (-1,1):
        x=s*1.503
        f.r(IRON,(x,-.377,4.635),(x,-1.491,5.041),.051,6)
        f.r(IRON,(x,-.409,4.601),(x,-.409,5.034),.062,6)
        f.r(DARK,(0,-1.067,5.166),(x,-1.786,5.167),.022,6)
    f.b('Lamp',0,-.818,5.007,.243,.184,.072)
    f.b(BRONZE,1.238,-.578,3.65,.791,.077,.543)
    f.panel(DARK,1.238,-.621,3.65,.744,.483)
    for j,(name,w,h) in enumerate([('THE',.089,.038),('FACULTY HOUSE',.429,.047),('OF',.062,.032),('COLUMBIA UNIVERSITY',.615,.049),('400 WEST 117TH STREET',.571,.038)]):
        _text(f,name,1.238,-.632,3.802-j*.074,w,h,GILT,3)
    f.b(S,-2.972,-.668,2.615,2.275,.51,.138,True)
    for x in (-3.846,-2.146):
        f.b(STONE,x,-.658,2.349,.241,.465,.506,True)
    for x in (-1.68,1.78):
        f.cylinder(ASH,x,-.734,2.07,.126,.111,.527,9,True)


def faculty(rng):
    group(FAC+' • Facade')
    for f,w in faces(FBASE):
        wall(f,w,-1.473,5.991,S)
        if w<2.35 or f.x<250:continue
        north=f.y>73
        if north:
            xs=[-9.07,-5.58,5.58,9.07]
        elif f.x>282 and w>8:
            xs=[-1.173,0,1.173]
        else:
            n=max(1,round(w/3.55))
            xs=[w*((j+.5)/n-.5) for j in range(n)]
        gaps=[(.2,2.643,2.05,4.904)] if north else []
        for j,x in enumerate(xs):
            width=(1.067 if j!=1 else 1.629) if north or len(xs)!=3 else (.632 if j!=1 else 1.283)
            lo=3.717 if f.y>67 and f.x<265 else 3.305 if north or f.x<260 else 2.263
            hi=4.817 if not f.x>282 else 4.922
            ashlar_window(f,x,lo,hi,width,rng)
            gaps.append((x,width,lo,hi))
        rustication(f,w,.4,5.854,gaps)
        line(f,w,5.787,.169,SHADE,.189)
        line(f,w,5.974,.208,STONE,.317)
        if north:faculty_entrance(f.wall(.2,0,0))
    for f,w in faces(FMAIN):
        wall(f,w,5.99,15.36,'Brick')
        east=f.x>282
        north=f.y>73.5
        n=5 if north else 1 if east else max(1,round(w/4.825))
        if w>2.47:
            u=1.177 if east and f.y<55 else -1.268 if east and f.y>67 else 0
            length=(w*.63 if east else w)
            g=f.wall(u,0,0)
            classical_row(g,length,6.787,9.641,True,rng,n,'Brick')
            classical_row(g,length,11.473,13.822,False,rng,n,'Brick',False,False)
        line(f,w,11.345,.139,STONE,.086)
        line(f,w,6.061,.123,ASH,.193)
        cornice(f,w,14.742)
        line(f,w,15.285,.114,S,.135)
        if w>4.2:
            for j in range(n+1):
                if east and j==0 or j==n and not east:continue
                u=(j/n-.5)*w+(.396 if j==0 else -.396 if j==n else 0)
                f.b('Brick',u,-.227,10.525,.684,.168,7.453)
                f.b(S,u,-.32,14.014,.781,.23,.511)
                for a in (-.308,0,.308):
                    f.b(STONE,u+a,-.435,14.155,.106,.079,.213)
                f.b(STONE,u,-.26,6.823,.786,.24,.282)
    # Setback window band surrounding the fourth floor, with a terrace
    # and raised mechanical loft distinct from the original brick cornice.
    for f,w in faces(FHOOD):
        wall(f,w,5.97,10.033,R)
        line(f,w,10.012,.113)
        if w>6 and f.x>251:balustrade(f,0,10.02,w)
        if w>6 and f.x>251:
            for j in range(5):
                pane(f,(j-2)*3.07,6.793,9.044,1.33,rng,PEARL,2)
    for f,w in faces(FUPPER):
        wall(f,w,15.357,18.522,'BrickRed')
        edge=w/max(1,round(w/2.118))
        if w>1.57:
            for j in range(round(w/edge)):
                x=(j+.5)*edge-.5*w
                pane(f,x,15.943,18.144,edge-.304,rng,IRON,1,'tall')
        line(f,w,18.477,.184,'CopperDark',.214)
    group(FAC+' • Roof')
    poly('Roof',FBASE.difference(FMAIN).difference(FHOOD),5.871,.167,True)
    poly('Roof',FHOOD,9.74,.177,True)
    poly('Roof',rect(249.31,64.44,253.87,68.28),6.031,.746,True)
    poly('Roof',FMAIN.difference(FUPPER),15.198,.172,True)
    poly('Garden shingles',FUPPER,18.377,.141,True)
    box('Band',253.714,66.345,6.954,.311,3.828,.357)
    box('BrickRose',251.662,68.132,6.902,4.36,.254,.26)
    # Pan tile pitched roof around a shallow, nearly flat center.
    core=rect(260.69,57.78,276.48,67.52)
    high=core.union(rect(273.38,50.7,276.48,67.38)).union(rect(259.51,49.86,266,60))
    poly('Roof',high,18.517,2.024,True)
    for f,w in faces(core):
        if f.y<57.9:continue
        depth=3.743 if f.y>67 else (3.13 if f.x<261 else 4.21)
        f.q('BrickRose',(-w/2-depth,-depth,18.982),(w/2+depth,-depth,18.982),
            (w/2,0,20.54),(-w/2,0,20.54),True)
        for u in range(-round(w*2),round(w*2)+1):
            f.r('Brick',(.25*u*(1+2*depth/w),-depth,18.994),(.25*u,0,20.543),.027,5)
    poly('BrickRed',rect(265.26,50.73,280.04,59.58),18.51,.539,True)
    poly('Ivory',Polygon([(265.43,45.072),(269.952,43.946),(274.115,45.126),
               (274.126,56.852),(265.43,56.852)]),18.523,.517,True)
    box('Campus slate',277.74,64.557,19.128,3.989,11.857,.217,collision=True)
    for j in range(11):
        box('Steel',281.338,50.704+1.948*j,15.548,1.36,1.24,.389)
        cone(IRON,281.338,50.704+1.948*j,15.739,.383,.381,.053,12)
    box('Steel',274.825,70.951,20.079,3.013,5.99,2.979,collision=True)
    box(S,274.825,70.951,21.567,3.246,6.071,.197)
    for x in [273.81,274.79,275.78]:
        for j in range(4):
            cone('Steel',x,68.7+1.42*j,21.661,.419,.394,.113,12)
            cone(IRON,x,68.7+1.42*j,21.778,.321,.316,.041,12)
    for f,w in faces(FLOFT):
        wall(f,w,18.53,25.72,'BrickBrown')
        line(f,w,25.69,.137,ASH,.181)
        for x in (-w*.261,0,w*.261):
            f.b(IRON,x,-.217,23.164,w*.226,.116,3.847)
            for j in range(11):
                f.panel('Steel',x,-.285,21.522+j*.329,w*.215,.113)
    poly('Roof',FLOFT,25.554,.186,True)
    for x in [259.264,262.843]:
        box('Grey',x,56.958,26.101,2.804,5.862,.722)
        for y in [55.515,58.257]:
            cone('Steel',x,y,26.462,1.133,1.032,.41,16)
            cone(IRON,x,y,26.878,.964,.927,.079,16)
            for j in range(5):box('Grey',x,y,26.969,.048,1.877,.055,pi*j/5)
            cone('Grey',x,y,26.97,.173,.151,.151,8)

def presidential(rng):
    group(PRES+' • Facade')
    for f,w in faces(PMASS):
        east=f.x>282
        west=f.x<271
        n=5 if east or west else 2
        wall(f,w,-.35,5.941,S)
        wall(f,w,5.941,18.023,'Brick')
        pitch=4.855 if n==5 else 5.73
        gaps=[]
        for j in range(n):
            x=(j+.5-.5*n)*pitch
            if east and j==2:
                x=.28
                g=f.wall(x,0,0)
                leaves(g,.47,WOOD,1.786)
                g.b(STONE,0,-.317,3.208,2.592,.372,.204)
                for h,d in [(3.343,.364),(3.434,.535),(3.544,.721)]:
                    g.b(S,0,-d*.5-.199,h,2.784,d,.122)
                for s in (-1,1):
                    g.b(STONE,s*1.14,-.301,1.702,.326,.237,2.862)
                    g.b(STONE,s*1.21,-.431,2.953,.316,.234,.518)
                    lantern(g,1.723*s,-.252,2.424)
                _text(g,'60',0,-.506,3.205,.194,.113,DARK,4)
                gaps.append((x,2.335,.302,3.531))
            elif not (west and j==0):
                ashlar_window(f,x,2.488,4.838,1.321 if n==5 else .794,rng,east)
                gaps.append((x,1.321 if n==5 else .794,2.488,4.838))
        rustication(f,w,.428,5.786,gaps)
        if not east:line(f,w,1.013,.141,ASH,.148)
        line(f,w,5.797,.142,ASH,.213)
        line(f,w,5.934,.102,STONE,.249)
        classical_row(f,pitch*n,6.844,9.318,True,rng,n,'Brick')
        line(f,w,10.579,.138,STONE,.103)
        classical_row(f,pitch*n,10.816,13.38,False,rng,n,'Brick',False,False)
        line(f,w,14.297,.106,STONE,.202)
        line(f,w,14.429,.152,S,.163)
        for j in range(n):
            x=(j+.5-.5*n)*pitch
            pane(f,x,14.568,16.613,.812,rng,PEARL,2)
            for s in (-1,1):
                f.b(RED,x+s*.739,-.196,15.581,.239,.128,2.172)
        for j in range(n+1):
            x=(j-.5*n)*pitch
            if j==0:x+=.627
            if j==n:x-=.627
            g=f.wall(x,-.224,15.57)
            g.q(STONE,(-.471,0,0),(0,0,-.161),(.471,0,0),(0,0,.161))
        cornice(f,w,17.411)
        line(f,w,17.625,.289,RED,.104)
        line(f,w,17.822,.104,STONE,.167)
    for f,w in faces(PEND):
        if f.x>270:continue
        wall(f,w,.057,5.991,S)
        wall(f,w,5.991,10.61,'Brick')
        for x in [-1.437,1.437]:
            ashlar_window(f,x,2.03,4.798,1.074,rng)
            pane(f,x,6.864,9.221,1.203,rng,PEARL,2,'tall')
        line(f,w,5.894,.152)
        line(f,w,10.482,.254)
        line(f,w,10.641,.092)
    group(PRES+' • Roof')
    poly('Roof',PMASS,17.892,.144,True)
    poly('Roof',PEND,10.456,.158,True)
    for f,w in faces(PEND):
        if f.x>270:continue
        f.b('Brick',0,0,11.069,w,.191,.961)
        line(f,w,11.564,.143)
    # Two original stacks projecting clear of the green copper penthouse.
    for y in (15.49,32.951):
        for x in (271.51,282.211):
            box(R,x,y,18.626,1.035,1.124,2.121)
            box(S,x,y,19.641,1.178,1.299,.133)
            box('Campus slate',x,y,19.722,.657,.731,.108)
    for x,y,w,d,z in ((277.565,24.282,8.734,9.826,21.291),(272.276,24.277,1.846,8.952,20.678)):
        box('CopperDark',x,y,(z+17.924)*.5,w,d,z-17.924,collision=True)
        box('Copper',x,y,z,w+.132,d+.137,.107)
        for j in range(round(w/.56)):
            box('CopperDark',x-w/2+.281+j*.56,y,z+.092,.044,d,.093)
    for x,y in [(271.918,27.727),(272.719,30.644)]:
        box('BrickClaret',x,y,20.846,.979,.941,4.289)
        box(ASH,x,y,22.995,1.146,1.089,.132)
        cone(IRON,x,y,23.069,.251,.265,.412,8)
    for y in (12.409,36.298):
        box(RED,276.856,y,18.393,11.821,.309,.815)
        box(S,276.856,y,18.826,11.93,.351,.084)


def light_court():
    # Classified ground between the two western roof lines resolves a
    # narrow lower garden (2.1 m) above the shared basement. Keep both
    # the turf and its companion walk open to the northern pavement.
    group(FAC+' • Light court')
    poly('CutStone',rect(253.77,47.96,257.69,65.65),1.953,.197,True)
    for j in range(12):
        y=48.242+1.396*j
        box('Shade',255.805,y,2.154,3.74,.014,.008)
    for j in range(4):
        x=253.813+j*.923
        box('Shade',x,56.73,2.153,.015,17.151,.008)
    poly('Grass2',rect(254.045,48.343,255.167,62.27),2.152,.049)
    for x in (254.05,255.15):
        box(ASH,x,55.305,2.207,.095,14.072,.103)
    rng=Random(2546)
    for j in range(24):
        y=48.577+j*.579
        for k in range(2):
            x=254.392+k*.381+rng.uniform(-.096,.089)
            h=rng.uniform(.371,.596)
            f=Frame(x,y,2.197)
            f.sphere('Yew green',0,0,h,.301,.384,.429,n=8)
            for i in range(16):
                a=i*.618*tau
                f.sphere(rng.choice(('Box-shade','Yew light','Box-leaf')),cos(a)*.24,
                        sin(a)*.267,h+rng.uniform(-.177,.311),.124,.136,.136,n=5)
    for j in range(4):
        y=65.65+j*.69
        quad('CutStone',(253.77,y,2.15+j*.052),(257.69,y,2.15+j*.052),
            (257.69,y+.69,2.202+j*.052),(253.77,y+.69,2.202+j*.052),True)

def interiors(b):
    # Keep the historical common-room studies, including their landing
    # positions, within the recut plates. No new private room is inferred.
    name=b['name']
    for i,level in enumerate(b['levels']):
        plate=PLANS[name][i]
        group(name+' • Level '+level)
        z,h=b['z'][i:i+2]
        poly('Terrazzo' if level==b['entry'] else 'Floor',plate,z-.179,.179,True)
        if name==WIEN and level in commons.PLANS[WIEN]:
            p=commons.layout(name,level)
            if i>=10:
                p.areas=[piece.intersection(plate.buffer(-.184)) for piece in p.areas]
                p.lounges=[(x,min(y,59.097),a,w,d) for x,y,a,w,d in p.lounges]
                p.lights=[v for v in p.lights if v[1]>23]
            assert plate.contains(p.space.buffer(.117))
            commons._build(p,Frame(0,0,z),h-z-.179,name,level)

def refine(scene):
    buildings={b['name']:b for b in scene['buildings'] if b['name'] in HALLS}
    assert len(buildings)==3
    keep=[m for m in scene['meshes'] if m['name'].partition(' • ')[0] not in buildings]
    with _capture() as pieces:
        for name,b in buildings.items():
            assert len(PLANS[name])==len(b['levels'])==len(Z[name])-1
            assert all(p.is_valid for p in PLANS[name])
            b.update(z=Z[name].copy(),ground=DOOR[name][2],front=FRONT[name],
                     door=DOOR[name].copy(),survey_datum_m=40.5,
                     level_polygons=[ring(p) for p in PLANS[name]])
            interiors(b)
        rng=Random(60116)
        wien(rng)
        faculty(rng)
        presidential(rng)
        light_court()
    for s in scene['spawns']:
        name=s.get('building')
        if name not in buildings:continue
        i=buildings[name]['levels'].index(s['level'])
        s['z']=Z[name][i]
        if name==FAC and s['level']=='5':s.update(x=261.33,y=55.25)
        assert shapely.contains_xy(PLANS[name][i].buffer(-.34),s['x'],s['y']),s
    for m in pieces.values():
        assert m['material'] in scene['materials'],m['material']
        v=np.reshape(m['vertices'],(-1,3))
        ix=np.reshape(m['indices'],(-1,3))
        a,b,c=v[ix].transpose(1,0,2)
        # The packet records millimetres. Cull collapsed lettering, sphere
        # poles and the triangular ends of the copper hipped roof.
        good=np.linalg.norm(np.cross(b-a,c-a),axis=1)>1e-9
        if not good.all():m['indices']=ix[good].ravel().tolist()
    scene['meshes']=keep+[m for m in pieces.values() if m['indices']]
    return scene
