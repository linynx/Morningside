"""West front revision. Distances are the existing surveyed metre grid.

Sources and limits in output/cathedral32/README.md. Preserve v29's
surveyed footprint and calibrated roof silhouette, ledges, nave and apse.
"""
from math import sin, cos, pi, tau, atan2, acos, hypot, sqrt
from itertools import pairwise
from random import Random
import numpy as np
import geom
from geom import group, box, rod, quad, cone
from cathedral29 import (
    X,Y,WEST,GOTHIC, GLASS, PANE, STONE, GREY, RIM, INK, IRON, FACET, CAP,
    COAL, TRIM, COPPER, BRONZE, BRASS, EAVE, TARNISH, arch, trace, spire,
    gable, arcades, west_pier, window, courses, relief, rose, tablet,
    towers,nave,dome,apse,grounds,door,
)
from stonework import _capture

IVORY='Portal pale stone'
ASH='Portal grey stone'
DEEP='Portal undercut'
DARK='West lead'
WASH='Portal weathering'
OX='Verdigris Bronze'
GOLD='Raised Bronze'
WINE='Darkened Bronze'
RED='Portal oxblood'
BLUE='Portal cobalt'
GILT='Portal Gilt'


def cornice(f,m,x,y,z,r,profile,n=10):
    # Mouldings share the same ring vertices at each change in radius.
    bins=[]
    for h,k in profile:
        for j in range(n):
            bins.append(f.p(x+r*k*cos(tau*j/n),y+r*k*sin(tau*j/n),z+h))
    idx=[]
    for i in range(len(profile)-1):
        for j in range(n):
            a,b=i*n+j,i*n+(j+1)%n
            idx.extend((a,b,b+n,a,b+n,a+n))
    for i in range(1,n-1):
        k=len(bins)-n
        idx.extend((0,i+1,i,k,k+i,k+i+1))
    geom.emit(m,bins,idx)


def ridge(f,path,d,r,mat=RIM,edge=ASH):
    # Bevel an open line or continuous ornamental loop.
    rows=[]
    for i,(x,z) in enumerate(path):
        a=path[max(i-1,0)]
        b=path[min(i+1,len(path)-1)]
        h=hypot(b[0]-a[0],b[1]-a[1])
        if h<1e-8:continue
        u,v=r*(a[1]-b[1])/h,r*(b[0]-a[0])/h
        rows.append(((x-u,d,z-v),(x,d-r*1.2,z),(x+u,d,z+v)))
    for (a,b,c),(x,y,z) in pairwise(rows):
        f.q(mat,a,x,y,b)
        f.q(edge,b,y,z,c)


def rose_bead(f,x,y,z,r,m=CAP,theme=ASH):
    # Recessed square flower with sloping petals.
    p=(x,y,z)
    for i in range(4):
        s,c=sin(pi*.5*i),cos(pi*.5*i)
        a=(x+r*(c*.65-s*.35),y-.15*r,z+r*(s*.65+c*.35))
        b=(x+r*(c*.65+s*.35),y-.15*r,z+r*(s*.65-c*.35))
        k=(x+c*r,y-.82*r,z+s*r)
        f.t(m,b,k,p);f.t(theme,p,k,a)


def robe(f,x,y,z,h,key,pair=False,scribe=False,majesty=False):
    """A carved silhouette assembled from irregular cloth rings, a
    frontal facial relief and individually posed, sleeved arms."""
    rnd=Random(78071+key)
    dress=[RIM,STONE,RIM,STONE,RIM][key%5]
    trim=CAP if key%2 else STONE
    shift=rnd.uniform(-.034,.034)
    drift=rnd.uniform(-.023,.023)
    lean=rnd.uniform(-.026,.026)
    slim=.81 if pair else 1
    # Torso, skirt and wavy hem, folds carried from waist to base.
    bins=[];ids=[]
    sections=[(-.018,.126,.094,0),(.04,.121,.094,0),(.206,.107,.079,shift*.5),
              (.402,.083,.075,shift),(.547,.082,.071,0),(.583,.076,.073,0),
              (.698,.103,.089,lean*.8),(.757,.125,.077,lean),(.798,.074,.056,lean),(.82,.037,.045,lean)]
    n=26
    for i,(v,w,d,offset) in enumerate(sections):
        for j in range(n):
            a=tau*j/n
            dr=1+(.126*sin(8*a+key-v*.69)+.053*cos(11*a-5*v))*min(1.,(1-v)*1.5)
            t=v+.009*sin(4*a+key)+.008*cos(a)
            xx=offset+w*dr*cos(a)*slim
            yy=d*dr*sin(a)+.009*cos(a+v*4)
            bins.append(f.p(x+xx*h,y+yy*h,z+h*t))
            if i:
                u=(i-1)*n+j;q=(i-1)*n+(j+1)%n
                ids.extend((u,q,q+n,u,q+n,u+n))
    geom.emit(dress,bins,ids)
    def pt(u,v,t):
        return x+u*h,y+v*h,z+t*h
    def bead(m,a,b,c,u,v,t,n=7):
        f.sphere(m,*pt(a,b,c),u*h,v*h,t*h,n)
    def link(m,a,b,w,n=6):
        f.r(m,pt(*a),pt(*b),w*h,n)
    for sign in [-1,1]:
        bead(trim,sign*.054,-.057,.023,.042,.079,.023,6)
    # Curved gathered folds run under the elbows down either side of
    # the garment. Independently tilted strips avoid symmetrical poses.
    b=1 if key%2 else -1
    for j in range(6):
        t=(j-2.5)/2.5
        stages=[(.02,.093,-.073,.0),(.112,.102,-.078,.006),(.237,.078,-.082,.018),
                (.319,.066,-.083,.026),(.417,.062,-.079,.045),(.504,.053,-.077,.059),
                (.601,.065,-.081,.046),(.667,.063,-.093,.023),(.758,.084,-.081,.004)]
        prev=None
        for v,w,d,delta in stages:
            u=(t*w+b*delta+shift*sin(v*4))*slim
            rad=.012*slim*(1+sin(v*6)*.21)
            row=[pt(u-rad,d+.029*t*t,v),pt(u,d+.027*t*t-.018,v+.002),pt(u+rad,d+.029*t*t,v)]
            if prev:
                f.q(dress,prev[0],prev[1],row[1],row[0])
                f.q(trim,prev[1],prev[2],row[2],row[1])
            prev=row
    for j in range(4):
        for i in range(4):
            u=(i-2)*.043
            v=.554-.039*j
            link(trim,(u,-.101,v+u*u*6), (u+.043,-.101,v+(u+.043)**2*6),.007,4)
    # Cowls and locks are deeper than the main planes of the face.
    u=lean+drift
    look=-1 if key%2 else 1
    if scribe:look=-1
    f.cylinder(trim,x+lean*h,y,z+.776*h,.045*h,.039*h,.09*h,7)
    bead(trim,u,.012,.914,.075,.068,.087,9)
    bead(dress,u,-.023,.891,.062,.061,.084,10)
    nose=u+look*.008
    for sign in [-1,1]:
        bead(trim,u+sign*.061,.009,.874,.016,.046,.068,6)
        bead(ASH,nose+.024*sign,-.078,.899,.014,.004,.006,5)
        link(IVORY,(nose+sign*.005,-.082,.91),(nose+sign*.045,-.071,.917),.007,5)
        link(dress,(u+sign*.009,-.065,.96),(u+sign*.054,-.044,.931),.011,5)
        bead(dress,u+sign*.062,-.011,.889,.008,.015,.02,5)
    bead(IVORY,nose,-.081,.888,.011,.016,.023,6)
    link(trim,(nose-.022,-.081,.861),(nose+.023,-.081,.864),.004,5)
    if key%3!=1 or scribe:
        for j in range(-2,3):
            link(trim,(nose+j*.016,-.063,.864),(nose+j*.008,-.068,.774+.012*abs(j)),.013,5)
    if key%6==0:
        cornice(f,trim,x+u*h,y,z+.942*h,.074*h,
                [(0,1),(.014*h,1.13),(.028*h,1.04),(.046*h,1.11)],8)
    # Each sleeve follows its own bent elbow. Attributes are set close
    # to the fingers rather than pasted across the front of the robe.
    for s in (-1,1):
        shoulder=(lean+s*.098*slim,0,.733)
        elbow=(s*.116*slim,-.018,.528+rnd.uniform(-.03,.06))
        hand=(s*rnd.uniform(-.025,.08),-.122,.56+rnd.uniform(-.063,.106))
        if scribe:
            hand=(s*.055,-.144,.626 if s==1 else .595)
        elif majesty:
            elbow=(s*.196,-.019,.727);hand=(s*.32,-.05,.746)
        elif key%4==0 and s==1:
            hand=(.089,-.098,.718)
        elif key%3==2 and s==-1:
            hand=(-.092,-.092,.38)
        link(dress,shoulder,elbow,.045,8)
        for ds in [-.019,.019]:
            link(trim,(shoulder[0]+ds,-.037,shoulder[2]),(elbow[0]+ds,-.066,elbow[2]),.011,5)
        bead(dress,*elbow,.045,.042,.045,7)
        end=tuple(a*.16+b*.84 for a,b in zip(elbow,hand))
        link(trim,elbow,end,.036,7)
        link(dress,end,hand,.021,6)
        bead(IVORY,*hand,.024,.02,.031,7)
        link(trim,(s*.104*slim,-.028,.764),(s*.044,-.095,.599),.017)
        if not majesty:
            link(trim,(s*.044,-.095,.599),(-s*.081,-.062,.414),.012,5)
            link(trim,(s*.066,-.079,.489),(s*.086,-.076,.094),.009,5)
    if scribe:
        # John and his writing tablet and quill.
        f.b(RIM,*pt(.014,-.143,.58),.117*h,.013*h,.139*h,turn=.14)
        for j in range(4):link(ASH,(-.028,-.159,.61-.018*j),(.036,-.159,.61-.018*j),.002,4)
        link(trim,(-.026,-.167,.592),(-.118,-.147,.732),.006)
        link(IVORY,(-.074,-.157,.666),(-.127,-.15,.753),.011)
    elif key%4==0:
        link(CAP,(.096,-.096,.085),(.089,-.096,.899),.009)
    elif key%4==1:
        f.b(trim,*pt(0,-.096,.571),.09*h,.047*h,.119*h,turn=-.161)
        f.b(dress,*pt(.005,-.119,.57),.083*h,.011*h,.111*h,turn=-.161)
        for m in range(3):link(IVORY,(-.03,-.129,.599-.016*m),(.029,-.131,.599-.016*m),.002,4)


def flower_window(f,x,y,z,r):
    # The lower rose is pierced into seven rounded openings with a
    # polygonal centre. Each trefoil occupies its own carved edge.
    trace(f,x,z,[(0,y,DEEP),(.963*r,y,ASH),(1.017*r,y-.06,IVORY),(1.074*r,y-.04,None)],56)
    for i in range(7):
        a=pi/2+i*tau/7
        u,v=x+r*.623*cos(a),z+r*.623*sin(a)
        trace(f,u,v,[(0,y-.012,DARK),(.248*r,y-.012,ASH),
              (.262*r,y-.104,RIM),(.307*r,y-.155,CAP),(.324*r,y-.031,None)],16)
        for j in [-1,0,1]:
            b=a+j*.919
            xx,zz=u+.276*r*cos(b),v+.276*r*sin(b)
            rose_bead(f,xx,y-.154,zz,.046*r)
        for j in [0,1]:
            b=a+pi/7*j
            rose_bead(f,x+1.035*r*cos(b),y-.098,z+1.035*r*sin(b),.072*r,RIM,ASH)
    trace(f,x,z,[(0,y-.012,INK),(.234*r,y-.022,RIM),(.314*r,y-.127,None)],21)


def main_rose(f):
    x,y,z,r=0,-.566,27.979,6.096
    trace(f,x,z,[(0,y,DARK),(.947*r,y,DEEP),(.951*r,y-.172,RIM),
             (.962*r,y-.206,CAP),(.986*r,y-.211,ASH),(r,y-.151,CAP),(1.035*r,y-.114,None)],96)
    def pol(a,h):return (x+r*h*cos(a),z+r*h*sin(a))
    def sweep(path,d,w,m=RIM):
        ridge(f,path,y-d,w,m,ASH)
    # Two interwoven systems: eight larger loops around sixteen lobes
    # and a narrower tracery thread curving inside each opening.
    for i in range(16):
        a=tau*i/16+pi/2
        for k in range(11):
            lo=.132+.074*k
            hi=lo+.069
            for j in range(2):
                t=a+pi/16*(j-1)
                def pt(b,h):
                    u,v=pol(b,h)
                    return u,y-.014,v
                tint=GLASS[(k+i%2+2*j)%3]
                f.q(tint,pt(t,lo),pt(t,hi),pt(t+.188,hi),pt(t+.188,lo))
        for k in [-1,1]:
            profile=[(.127,.365),(.277,.726),(.426,.871),(.529,.802),(.599,.59),(.656,.221),(.661,0.)]
            path=[pol(a+t*k*pi/16,h) for h,t in profile]
            sweep(path,.094,.066)
            profile=[(.287,.268),(.461,.551),(.563,.46),(.614,.209),(.622,0)]
            sweep([pol(a+t*k*pi/16,h) for h,t in profile],.058,.023,CAP)
        if i%2==0:
            for k in [-1,1]:
                profile=[(.586,1.527),(.652,1.436),(.739,1.278),(.821,1.007),
                         (.882,.688),(.916,.367),(.93,0.)]
                sweep([pol(a+t*k*pi/16,h) for h,t in profile],.145,.088)
                profile=[(.629,1.171),(.749,.912),(.788,.621),(.803,.352),(.784,0.)]
                sweep([pol(a+t*k*pi/16,h) for h,t in profile],.113,.052,CAP)
                profile=[(.626,1.043),(.706,1.464),(.768,1.642),(.881,1.746),(.93,1.98)]
                sweep([pol(a+t*k*pi/16,h) for h,t in profile],.129,.066)
                rose_bead(f,pol(a+pi*k/16,.84)[0],y-.155,pol(a+pi*k/16,.84)[1],.144,CAP,ASH)
    trace(f,x,z,[(0,y-.041,GLASS[0]),(.12*r,y-.041,RIM),(.131*r,y-.213,ASH),
                 (.146*r,y-.23,RIM),(.172*r,y-.119,None)],48)
    for i in range(16):
        u,v=pol(i*tau/16,.15)
        rose_bead(f,u,y-.205,v,.109,IVORY,ASH)


def bronze_door(f,x,w,z,h):
    """Two 6 × 18 ft leaves, 15 panels apiece, patinated bronze
    reliefs within castellated, beaded stiles."""
    y=-.267
    f.b(INK,x,y+.034,z+h/2,w+.192,.179,h+.155,True)
    for side in [-1,1]:
        p=x+side*w*.249
        f.b(BRONZE,p,y-.095,z+.5*h,.492*w,.131,h-.024)
        for j in range(5):
            v=z+(j+.5)*h*.2
            for i in [-1,0,1]:
                a=p+i*.154*w
                f.b(WINE,a,y-.166,v,.149*w,.038,h*.19)
                # Chamfered inner panel, cast as part of the door.
                def ring(k,depth):
                    return [(a+dx*(.253-k),y-depth,v+dz*(.507-k)) for dx,dz in ((-1,-1),(1,-1),(1,1),(-1,1))]
                for A,B,m in [(ring(0,.186),ring(.016,.215),BRASS),(ring(.016,.215),ring(.038,.202),BRONZE)]:
                    for s in range(4):f.q(m,A[s-1],A[s],B[s],B[s-1])
                f.panel(BRONZE,a,y-.201,v,.434,.939)
                tablet(f,a,y-.22,v,int(a*1100+v*31))
                # Small border rosettes break up the grid.
                for s in [-1,1]:
                    for k in [-1,1]:
                        rose_bead(f,a+.151*s,y-.245,v+.372*k,.031,GOLD,BRASS)
                for k in range(4):
                    q=v-.33+.246*k
                    f.t(OX,(a+.226,y-.21,q),(a+.243,y-.225,q+.058),(a+.224,y-.215,q+.099))
            for i in [-1,1]:
                a=p+i*.077*w
                for k in range(7):
                    q=v-.436+.147*k
                    f.t(GOLD,(a-.026,y-.185,q),(a+.023,y-.198,q+.061),(a-.008,y-.238,q+.133))
        for k in [-1,1]:
            f.b(BRONZE,p+k*w*.231,y-.194,z+h*.5,.081,.073,h)
            f.b(BRASS,p+k*w*.231,y-.23,z+h*.5,.041,.024,h)
        for k in range(6):
            f.b(BRONZE,p,y-.183,z+h*k*.2,.451*w,.052,.057)
            for i in range(-4,5):
                rose_bead(f,p+i*.175,y-.211,z+k*h*.2,.028,BRASS,OX)
        for v in (1.11,1.56):
            f.r(BRASS,(x+side*.149,y-.202,v),(x+side*.149,y-.325,v),.023,7)
        f.r(GOLD,(x+side*.149,y-.325,1.107),(x+side*.149,y-.325,1.562),.021,8)
    f.b(CAP,x,y-.081,z+h+.207,w+.244,.424,.413)
    f.b(ASH,x,y-.211,z+h+.39,w+.286,.259,.092)
    for side in [-1,1]:
        u=x+side*(w*.5+.059)
        f.b(IVORY,u,y-.12,z+h*.5,.131,.284,h)
        for j in range(38):rose_bead(f,u,y-.271,z+.093+j*.141,.056,ASH,CAP)


def screen(f,x,z,w,center):
    # Recessed carved tableaux, cusped transoms and nested archivolts.
    # The screen sits in front of pale coursed backing stone.
    r=w*.487
    y=-.404
    spring=z+.501
    a=spring+.114
    arch(f,x,spring+.302,r,1.148*r,[(0,y,DEEP),(.059,y-.147,ASH),(.135,y-.21,CAP),
         (.211,y-.23,IVORY),(.265,y-.172,None)],14,a-.104,ASH)
    arch(f,x,spring+.142,r*.94,.856*r,[(0,y-.042,FACET),(.09,y-.104,RIM),(.161,y-.174,None)],11,a-.105,GREY)
    for j in range(-2,3):
        u=x+j*w*.147
        h=r*(.716-.101*abs(j))+.161
        arch(f,u,spring+h*.752,.143*r,.313*r,[(0,y-.146,ASH),(.041,y-.187,CAP),(.072,y-.253,None)],7,spring+.031,WASH)
    for sign in [-1,1]:
        q=x+sign*(r+.08)
        f.cylinder(RIM,q,-.592,.08,.108,.113,spring,9)
        cornice(f,CAP,q,-.592,spring-.218,.13,[(0,.83),(.05,1.31),(.09,1.18),(.18,1.6),(.253,1.63)],8)
        for j in range(8):
            t=j/8
            u=x+sign*r*(1-t**1.63)
            h=spring+.295+r*1.148*(t*1.39-.38*t*t)
            rose_bead(f,u+.201*sign,y-.21,h,.084,IVORY,CAP)
        # Relief cusps project and cast into the carved spandrel.
        path=[(x+sign*t*r,spring+r*h) for t,h in ((.99,.11),(.93,.34),(.826,.561),(.591,.685),
              (.438,.617),(.448,.811),(.357,.96),(.152,1.087),(0,1.107))]
        ridge(f,path,-.658,.086,IVORY,CAP)
        ridge(f,[(u,h+.1) for u,h in path],-.611,.048,CAP,ASH)
    for i in range(-2,3):
        u=x+i*w*.147
        h=r*(.716-.101*abs(i))
        relief(f,u,-.722,spring-.017,h)
        if center:
            # Restrained traces of polychromy in the frieze.
            f.stroke(RED if i%2 else BLUE,u-.088,spring+.22*h,u+.065,spring+.60*h,-.821,.066)
    for j in range(2):
        f.b(CAP,x,-.461,z+.165+j*.207,w,.235,.211)
        f.b(ASH,x,-.51,z+.054+j*.211,w,.16,.035)
        count=23 if center else 17
        for i in range(count):
            u=x+w*((i+.5)/count-.5)
            rose_bead(f,u,-.587,z+.169+j*.203,.091,IVORY,ASH)
    f.b(IVORY,x,-.456,z+.47,w,.297,.078)


def trumeau(f,x,h,center):
    f.cylinder(CAP,x,-.585,.09,.46,.302,h+.66,10,True)
    cornice(f,ASH,x,-.585,.094,.495,[(0,1.146),(.22,1.146),(.25,1.11),(.27,1.136),(.43,1.125),(.48,1.024),
                            (.557,1.062),(.612,.967),(.672,.952),(.736,.887)],10)
    for j in range(3):
        cornice(f,RIM,x,-.585,.761+j*.666,.456,[(0,1.039),(.031,1.102),(.101,1.102),(.152,.98),
                         (.185,1.018),(.24,.926),(.624,.926),(.657,1.039)],10)
    for j in range(7):
        a=-pi*.5+(j-3)*pi/8
        f.cylinder(CAP,x+.412*cos(a),-.585+.412*sin(a),.977,.04,.047,1.555,6)
    cornice(f,CAP,x,-.661,2.638,.475,[(0,.862),(.074,1.119),(.188,1.041),(.33,1.148),(.395,1.223),(.436,1.223)],10)
    for j in range(7):
        a=-pi*.5+(j-3)*pi/7
        rose_bead(f,x+.507*cos(a),-.668+.51*sin(a),2.889,.126,CAP,ASH)
    if center:
        robe(f,x,-.922,3.089,2.903,31,scribe=True)
    else:
        robe(f,x,-.922,3.089,2.032,23)
    for i in range(4):
        a=h+.481+.118*i
        f.cylinder((IVORY,CAP)[i%2],x,-.599,a,.368+.055*i,.431+.061*i,.11,10)


def jambs(f,x,k,r,inner,spring,depth,center):
    # Six major jambs on either side, each with sculpture and a second
    # tier of smaller polychrome figures. A widening plinth under
    # the carving is set on stepped grey granite foundations.
    n=6 if center else 4
    w=(r-inner)/n
    L=hypot(depth,r-inner)/n
    a=atan2(depth,r-inner)
    for j in range(n):
        t=(j+.5)/n
        g=f.wall(x+k*(inner+w*n*t-.081),-.291-depth*t,.093,-k*a)
        if center:
            g.b(GREY,0,.028,.757,L+.013,.591,1.524,True)
            g.b(FACET,0,-.031,.263,L+.012,.592,.528)
            g.b(CAP,0,-.065,.521,L+.012,.628,.063)
            g.b(RIM,0,-.031,.987,L-.019,.505,.879)
            g.b(CAP,0,-.039,.984,L-.022,.512,.027)
            g.b(ASH,0,-.073,1.446,L+.012,.565,.055)
            g.b(RIM,0,-.086,1.527,L+.012,.602,.096)
            g.b(CAP,0,-.038,1.614,L+.013,.568,.071)
            cornice(g,RIM,0,-.102,1.67,.296,[(0,.825),(.041,1),(.192,1),(.243,.948),(.263,1.04),
                        (.451,.935),(.512,1.22),(.577,1.19),(.624,1.25),(.671,1.21)],9)
            # Cityscape relief beneath the statues, followed by a black
            # stone shadow under the ledge and a continuous pale cap.
            for u in range(5):
                dh=.135+.046*((j*5+u*7)%5)
                top=1.846+dh
                b=(u-2)*.103
                d=-.368+.019*abs(u-2)
                g.b(ASH,b,d,top-dh*.5,.092,.081,dh)
                for m in range(2):
                    g.panel(DEEP,b,d-.044,top-.042-.055*m,.051,.024)
                if u%2:g.cylinder(CAP,b,d,top,.062,.009,.083,4)
            g.cylinder(ASH,0,-.105,2.281,.351,.357,.046,9)
            g.cylinder(CAP,0,-.105,2.342,.369,.369,.103,9)
            paired=j in (1,4)
            sign=int(k>0)
            if paired:
                for i in (-1,1):
                    robe(g,.146*i,-.178-.071*i,2.436,2.363-.149*i,j*7+3*sign+i,pair=True)
            else:
                robe(g,0,-.221,2.436,2.452,6*sign+j)
            cornice(g,IVORY,0,-.102,4.917,.286,[(0,.898),(.049,1.043),(.219,1.146),
                  (.244,1.281),(.322,1.286),(.383,1.15)],8)
            for u in range(-1,2):
                rose_bead(g,u*.183,-.43,5.081,.103,RIM,ASH)
            relief(g,0,-.14,5.3,.951)
            g.b(RED if (j+sign)%2 else BLUE,0,-.215,5.742,.111,.025,.414)
            g.r(GILT,(-.071,-.247,5.551),(.076,-.239,5.894),.016,4)
            cornice(g,CAP,0,-.064,6.3,.223,[(0,.9),(.175,1),(.285,1.28),(.381,1.357),
                                                  (.454,1.367),(.53,1.492),(.606,1.191)],8)
            for m in (-1,1):
                g.r(ASH,(m*.261,-.286,6.69),(m*.056,-.339,6.992),.034,5)
                g.r(IVORY,(m*.244,-.305,6.687),(0,-.338,6.9),.033,5)
        else:
            g.b(GREY,0,.024,.736,L+.018,.502,1.481,True)
            g.b(CAP,0,-.035,1.443,L+.018,.578,.091)
            g.b(ASH,0,-.018,.386,L+.011,.565,.104)
            g.b(RIM,0,-.017,.944,L-.017,.491,.885)
            # The southwest portal contains unfinished blockwork.
            if x>0:
                g.b(CAP,0,-.08,3.665,L*.78,.434,4.253)
                g.panel(DEEP,0,-.305,4.616,L*.625,.644)
                g.b(ASH,0,-.094,2.628,L*.885,.476,.183)
            else:
                g.b(CAP,0,-.034,2.044,.606,.572,1.117)
                relief(g,0,-.186,2.575,2.694)
                g.cylinder(CAP,0,-.12,5.2,.252,.441,.265,8)
            g.cylinder(RIM,0,-.056,5.722,.226,.268,.667,7)


def archivolt(f,x,inner,r,spring,height,depth,center,side):
    # Cut stone arch rings. Swept surfaces and alternating wedge-shaped
    # recessed beds follow a single pair of Gothic arcs.
    count=6 if center else 5 if side else 4
    profile=[]
    step=(r-inner)/count
    shift=((height-r+inner)**2-inner**2)/(2*inner)
    for j in range(count):
        offs=j*step
        y=-.15-depth*j/count
        profile.extend([(offs,y,ASH),(offs+.116*step,y-.063,RIM),
                      (offs+.261*step,y-.125,CAP),(offs+.369*step,y-.107,DEEP),
                      (offs+.53*step,y-.181,IVORY),(offs+.713*step,y-.217,ASH),
                      (offs+.806*step,y-.238,WASH)])
        for k in (-1,1):
            col=x+k*(inner+offs+.054)
            f.cylinder(RIM,col,y-.104,.093,.42*step,.41*step,spring-.093,9)
            for a,b,scale in [(.093,.412,.831),(.532,.202,.719),
                              (spring-.382,.241,.611),(spring-.151,.151,.882)]:
                f.cylinder(FACET,col,y-.104,a,scale*step,(scale+.091)*step,b,7)
            # Individual arch stones alternate into a darker bed.
            for m in range(18):
                def edge(jump,deep,which):
                    radius=inner+shift+offs+step*jump
                    theta=acos(shift/radius)*(m+which)/18
                    return (x+k*(radius*cos(theta)-shift),y-deep,spring+radius*sin(theta))
                mats=[CAP,STONE,RIM,IVORY,STONE]
                a,b,c,d=edge(.819,.259,.052),edge(.976,depth/count-.018,.052),edge(.976,depth/count-.018,.95),edge(.819,.259,.95)
                f.q(mats[(j*6+m*7)%len(mats)],*((a,b,c,d) if k>0 else (d,c,b,a)))
            rad=inner+shift+(j+.337)*step
            n=38 if center else 23 if side else 14
            for m in range(n):
                a=acos(shift/rad)*(m+.5)/n
                u=x+k*(rad*cos(a)-shift)
                p=spring+rad*sin(a)
                if center or j%2:
                    rose_bead(f,u,y-.163,p,.114,CAP if j%2 else IVORY,ASH)
                if j in [0,3,5] and center:
                    for sideleaf in [-1,1]:
                        q=(u+sideleaf*.074,y-.178,p+.049)
                        f.t(IVORY,q,(u,y-.255,p+.069),(u+sideleaf*.021,y-.199,p+.127))
    profile.append((r-inner,-depth-.15,None))
    contour=arch(f,x,spring,inner,height-(r-inner),profile,32,.093)
    high=max(t[2] for t in contour)
    for a,b in pairwise(contour):
        aa=(a[0],a[1],high+.205)
        bb=(b[0],b[1],high+.205)
        f.q(STONE,a,b,bb,aa)
    return high


def portal(f,x,r,spring,height,depth,center=False,side=False):
    z=.093
    width=3.63 if center else 2.92 if side else 2.53
    dh=5.48 if center else 4.67 if side else 4.067
    inner=r*(.684 if not side else .706)
    if center or side:
        # Small ashlar field behind both arches. Replaces the previous
        # uninterrupted wall plane in the recessed centre.
        courses(f,x,-.048,inner*2.023,dh+.266,spring+height-1.707,1156)
        for sign in (-1,1):
            u=x+sign*(width*.5+.312)
            if center:bronze_door(f,u,width,z,dh)
            else:door(f,u,-.267,z,width,dh,False)
            screen(f,u,z+dh,width,center)
        trumeau(f,x,dh,center)
        cz,cr=(11.023,1.893) if center else (9.423,1.437)
        flower_window(f,x,-.246,cz,cr)
        if center:
            # Jesus above John, two attendant figures in front of the
            # smaller rose. Their feet share a separately carved corbel.
            for s in (-1,1):
                f.r(ASH,(x,-.523,8.473),(x+s*.582,-.583,9.366),.119,7)
                robe(f,x+s*.419,-.547,9.385,1.621,15+s,pair=True)
            f.cylinder(CAP,x,-.467,8.982,.185,.726,.338,8)
            cornice(f,RIM,x,-.447,8.96,.392,[(0,.802),(.077,.922),(.138,1.292),
                      (.172,1.253),(.245,1.675),(.289,1.766),(.355,1.838),(.411,1.851)],10)
            robe(f,x,-.631,9.314,2.781,39,majesty=True)
            trace(f,x,11.86,[(.183,-.526,GILT),(.338,-.54,None)],24)
    else:
        door(f,x,-.177,z,width,dh)
        arch(f,x,z+dh+.527,1.383,1.695,[(0,-.26,FACET),(.19,-.422,None)],7,fill=GREY)
        for k in [-1,1]:
            ridge(f,[(x+k*u,4.682+t) for u,t in [(1.4,0),(1.081,.661),(.694,.871),(.386,.773),(.157,1.14),(0,1.214)]],
                      -.531,.083,CAP,ASH)
    high=archivolt(f,x,inner,r,spring,height,depth,center,side)
    for k in (-1,1):
        u=x+k*(r+.136)
        f.b(STONE,u,-(depth+.15)*.5,(high+z)*.5,.289,depth+.162,high-z+.41)
        if center or side:jambs(f,x,k,r,inner,spring,depth,center)
    if center or side:
        peak=high+4.157 if center else high+3.248
        y=-depth-.172
        gable(f,x,y-.018,high+.197,r+.28,peak-high-.197,RIM,True)
        for k in (-1,1):
            ridge(f,[(x+k*(r+.172)*(1-t),high+.219+t*(peak-high)) for t in (0,.25,.5,.75,1)],y-.158,.112,ASH,WASH)
        if center:
            f.b(FACET,x,y,peak+1.59,.215,.275,4.274)
            f.b(FACET,x,y,peak+2.54,2.456,.27,.186)
            robe(f,x,y-.159,peak+.407,2.898,19,majesty=True)
        else:relief(f,x,y,peak,1.61)


def pier(f,x,edge):
    west_pier(f,x,edge)
    w=2.306 if edge else 1.782
    # Lines of weathered joints and deeper, nearly black corner mouldings
    # are among the most legible details in the 2016 front photographs.
    for z in (.976,3.194,5.208):
        f.b(WASH,x,-4.349,z,w+.171,.212,.208)
        f.b(CAP,x,-4.345,z+.192,w+.283,.381,.172)
        for k in (-1,1):
            f.b(WASH,x+k*(w*.5+.021),-2.164,z,.109,4.32,.198)
    for z in (13.33,16.377):
        for u in range(-4,5):
            rose_bead(f,x+.182*u,-4.204,z,.096,CAP,WASH)
    for k in (-1,1):
        f.b(WASH,x+k*.511,-4.076,15.054,.111,.148,3.301)
        for i in range(7):
            u=x+(1-i/7)*k*.496
            f.cylinder(WASH,u,-4.032,16.366+i*.198,.073,.125,.214,5)
        for i in range(9):
            t=i/10
            f.r(WASH,(x+k*(.704-.667*t),-3.761,20.874+t*6.471),
                (x+k*(.833-.667*t),-3.702,21.094+t*6.471),.105-.048*t,5)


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
        for u in (7.331,15.058,28.159):pier(f,sign*u,edge=u>27)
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
    main_rose(f)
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
            # Snap each shared nosing *once*, then derive the centre and
            # width. Independent float rounding of adjacent boxes opened
            # a one-millimetre collision slit at x=156.804 in the old steps.
            a,b=round(start+dx*j,3),round(start+dx*(j+1),3)
            x=(a+b)*.5
            box(GREY,x,cy,z-.716,b-a,width,1.432,collision=True)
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
        if abs(y-centre)<10:
            # Stop at the sloping granite parapet in front of the
            # buttress. A rounded terminal returns to the landing.
            pts[-1]=(159.939,-.218)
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
            if k==-1 and abs(y-centre)<10:
                rod(IRON,(x+dx,y,z+.636),(x,y,z+.532),.034,7)


def cheeks():
    # Slim sloping cheeks where the four main piers meet the second
    # stair run. LiDAR picks up four low noses at campus x≈156 m.
    group(GOTHIC+'Step nosings')
    for cy in (-343.728,-336.58,-321.561,-313.552):
        xz=[(154.69,-1.52),(156.041,-.901),(156.489,-.858),(157.7,-.277),
            (159.671,-.264),(160.66,.091)]
        for i,((x,z),(u,v)) in enumerate(pairwise(xz)):
            w=.536
            for s in (-1,1):
                y=cy+w*s
                a=(x,y,z);b=(u,y,v)
                c=(u,y,v-.622);d=(x,y,z-.622)
                quad(RIM,*((a,b,c,d) if s>0 else (a,d,c,b)),True)
                # A stained drip line just below the cap.
                y=cy+(w+.004)*s
                poly=((x,y,z-.098),(u,y,v-.098),(u,y,v-.131),(x,y,z-.131))
                quad(ASH,*(poly if s>0 else poly[::-1]))
            for k in range(2):
                a=.5*k+.002;b=.5*(k+1)-.002
                def pt(t,s):return x+t*(u-x),cy+w*s,z+t*(v-z)
                quad(CAP if (k+i)%2 else IVORY,pt(a,-1),pt(b,-1),pt(b,1),pt(a,1),True)
        for i in (0,-1):
            a,h=xz[i]
            box(RIM,a,cy,h-.251,.061,w*2,.511,collision=True)


def refine(scene):
    scene['materials'].update({k:list(bytes.fromhex(c)) for k,c in [
        (IVORY,'d8cdbc'),(ASH,'897f78'),(WASH,'625953'),(DEEP,'433d3b'),(DARK,'283139'),
        (WINE,'291e1c'),(GOLD,'8d664b'),(OX,'55554a'),(RED,'955b4a'),(BLUE,'4d6976'),(GILT,'af895d'),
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
