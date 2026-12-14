"""W 115th Street pedestrian entrance between Furnald and Lerner.

The OSM node lies on the south pier. The ground and two elevated clusters
in the 2017 survey give the opening a better axis. Only the broad masses are
surveyed. See output/bookstore28/README.md for evidence and assumptions.
"""

from math import cos, sin, pi

import geom
from broadway_gate import DARK, IRON, PINK, ROSE, FLECK
from landmarks import Frame, _text
from stonework import _capture, _weld

# Local X points south, local Y into campus. The campus ground plane is
# preserved including its slight uphill crossfall into the passage.
AXIS = Frame(-117.56, -89.54, -2.80, -pi/2)
STONE = 'Pylon relief'
EDGE = 'Lerner edge Steel'
LEAD = 'Lerner gate Iron'
BEVEL = 'Lerner gate Bronze'


def _course(f, low, high, a, b, material):
    """Four trapezoids and two end faces for a splayed square moulding."""
    for i in range(4):
        g=f.wall(0,0,0,i*pi/2)
        g.q(material,(-a,-a,low),(a,-a,low),(b,-b,high),(-b,-b,high))
    f.q(material,(-b,-b,high),(b,-b,high),(b,b,high),(-b,b,high))
    f.q(material,(-a,a,low),(a,a,low),(a,-a,low),(-a,-a,low))


def _pier(f):
    # The high returns form caps 1.2 m across near Z = +0.24 m.
    f.b(PINK,0,0,.184,1.105,1.105,.512,True)
    f.b(FLECK,0,0,.042,1.131,1.131,.084)
    _course(f,.44,.478,.558,.545,STONE)
    f.b(FLECK,0,0,.509,1.032,1.032,.068)
    _course(f,.541,.623,.535,.457,ROSE)
    f.b(FLECK,0,0,1.59,.91,.91,2.28,True)
    for i in range(4):
        h=.627+i*.451
        f.b(ROSE,0,0,h+.222,.942,.942,.443)
        for j in range(4):
            g=f.wall(0,0,0,j*pi/2)
            g.b(STONE,0,-.475,h+.224,.851,.015,.362)
            g.b(PINK,0,-.478,h+.035,.863,.009,.017)
            for s in [-1,1]:
                g.b(ROSE,s*.446,-.481,h+.224,.028,.024,.39)
    for h,w,t,m in [(2.444,.99,.052,STONE),(2.501,1.044,.066,ROSE),
                    (2.581,1.007,.093,PINK),(2.655,1.035,.054,STONE),
                    (2.801,1.179,.089,ROSE),(2.871,1.204,.068,STONE)]:
        f.b(m,0,0,h,w,w,t)
    _course(f,2.68,2.764,.522,.572,PINK)
    _course(f,2.902,3.003,.587,.386,ROSE)
    f.b(STONE,0,0,3.018,.767,.767,.031)


def _curl(f,x,z,size,sign,turn=1):
    # A tapered C-scroll, sharing its start with the vertical.
    prev=None
    for i in range(14):
        angle=i*.56
        r=size*(1-i*.059)
        p=(x+sign*(size-r*cos(angle)),-.009,z+turn*r*sin(angle))
        if prev:
            f.r(IRON,prev,p,.0125-.00022*i,5)
        prev=p
    f.sphere(BEVEL,*prev,.016,n=5)


def _head(f,x,z):
    f.b(BEVEL,x,0,z,.058,.071,.069)
    f.cylinder(EDGE,x,0,z+.035,.032,.049,.026,6)
    f.cylinder(IRON,x,0,z+.061,.049,.019,.058,6)
    f.cylinder(DARK,x,0,z+.116,.021,.038,.045,4)
    f.cylinder(EDGE,x,0,z+.161,.038,.002,.110,4)


def _leaf(f,width,opening=False):
    """Open leaves have twin horizontals, collars, pivots and a stile."""
    bottom=.149 if opening else .237
    for i,x in enumerate([.045,width-.045]):
        f.b(LEAD,x,0,1.249,.078,.105,2.222,True)
        for z,w in [(bottom+.061,.061),(.484,.028),(1.873,.027),(2.268,.049)]:
            f.b(EDGE,x,0,z,.097,.12,w)
        f.b(IRON,x,0,2.344,.101,.125,.056)
        f.cylinder(IRON,x,0,2.362,.048,.039,.065,8)
        f.sphere(BEVEL,x,0,2.465,.041,.041,.057,n=8)
    for h,t in [(bottom,.089),(.477,.038),(1.866,.044),(2.18,.041),(2.244,.023)]:
        f.b(LEAD,width/2,0,h,width,.081,t,h in (bottom,1.866))
        f.b(EDGE,width/2,0,h+t/2,width,.092,.009)
    count=round(width/.16)
    pitch=(width-.092)/count
    for i in range(1,count):
        x=.046+i*pitch
        f.b(DARK,x,0,(2.27+bottom)/2,.031,.039,2.27-bottom,True)
        f.b(EDGE,x+.013,-.022,(2.18+bottom)/2,.007,.007,2.18-bottom)
        for z in [bottom+.118,.421,1.811]:
            f.b(IRON,x,0,z,.052,.056,.041)
        _head(f,x,2.272)
        # Rings are joined to the next pair of uprights by a small stay.
        if i%2:
            for sign in [-1,1]:
                _curl(f,x,2.021,.086,sign)
                _curl(f,x,.33,.078,sign,-1)
            f.b(BEVEL,x,0,2.024,.052,.054,.069)
    if opening:
        for h in (.346,1.658,2.052):
            f.cylinder(BEVEL,.01,0,h-.094,.052,.052,.19,8)
            f.cylinder(EDGE,.01,0,h+.095,.047,.04,.018,8)
            f.b(IRON,.165,-.035,h,.267,.059,.072)
            for x in [.094,.233]:
                f.r(EDGE,(x,-.046,h),(x,-.082,h),.016,6)
        f.b(IRON,width-.103,0,1.117,.186,.101,.371)
        for s in [-1,1]:
            for z in [.985,1.257]:
                f.r(BEVEL,(width-.125,0,z),(width-.125,s*.134,z),.018,7)
            f.r(BEVEL,(width-.125,s*.134,.98),(width-.125,s*.134,1.259),.018,7)


def _entrance():
    for sign in [-1,1]:
        # The small height difference between pier feet is the crossfall.
        _pier(AXIS.wall(sign*2.273,0,.022-sign*.025))
        # Open inwards. The two trailing edges angle away from the jambs.
        g=AXIS.wall(sign*1.715,.034,0,pi*(.5+sign*.029))
        _leaf(g,1.694,True)
        for z in [.35,1.66,2.055]:
            AXIS.b(IRON,sign*1.765,.039,z,.114,.138,.123)
    # Granite sills step up to meet the two iron returns.
    for u,w,h in [(-3.926,2.351,.308),(3.329,1.138,.223)]:
        AXIS.b(ROSE,u,0,h*.5-.048,w,.349,h+.088,True)
        AXIS.b(STONE,u,0,h-.011,w,.378,.042)
    # Fixed returns between pier and masonry.
    _leaf(AXIS.wall(-5.102,.034,.057),2.356)
    _leaf(AXIS.wall(2.763,.034,0),1.148)
    # Discreet location plate, following wayfinding on campus. No invented
    # construction date, opening times or visitor instructions.
    b=AXIS.wall(-3.91,-.041,1.474)
    b.b(LEAD,0,0,0,1.043,.067,.408)
    b.b('Lerner gate blue',0,-.036,0,1.005,.014,.377)
    b.panel('Lerner sky',0,-.049,.028,.918,.008)
    _text(b,'COLUMBIA UNIVERSITY',0,-.056,.094,.836,.043,'Lerner paper',4)
    _text(b,'Lerner Gate',0,-.056,-.078,.739,.108,'Lerner paper',3)
    for i in [-1,1]:
        for j in [-1,1]:
            b.r(EDGE,(i*.486,-.039,j*.17),(i*.486,-.057,j*.17),.009,6)


def _furnald_edge():
    # A long high return to Furnald's south wall. LiDAR shows a first level
    # near z=0 and a low stretch beyond it. Leave the brick path unaltered.
    f=Frame(-117.54,-87.27,-2.78)
    f.b(PINK,3.957,.412,1.251,6.808,.776,2.669,True)
    f.b("Axial granite",3.957,-.042,.141,6.808,.162,.514)
    for i in range(6):
        g=f.wall(.553+i*1.134,.041,0)
        for j in range(5):
            g.b(ROSE,.564,-.046,.334+j*.486,1.127,.102,.476)
        g.b(STONE,.564,.023,2.576,1.129,.287,.126)
        g.b(PINK,.564,.187,2.705,1.129,.709,.128)
        g.b(STONE,.564,.214,2.801,1.129,.834,.076)
    f.b('Axial granite',3.957,1.665,2.486,6.808,2.135,.329)
    f.b(PINK,7.192,1.546,1.25,.327,2.34,2.581,True)
    # Low granite parapet, open balusters and narrow cap at the uphill end.
    for j in range(6):
        g=f.wall(7.371+j*1.853,.204,.083*j)
        g.b('Axial granite',.918,.159,.67,1.848,.431,1.27,True)
        g.b(STONE,.918,.151,1.341,1.848,.509,.093)
        for i in range(12):
            x=.049+i*.1544
            g.b(IRON,x,.161,1.821,.033,.033,.886)
        for h in [1.488,2.146]:
            g.b(LEAD,.924,.161,h,1.851,.064,.042,h>2)
        g.b(EDGE,.924,.161,2.252,1.863,.091,.057)
        g.b(DARK,.033,.161,1.809,.079,.084,.96,True)
        g.b(EDGE,.033,.161,2.284,.098,.099,.037)


def _threshold():
    # Crossfall across the three granite threshold pieces. The walker's
    # friction and height still come from the continuous underlying paving.
    for j in [-1,0,1]:
        x=j*1.154
        z=.026-.020*x
        f=AXIS.wall(x,0,z)
        for sign in [-1,1]:
            v1=sign*.038
            v2=sign*.323
            f.q("Axial granite",(-.578,v1,.012),(.578,v1,-.012),
                (.578,v2,-.012),(-.578,v2,.012))
        f.q(LEAD,(-.578,-.04,.011),(.578,-.04,-.013),(.578,.04,-.013),(-.578,.04,.011))
        for i in range(-13,14):
            t=.042*i
            f.b(EDGE,t,0,-.020*t+.002,.021,.069,.005)
        if j<1:
            f.b(FLECK,.577,0,-.009,.009,.644,.003)


def refine(scene):
    scene['materials'].update({EDGE:[78,78,72],LEAD:[33,38,41],BEVEL:[99,87,66],
                               'Lerner gate blue':[28,57,92]})
    with _capture() as parts:
        geom.group('Gate • Lerner')
        _entrance()
        _threshold()
        _furnald_edge()
    for mesh in parts.values():
        _weld(mesh,sharp=True)
        scene['meshes'].append(mesh)
    return scene
