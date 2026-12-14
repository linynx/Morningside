"""Enclave at the Cathedral • paved approach to the north transept.

V34 replaces the transverse landing, stair, side cheeks and top platform.
Façade, landscaping and private doors are carried over unchanged. Pair with
enc_grade34.grade on both terrain and ravine assets before loading park_height29.
"""
from math import pi, cos, sin, ceil, floor
from itertools import pairwise
from random import Random

from geom import group, box, quad, rod, cone
from stonework import _capture, _weld
from park_height29 import ground
from enc_grade34 import apron
from enclave32 import (
    _mass, _entrance, _landscape, PALETTE, STAIR, MID,
    CARBON, SILVER, CAST, RETURN, SHALE, SHADOW,
)

# 2017 returns resolve 0.344 m rise per metre travelled, with a top at
# roughly +0.22 m. Individual risers are a plausible subdivision. Looking
# south, the lower courses disappear beneath the sloping paving on the right.
RUN,RISE,COUNT=.433,.149,19
TOP=.222
END=-272.855
L,R=STAIR
NICKEL='Transept brushed Metal'
GROUT='Transept sealant'
LIP='Transept salt edge'
ASH='Transept ash'
TONE={NICKEL:'939a9c',GROUT:'626363',LIP:'a5a49d',ASH:'8e8f8c'}


def _riser(i):
    """South to north. Snap adjacent edges once at millimetre precision."""
    return round(END+i*RUN,3),round(TOP-i*RISE,3)


def _first(x):
    return min(COUNT-1,max(0,int(floor((TOP-apron(x)) / RISE))))


def _shoulder(x,y):
    # Rejoin the street a full metre before the terrain recess. Use the
    # unmodified cross-section on y=-262 as the toe of this short fan.
    if y>=-262:return ground(x,y)+.024
    if y<=-264:return apron(x)
    return apron(x)*((-262-y)*.5)+(ground(x,-262)+.024)*((y+264)*.5)


def _terrace(y):
    return TOP+min(.039,max(0.,(END-y)*.007))


def _pavers(a,b,ys,level,n):
    # The darker reveals are part of the pavement. Horizontal faces and
    # contact triangles share one tessellation, including the slab edges.
    def slab(x,y,dz=0):
        return x,y,level(x,y)+dz
    xs=[round(a+(b-a)*i/n,3) for i in range(n+1)]
    for x0,x1 in pairwise(xs):
        for y0,y1 in pairwise(ys):
            quad('Sidewalk',slab(x0,y0),slab(x1,y0),slab(x1,y1),slab(x0,y1),True)
            for pts in (((x0,y0),(x1,y0),(x1,y0+.011),(x0,y0+.011)),
                        ((x0,y0+.011),(x0+.011,y0+.011),(x0+.011,y1),(x0,y1))):
                quad(SHALE,*(slab(x,y,.003) for x,y in pts))


def _slabs():
    # The gently falling toe extends below the early treads, so clipping
    # follows z(x) continuously instead of a row of discrete lane heights.
    start=-268.125
    _pavers(L-.16,R+.16,[start,-267.124,-266.079,-265.045,-264,-263,-262,-261],_shoulder,20)
    # Continue the two existing light pavement strips across the mouth.
    # Use the training returns’ median offset of about 23 mm.
    # Trim the edge by 5 mm either side to avoid z-fighting with side strips.
    _pavers(257.415,278.365,[-261.,-259.48,-257.96],
            lambda x,y:ground(x,y)+.024,20)
    # Small transverse drainage slots follow the real crossfall.
    def plate(m,a,b,c,d,t):
        quad(m,*((x,y,apron(x)+t) for x,y in ((a,c),(b,c),(b,d),(a,d))))
    for i in range(14):
        a=L+.089+i*1.469
        b=a+1.451
        plate(ASH,a,b,-264.504,-264.371,.005)
        plate(NICKEL,a,b,-264.51,-264.501,.007)
        plate(NICKEL,a,b,-264.374,-264.365,.007)
        for k in range(18):
            u=a+.034+k*.08
            plate(SHADOW,u,u+.041,-264.474,-264.401,.009)
    # The upper terrace pitches slightly toward the top riser. Its two
    # wings return to existing stone gardens flanking the cathedral.
    _pavers(L,R,[-278.03,-276.678,-275.456,-274.18,END-.021],lambda x,y:_terrace(y),16)
    for side in (-1,1):
        a,b=(250.26,L) if side==-1 else (R,285.73)
        _pavers(a,b,[-278.03,-276.678,-275.456,-274.18,END],
                lambda x,y:max(_terrace(y)-.003,ground(x,y)+.011),6)
        quad('Granite',(a,END,.222),(b,END,.222),(b,END,-.568),(a,END,-.568))
    # The lower portions of end courses pass under the street surface.
    # Closing the exposed structural sides prevents a see-through staircase
    # in the 113th Street view.
    for x in (L-.16,R+.16):
        for u,v in pairwise([start,-267.124,-266.079,-265.045,-264,-263,-262,-261]):
            quad('Granite',(x,u,_shoulder(x,u)),(x,v,_shoulder(x,v)),
                 (x,v,_shoulder(x,v)-.42),(x,u,_shoulder(x,u)-.42))


def _flight():
    rng=Random(3421)
    for i in range(COUNT):
        y,z=_riser(i)
        # The last slab meets the high landing at END.
        a= END-.021 if i==0 else _riser(i-1)[0]
        box('CutStone',MID,(a+y)/2,z-.293,R-L,y-a,.586,collision=True)
        # Bevelled front of each stone and the recessed dark band beneath it.
        edge=[(0,.001,LIP),(.009,-.008,CAST),(.009,-.031,LIP),
              (.003,-.039,ASH),(.003,-.055,GROUT),(.001,-.058,None)]
        for (p,t,m),(q,u,_) in pairwise(edge):
            quad(m,(L,y+p,z+t),(R,y+p,z+t),(R,y+q,z+u),(L,y+q,z+u))
        if not i:continue
        # Stagger the transverse joints by half a slab. The direction of
        # seams does not change across the two sides of the rail.
        phase=(i%2)*.667
        for j in range(-8,9):
            x=MID+j*1.334+phase
            if x<=L or x>=R:continue
            w=rng.uniform(.003,.006)
            quad(GROUT,(x-w,a+.003,z+.002),(x+w,a+.003,z+.002),
                 (x+w,y+.001,z+.002),(x-w,y+.001,z+.002))
            quad(SHALE,(x-w,y+.011,z),(x+w,y+.011,z),
                 (x+w,y+.011,z-.144),(x-w,y+.011,z-.144))
        for o in (.043,.056):
            quad(ASH,(L,y-o,z+.003),(R,y-o,z+.003),(R,y-o+.006,z+.003),(L,y-o+.006,z+.003))


def _cheek(x,s):
    # Cut the cheek walls off independently where they join the sidewalk.
    i=_first(x)
    y0,z0=_riser(i)
    a,b=sorted((x+s*.084,x-s*.181))
    def h(y): return TOP+.207+(END-y)*RISE/RUN
    for u in (a,b):
        quad('Granite',(u,y0,h(y0)-.812),(u,END,h(END)-.812),
             (u,END,h(END)),(u,y0,h(y0)),True)
    quad('Granite',(a,y0,h(y0)),(a,END,h(END)),(b,END,h(END)),(b,y0,h(y0)),True)
    box('Granite',(a+b)/2,y0+.03,h(y0)-.365,b-a,.063,.732,collision=True)
    # Short lengths of bevelled coping and individual darker end joints.
    n=int(ceil((y0-END)/1.44))
    for k in range(n):
        p=END+(y0-END)*k/n+.005;q=END+(y0-END)*(k+1)/n-.005
        def profile(y):
            z=h(y)
            return [(a-.014,y,z-.034),(a-.014,y,z+.024),(a,y,z+.037),
                    (b,y,z+.037),(b+.014,y,z+.024),(b+.014,y,z-.034)]
        u=profile(p);v=profile(q)
        for j,m in enumerate((RETURN,LIP,CAST,LIP,RETURN)):
            quad(m,u[j],u[j+1],v[j+1],v[j])
        for e in (u,v):quad(CAST,e[0],e[1],e[4],e[5])
    # Carry a low curb through until the wings step outward.
    box('Granite',(a+b)/2,END-.214,TOP+.016,b-a,.431,.391,collision=True)
    box(CAST,(a+b)/2,END-.214,TOP+.219,b-a+.022,.433,.045)


def _rail(x):
    i=_first(x)
    y0,z0=_riser(i)
    z1=TOP+1.005
    z2=z0+1.005
    def tube(a,b,hit=False):
        rod(NICKEL,(x,*a),(x,*b),.028,10,hit)
    # A smooth grip over a dark web. Each base sits on its own tread.
    tube((END,z1),(y0,z2),True)
    rod(CARBON,(x,END,z1-.041),(x,y0,z2-.041),.016,6)
    steps=[0,*range(2,i,3),i]
    if i-steps[-2]<2:del steps[-2]
    for j in steps:
        y,z=_riser(j)
        t= y-.178 if j else y-.106
        h=(TOP if not j else z+RISE*.178/RUN)+1.
        cone(CARBON,x,t,z-.006,.023,.023,h-z,9,True)
        cone(NICKEL,x,t,z+.012,.083,.063,.028,12)
        cone(CARBON,x,t,z+.014,.044,.037,.098,8)
        cone(SILVER,x,t,h-.088,.033,.032,.027,10)
        for s in (-1,1):cone(SHALE,x+s*.058,t,z+.034,.006,.006,.009,6)
    # Round the two horizontal returns and tuck them back to the uprights.
    for y,z,d in ((y0,z2,1),(END,z1,-1)):
        pts=[(y,z)]
        for a in range(7):
            pts.append((y+(.312+.089*sin(pi*a/6))*d,z-.089+.089*cos(pi*a/6)))
        pts.append((y-(.178 if d>0 else .106),z-.178))
        for p,q in pairwise(pts):tube(p,q)


def _grand_stair():
    group('Enclave • Transept steps')
    _slabs()
    _flight()
    _cheek(L,-1)
    _cheek(R,1)
    for x in (L+.418,MID-.517,MID+.517,R-.418):_rail(x)


def refine(scene):
    scene['materials'].update({k:list(bytes.fromhex(c)) for k,c in {**PALETTE,**TONE}.items()})
    with _capture() as parts:
        for which in range(2):_mass(which)
        _entrance()
        _grand_stair()
        _landscape()
    for mesh in parts.values():_weld(mesh,sharp=True)
    scene['meshes'].extend(parts.values())
    return scene
