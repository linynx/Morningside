"""Seligman Memorial, on the inside bend below the 114th Street steps.

Reconstruction of Walter's 1914 Bear and Faun from LP-2254 pp. 21, 42,
the 2024 Dianne Durante detail views and the older Daytonian photograph.
The sculpture is modelled in metres from the upper surface of the rock
plinth. Position reconciles OSM 11660298311 with sparse canopy-filtered
2017 returns. Rotation, rear and the planting are estimates.
"""
from math import cos, sin, tau, pi
from random import Random
import geom
import numpy as np
from landmarks import Frame
from public_art28 import Casting, lock
from stonework import _capture, _weld
from park29 import grade

X,Y,ANGLE=444.30,-158.34,1.73
BODY='Seligman Bronze'
AGE='Seligman Bronze patina'
FUR='Seligman Bronze ridge'
OX='Seligman Bronze oxide'
CLIFF='Seligman Bronze fold'
SHINE='Seligman Bronze buff'
BRASS='Seligman Bronze lip'
DARK='Seligman Bronze recess'
STONE='Fountain schist'
RIFT='Fountain seam'
SHADE='Fountain foliation'
COAL='Fountain paving'
BORDER='Fountain edge'
LEAVES=('Privet shade','Privet','Privet tip')


def bear(f):
    # The left foreleg hooks over the upper shelf. Its mate hangs freely.
    s=Casting((-.95,-.95,1.41,.97,.62,2.58),.024)
    o,l=s.oval,s.line
    o(-.037,.035,2.111,.521,.293,.213,.075)
    o(.251,.021,2.053,.301,.279,.248,.088)
    o(-.355,-.13,2.164,.299,.294,.268,.085)
    o(-.401,-.278,2.179,.243,.255,.247,.064)
    l((-.486,-.155,2.203,.141),(-.625,-.358,2.065,.108),
      (-.653,-.525,1.923,.084),(-.607,-.625,1.696,.063),k=.045)
    o(-.625,-.5,1.895,.094,.086,.156,.032)
    o(-.586,-.639,1.667,.078,.078,.079,.016)
    l((-.277,-.178,2.235,.136),(-.026,-.291,2.23,.105),
      (-.012,-.405,2.119,.092),(-.022,-.541,2.021,.056),k=.044)
    o(-.042,-.534,2.002,.092,.087,.054,.016)
    for j in range(5):
        t=(j-2)*.026
        o(-.587+t,-.66,1.607+abs(t)*.3,.019,.047,.041,.008)
        o(-.051+t,-.594,1.997,.022,.047,.029,.006)
        f.sphere(SHINE,-.586+t,-.681,1.587+abs(t)*.3,.011,.02,.014,n=6)
    # Extended hocks on the inclined ridge.
    for i in [-1,1]:
        a=.16*i
        o(.352,a,2.041,.23,.135,.196,.039)
        l((.37,a,2.079,.118),(.48,a-.042,1.985,.099),
          (.604,a-.054,1.906,.065),(.723,a-.078,1.891,.043),k=.046)
        o(.735,a-.093,1.882,.072,.069,.047,.029)
        for j in range(4):
            o(.788,a-.135+j*.027,1.879,.052,.024,.037,.012)
    # Downward-turned head, muzzle, ears and undercut eye sockets.
    o(-.367,-.493,1.998,.193,.188,.224,.061)
    o(-.356,-.563,1.891,.164,.136,.142,.048)
    o(-.331,-.609,1.784,.089,.103,.143,.031)
    o(-.319,-.573,1.752,.071,.066,.112,.019)
    for i in (-1,1):
        x=-.372+i*.153
        o(x+.018*i,-.617,2.039+.024*i,.069,.043,.062,.008)
        o(x+.018*i,-.647,2.039+.024*i,.049,.039,.04,.005,cut=True)
        x=-.347+i*.088
        o(x,-.677,1.852,.04,.042,.037,.014,cut=True)
        f.sphere(DARK,x,-.657,1.857,.015,n=8)
        lock(f,BODY,(x+i*.041,-.641,1.875,.005),(x,-.666,1.886,.014),
             (x-i*.045,-.686,1.869,.005))
    s.finish(f,BODY,.00215)
    f.sphere(DARK,-.333,-.671,1.687,.059,.055,.046,n=12)
    for a in [-1,1]:
        f.sphere(BODY,-.333+a*.027,-.716,1.685,.012,.007,.007)
        lock(f,DARK,(-.333,-.68,1.664,.005),(-.333+.057*a,-.636,1.675,.007),
             (-.333+.08*a,-.605,1.743,.003))
    # The upper paw overlaps a thin wedge on the lip.
    lock(f,CLIFF,(-.255,-.417,1.983,.008),(-.144,-.519,1.961,.037),
         (-.036,-.537,1.95,.046),(.13,-.44,1.906,.016))
    for j in range(4):
        x=-.102+.031*j
        lock(f,FUR,(x,-.592,2.009,.009),(x-.002,-.631,1.997,.012),
             (x-.006,-.64,1.976,.006))
    for i in (-1,1):
        x=-.372+.174*i
        ear=[]
        for j in range(12):
            a=(-.21+.143*j)*pi
            ear.append((x+i*.056*cos(a),-.631+.018*cos(a),
                        2.045+.024*i+.048*sin(a),.008+.007*sin(pi*j/11)))
        lock(f,BODY,*ear,n=8)


def faun(f):
    # Seated with knees drawn up to the chest. Both arms take the weight.
    s=Casting((-.234,-.88,.43,.794,.28,1.69),.015)
    o,l=s.oval,s.line
    o(.357,.012,.948,.165,.147,.127,.034)
    o(.324,-.015,1.068,.126,.116,.182,.035)
    o(.287,-.053,1.226,.167,.115,.17,.027)
    l((.166,-.057,1.291,.068),(.31,-.043,1.292,.087),
      (.431,-.031,1.282,.07),k=.034)
    l((.286,-.052,1.286,.072),(.254,-.089,1.412,.061),k=.023)
    for i in [-1,1]:
        o(.288+.069*i,-.14,1.241,.083,.038,.063,.015)
    l((.16,-.077,1.284,.065),(.061,-.126,1.137,.043),
      (-.037,-.254,.963,.038),(-.06,-.302,.9,.027),k=.019)
    l((.442,-.035,1.289,.067),(.513,-.056,1.111,.046),
      (.531,-.08,1.044,.043),(.551,-.172,.91,.029),k=.023)
    for x,y in [(-.082,-.32),(.581,-.204)]:
        o(x,y,.89,.053,.052,.024,.012)
        for j in range(5):
            t=(j-2)*.019
            lock(f,SHINE if x>0 else BODY,(x+t*.69,y-.001,.896,.011),
                 (x+t,y-.042,.892,.012),(x+t*1.44,y-.091+abs(t),.875,.008),
                 (x+t*1.4,y-.099+abs(t),.867,.005))
    for i in [-1,1]:
        x=.155+i*.064
        y=-.344-i*.019
        z=1.123-i*.007
        l((x+.164,.012,.959,.095),(x+.099,-.143,1.021,.084),
          (x,y,z,.085),k=.036)
        l((x,y,z,.065),(x-.012,-.464,.954,.05),
          (x-.061-i*.014,-.603,.659,.033),k=.017)
        a=x-.067-i*.014
        o(a,-.619,.626,.041,.066,.051,.012)
        o(a,-.676,.605,.046,.073,.033,.01)
        for j in range(5):
            t=(j-2)*.015
            o(a+t,-.723+abs(t)*.47,.599,.012,.032,.022,.004)
            f.sphere(SHINE,a+t,-.748+abs(t)*.47,.608,.007,.013,.008,n=6)
        # Goat fleece folds over each shin.
        for j in range(12):
            a=j*tau/12
            u,v=cos(a),sin(a)
            d=.027*sin(j*7.3)
            lock(f,FUR if j%3 else AGE,
                (x+.028*u+d*.3,y+.03*v,z+.075,.008),
                (x+.073*u,y+.069*v,z+.037+d*.3,.022+d*.11),
                (x+.084*u+.39*d,y+.081*v-.013,z-.019,.017),
                (x+.063*u-.27*d,y+.068*v-.05,z-.08+d,.012),
                (x+.069*u-.019,y+.067*v-.068,z-.123+d,.002))
        for j in range(6):
            t=j/6
            a=.241-.068*t
            b=.104+.269*t
            lock(f,FUR,(x+a-.022,-b+.081,1.052+.129*t,.006),
                (x+a+.009,-b+.073,1.009+.128*t,.022),
                (x+a-.018,-b+.05,.923+.134*t,.014),
                (x+a-.047,-b+.03,.868+.142*t,.002))
    s.finish(f,AGE,.00125)
    head(f.wall(.235,-.139,1.461,-.88))


def head(f):
    # Separate fine surface for the profile, socket, cheeks and lower lip.
    s=Casting((-.174,-.195,-.183,.174,.201,.207),.008)
    o=s.oval
    o(0,.015,.017,.099,.1,.119,.022)
    o(0,-.043,-.002,.087,.074,.1,.02)
    o(0,-.074,-.063,.061,.048,.062,.017)
    o(0,-.094,-.104,.038,.03,.027,.011)
    for i in (-1,1):
        o(i*.046,-.083,-.018,.033,.033,.035,.01)
        o(i*.038,-.106,.015,.035,.018,.017,.011)
        o(i*.039,-.114,-.005,.029,.019,.016,.005,cut=True)
        o(i*.041,-.102,-.004,.017,.009,.008,.004)
        f.sphere(OX,i*.04,-.11,-.004,.007,.004,.006)
        o(i*.093,-.012,-.013,.019,.032,.035,.007)
    s.line((0,-.108,.015,.014),(0,-.133,-.036,.017),k=.011)
    o(0,-.12,-.043,.021,.017,.011,.008)
    o(0,-.121,-.065,.027,.01,.008,.006)
    o(0,-.121,-.077,.024,.009,.007,.006)
    s.finish(f,AGE,.00031)
    f.r(DARK,(-.021,-.127,-.071),(.021,-.127,-.071),.002)
    f.sphere(BODY,0,.026,.068,.122,.125,.106,n=15)
    for j in range(23):
        a=j*tau/23
        u,v=cos(a),sin(a)
        fringe=max(0,-v)**3
        d=.023*sin(j*9.1)
        lock(f,FUR if j%3 else BODY,
             (0,.014,.163,.018),(.071*u,.022+.069*v,.144,.025),
             (.112*u+d*.47,.024+.12*v,.088+d,.027),(.111*u-.059*fringe-d*.59,.016+.14*v,
             -.035+.084*fringe,.018),(.125*u-.088*fringe+.34*d,.024+.13*v,-.129+.164*fringe+d,.003))
    for j in range(8):
        t=j/8
        lock(f,FUR if j%2 else BODY,
             (.055+.035*t,-.007,.151,.006),
             (.041-.071*t,-.074,.13-.019*t,.016),
             (.011-.063*t,-.112,.101-.02*t,.012),
             (-.023-.056*t,-.125+.025*t,.063+.001*t,.009),
             (-.057-.042*t,-.122+.036*t,.049+.02*t,.002))
    for i in [-1,1]:
        lock(f,BODY,(i*.052,.001,.14,.019),(i*.066,-.014,.164,.013),
             (i*.083,-.025,.172,.005),(i*.087,-.044,.164,.002))


def stratify(f,m,stations,rng,n=28,collide=False,noise=.013):
    """Oblique broken beds. The negative space under the lip is open."""
    rings=[]
    for h,l,r,front,rear,tilt in stations:
        row=[]
        for j in range(n):
            a=tau*j/n
            def power(t):
                return t*abs(t)**(-.32) if abs(t)>1.e-6 else 0.
            u,v=power(cos(a)),power(sin(a))
            ripple=sin(a*7+h*5)*.013 + sin(a*3-h*3)*.017
            x=(l+r)/2+(r-l)*u/2+ripple+rng.uniform(-noise,noise)
            y=(front+rear)/2+(rear-front)*v/2+.52*ripple+rng.uniform(-noise,noise)
            z=h+x*tilt+sin(4*a+8*h)*noise*.7+rng.uniform(-noise,noise)
            row.append(f.p(x,y,z))
        rings.append(row)
    if m in (OX,CLIFF):
        # Interpolate along each seam, splitting successive chips in the
        # direction of the slate. The underside bends away from the face.
        A=np.array(rings)
        B=(A+np.roll(A,-1,axis=1))*.5
        B+=np.random.default_rng(272).uniform(-.012,.012,size=B.shape)
        A=np.stack([A,B],axis=2).reshape(len(A),-1,3)
        B=A[:-1]*.62+A[1:]*.38
        pts=np.concatenate([np.stack([A[:-1],B],axis=1).reshape(-1,n*2,3),A[-1:]])
        x,y,z=(pts-[f.x,f.y,f.z]).transpose(2,0,1)
        u=x*f.c+y*f.s
        v=-x*f.s+y*f.c
        e=np.minimum(1,np.maximum(0,(.24-v)*3))
        # Preserve the flat bearing surfaces at the basin and seat.
        e[0,:]=e[-1,:]=0
        if m==OX:e*=np.minimum(1,np.maximum(0,(.823-z)*11))
        k=np.sin(12*u+6*z+11*v)
        phase=(z+.19*u)*57+np.sin(11*u)+.5*k
        relief=e*(.021*np.sin(phase)+.011*k+.009*np.sin(phase*2.07))
        pts[:,:,0]+=f.s*relief
        pts[:,:,1]-=f.c*relief
        pts[:,:,2]+=e*(.011*np.sin(6*u+5*z)+.004*np.cos(18*u))
        rings=pts
    elif m in (STONE,RIFT,SHADE):
        # Foliated, weathered edges instead of a lathed plinth.
        A=np.array(rings)
        k=.011 if n<15 else .018
        B=(A+np.roll(A,-1,axis=1))*.5
        B+=np.random.default_rng(372+n).uniform(-k,k,size=B.shape)
        rings=np.stack([A,B],axis=2).reshape(len(A),-1,3)
    geom._rings(m,rings,collide)


def rockwork(f,rng):
    # The base is naturally split Manhattan stone. Above it the false
    # strata continue up in a hollow bronze casting, not a second boulder.
    stratify(f,STONE,[(-.69,-1.02,1.25,-.97,.78,-.028),(-.33,-1.09,1.42,-1.1,.85,-.026),
        (-.237,-1.03,1.31,-1.055,.8,-.034),(-.195,-1.09,1.37,-1.12,.79,-.037),
        (-.128,-1.06,1.38,-1.12,.81,-.026),(-.105,-1.06,1.27,-1.035,.76,-.03)],
        rng,16,True,.024)
    stratify(f,RIFT,[(-.165,-.987,1.26,-.835,.75,.043),(-.064,-.99,1.183,-.953,.721,.024),
        (-.02,-.945,1.139,-.879,.731,.02),(.028,-.914,1.106,-.793,.685,.018)],
        rng,18,True,.018)
    stratify(f,OX,[
        (-.031,-.685,1.015,-.707,.57,.026),(.035,-.666,1.023,-.712,.568,.015),
        (.113,-.712,.986,-.72,.569,-.03),(.227,-.661,.898,-.637,.545,-.041),
        (.289,-.609,.899,-.709,.56,-.14),(.326,-.602,.915,-.679,.557,-.14),
        (.41,-.556,.861,-.602,.581,-.167),(.51,-.537,.859,-.644,.608,-.174),
        (.573,-.511,.871,-.655,.579,-.142),(.625,-.507,.827,-.532,.568,-.148),
        (.695,-.458,.787,-.51,.527,-.115),(.764,-.455,.845,-.521,.523,-.099),
        (.83,-.414,.87,-.483,.545,-.039),(.862,-.419,.828,-.45,.551,-.006),
        (.871,-.368,.773,-.399,.536,-.002)],rng,32,True,.009)
    # Facets and lips catch the light. The rear wall reaches up and out
    # over the seated figure, with the widest projection on the left.
    stratify(f,CLIFF,[
        (.787,-.417,.785,-.219,.541,-.03),(.943,-.409,.74,-.131,.55,-.089),
        (1.037,-.405,.726,-.072,.526,-.089),(1.15,-.399,.716,.018,.523,-.136),
        (1.255,-.492,.692,.064,.561,-.176),(1.331,-.589,.658,.036,.533,-.19),
        (1.409,-.731,.698,.022,.547,-.198),(1.49,-.833,.683,-.022,.536,-.198),
        (1.556,-.884,.711,-.069,.492,-.18),(1.622,-.938,.77,-.091,.541,-.191),
        (1.704,-.974,.806,-.185,.529,-.161),(1.765,-.998,.798,-.298,.511,-.153),
        (1.81,-1.011,.796,-.375,.519,-.146),(1.864,-1.056,.874,-.498,.531,-.134),
        (1.903,-1.022,.827,-.452,.529,-.145),(1.945,-1.042,.817,-.468,.504,-.156),
        (1.962,-.991,.78,-.428,.482,-.155)],rng,32,False,.013)
    # A sloping lip beneath the exposed toes, and a rough shelf for the pipes.
    stratify(f,OX,[(.474,-.24,.324,-.58,-.398,-.032),
        (.545,-.187,.235,-.708,-.429,-.058),(.575,-.147,.215,-.681,-.472,-.037)],
        rng,12,False,.006)
    stratify(f,OX,[(.792,-.271,.045,-.414,-.223,-.012),
        (.854,-.267,.025,-.496,-.25,-.01),(.871,-.249,-.023,-.461,-.226,-.01)],
        rng,12,False,.004)


def fittings(f):
    # Stopped ends, individual dark bores, and two binding strips.
    for i in range(8):
        x=-.214+i*.025
        f.r(FUR,(x,-.469,.889),(x+.042,-.349+i*.015,.889),.0122)
        f.r(DARK,(x,-.472,.889),(x+.003,-.464,.889),.0074)
    for j in range(2):
        y=-.427+.043*j
        f.r(SHINE,(-.215+.014*j,y,.897),(-.029+.012*j,y,.897),.008)
    # Basin is dished. The bright rim and polished stub project out from
    # the flank. No water jet is inferred from the historic photographs.
    n=24
    prev=None
    for x,y,z,a,b,m in [
        (.774,-.25,.72,.091,.085,BODY),(.819,-.314,.788,.168,.152,BODY),
        (.821,-.343,.835,.217,.163,AGE),(.822,-.347,.847,.216,.162,SHINE),
        (.822,-.347,.856,.2,.15,BRASS),(.822,-.347,.84,.191,.141,BODY),
        (.829,-.35,.802,.134,.101,DARK),(.83,-.352,.789,.045,.038,DARK)]:
        row=[]
        for j in range(n):
            v=tau*j/n
            row.append((x+a*cos(v),y+b*sin(v),z+.003*sin(3*v)))
        if prev:
            for k in range(n):
                f.q(m,prev[k-1],prev[k],row[k],row[k-1])
        prev=row
    f.cylinder(DARK,.83,-.352,.782,.054,.054,.01)
    f.cylinder(BRASS,.799,-.217,.819,.033,.023,.105,n=12)
    f.sphere(BRASS,.799,-.217,.923,.026,n=8)
    f.r(BRASS,(.799,-.217,.92),(.818,-.28,.933),.017)
    f.r(DARK,(.818,-.28,.933),(.819,-.283,.934),.012)
    # Folded leaves sweep from the seat down the side of the bowl.
    for j in range(7):
        t=j*.012
        lock(f,AGE,(.672,-.14,.901,.004),(.697+t,-.239,.892,.016),
             (.739+t+.012*sin(j*3),-.335,.877,.012),(.748+t+.016*cos(j*3),-.397+.012*sin(j),.841,.003))
    lock(f,SHINE,(.303,-.409,.845,.003),(.431,-.393,.853,.009),
         (.57,-.379,.845,.012),(.675,-.359,.853,.004))


def pave(coords,material=COAL):
    # Clip each paving patch against the terrain's two actual triangles.
    # This preserves the grade at diagonal seams and under the existing
    # park seats. Nothing here participates in walking collisions.
    from shapely.geometry import Polygon
    from math import floor,ceil
    shape=Polygon(coords)
    a,b,c,d=shape.bounds
    for x in range(floor(a),ceil(c)):
        for y in range(floor(b),ceil(d)):
            for tri in [[(x,y),(x+1,y),(x,y+1)],[(x+1,y),(x+1,y+1),(x,y+1)]]:
                sub=shape.intersection(Polygon(tri))
                if sub.area<.0001:continue
                if sub.exterior.is_ccw:pts=list(sub.exterior.coords)[:-1]
                else:pts=list(sub.exterior.coords)[-2::-1]
                verts=[(u,v,grade(u,v)+.019) for u,v in pts]
                geom.emit(material,verts,[j for i in range(1,len(pts)-1) for j in (0,i,i+1)])


def curb(a,b,w,h,m=BORDER):
    from math import hypot,atan2
    x,y=a
    dx,dy=b[0]-x,b[1]-y
    a=Frame(x,y,grade(x,y),atan2(dy,dx))
    r=hypot(dx,dy)
    # Cut a narrow dressed top face into the irregular pitched sides.
    dz=grade(*b)-a.z
    rings=[]
    for z,u in [(-.11,w/2),(h-.018,w/2),(h,w/2-.014)]:
        rings.append([a.p(.003,-u,z),a.p(r-.003,-u,z+dz),
                      a.p(r-.003,u,z+dz),a.p(.003,u,z)])
    geom._rings(m,rings,False)


def shrub(x,y,rx,ry,h,rng):
    z=grade(x,y)-.052
    n=10
    rings=[]
    for d,r in [(0,.37),(.39,.89),(.82,1),(.97,.62)]:
        rings.append([(x+rx*r*cos(j*tau/n)*rng.uniform(.82,1.12),
                       y+ry*r*sin(j*tau/n)*rng.uniform(.79,1.13),
                       z+h*d*rng.uniform(.92,1.03)) for j in range(n)])
    geom._rings(LEAVES[0],rings,False)
    # Darken the understorey beneath the lighter summer tips.
    for i in range(6):
        a=i*tau/6
        geom.ball(LEAVES[i%2],x+.66*rx*cos(a),y+.66*ry*sin(a),
                  z+.66*h,.4*rx,.38*ry,.39*h,n=6)
    # Low, layered privet. Folded leaves break up the silhouette.
    for j in range(round(156*rx*ry*(1+h))):
        a=rng.random()*tau
        dz=rng.uniform(.23,1.045)
        d=min(.984,dz*1.7+.15)*rng.uniform(.9,1.03)
        if dz>.9:d*=rng.random()**.44
        u=x+rx*d*cos(a)
        v=y+ry*d*sin(a)
        k=z+h*dz
        m=rng.choices(LEAVES,(.38,.42,.2) if dz>.69 else (.68,.29,.03))[0]
        for t in [-1,0,1]:
            b=a+t*1.31
            c,s=cos(b),sin(b)
            r=rng.uniform(.073,.112)
            p=(u+r*c,v+r*s,k+r*rng.uniform(-.78,.87))
            w=.39*r
            geom.emit(m,[(u,v,k),(u+r*.43*c+w*s,v+r*.43*s-w*c,p[2]+r*.17),
                         p,(u+r*.43*c-w*s,v+r*.43*s+w*c,p[2]+r*.14)],(0,1,2,0,2,3))


def setting(rng):
    geom.group('Morningside Park • Seligman landing')
    # A compact fan-shaped apron, against the main walk rather than over it.
    pave([(443.69,-159.38),(445.1,-159.92),(448.66,-159.55),
          (445.95,-155.45),(443.98,-155.95)])
    curb((444.08,-155.92),(445.94,-155.44),.148,.09,RIFT)
    curb((445.95,-155.45),(448.66,-159.55),.114,.024,COAL)
    # The angled brick border dies into a low, rounded retaining course.
    for a,b in [((445.08,-159.99),(446.39,-159.86)),
                ((446.39,-159.86),(448.68,-159.65))]:
        n=round((b[0]-a[0])/.23)
        def p(i):return tuple(s+(t-s)*i/n for s,t in zip(a,b))
        for i in range(n):curb(p(i),p(i+1),.13,.069)
    arc=[(443.2,-159.8),(444.09,-159.96),(444.88,-160.14),
         (445.16,-160.3),(445.31,-160.56),(445.36,-161.27),
         (445.26,-161.92),(445.09,-162.27)]
    for a,b in zip(arc,arc[1:]):curb(a,b,.191,.16)
    for x,y,r,v,h in [
        (444.71,-160.49,.636,.616,1.02),(444.79,-161.38,.708,.749,.962),
        (444.07,-160.31,.568,.516,.925),(443.37,-160.37,.628,.583,.847),
        (443.26,-161.11,.569,.582,.638),(443.96,-161.54,.757,.784,.721),
        (444.37,-162.33,.726,.617,.617),(445.12,-162.36,.456,.536,.566),
        (443.03,-158.05,.524,.39,.412),(442.68,-157.34,.47,.465,.317),
        (442.08,-156.17,.718,.471,.339),(441.28,-155.99,.66,.464,.46),
        (440.65,-156.58,.679,.512,.418)]:
        shrub(x,y,r,v,h,rng)
    for x,y,u,v,h,a in [
        (443.37,-157.15,.57,.52,.53,.38),(443.1,-156.25,.485,.555,.361,.7),
        (442.56,-156.79,.513,.44,.42,.9),(442.57,-155.74,.409,.378,.164,1.15),
        (441.65,-156.32,.87,.451,.486,.55),(441.62,-157.64,.843,.525,.466,.208),
        (441.73,-159.33,1.2,.92,.64,.68),(442.12,-159.65,.67,.72,.361,.25),
        (443.43,-159.3,.483,.314,.267,.42),(443.49,-155.8,.345,.256,.164,.45)]:
        f=Frame(x,y,grade(x,y),a)
        stations=[]
        for z,r in [(-.81,.91),(.05,.989),(.33,.82),(.489,.87),(.74,.68),(.89,.38)]:
            stations.append((z*h,-u*r,u*r,-v*r,v*r,.09))
        stratify(f,rng.choice([STONE,RIFT,SHADE]),stations,rng,9,h>.39,.031)
    # The two timber benches already live in the terrain.bin object
    # inventory. Fit their backing curb to the break in the hillside.
    for x,y,a in [(457.524,-156.958,2.51),(461.336,-158.087,2.492)]:
        f=Frame(x,y,0,a)
        p=lambda u,v:f.p(u,v,0)[:2]
        pave([p(-1.44,-.54),p(1.44,-.54),p(1.44,1.32),p(-1.44,1.32)])
        for i in range(3):
            u=-1.44+.96*i
            curb(p(u,-.59),p(u+.96,-.59),.138,.103,RIFT)


def refine(scene):
    palette={BODY:'474e46',AGE:'616651',FUR:'545b50',OX:'52655a',
        DARK:'222725',SHINE:'8f7852',BRASS:'aa8953',CLIFF:'4d564e',
        STONE:'736e68',RIFT:'918a7d',SHADE:'635c52',
        COAL:'807c73',BORDER:'9f715b',LEAVES[0]:'384924',
        LEAVES[1]:'526526',LEAVES[2]:'788b38'}
    scene['materials'].update({k:list(bytes.fromhex(v)) for k,v in palette.items()})
    f=Frame(X,Y,grade(X,Y)+.122,ANGLE)
    rng=Random(1914)
    with _capture() as parts:
        geom.group('Morningside Park • Bear and Faun')
        rockwork(f,rng)
        fittings(f)
        bear(f)
        faun(f)
        setting(rng)
    for (_,m,_),mesh in parts.items():
        _weld(mesh,sharp=m in (STONE,RIFT,SHADE,OX,CLIFF,BORDER))
        scene['meshes'].append(mesh)
