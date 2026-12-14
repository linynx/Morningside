"""Uris Hall, south steps and Gluck addition. Local units are metres.

Use after uppercity, which provides two setbacks, structural supports, slabs,
roof and service banks. No change to the legacy interior datum or level labels.
Measurements, reference views and residuals in output/uris-north/README.md.
"""
from math import pi, sin, cos, tau
from random import Random
from shapely.geometry import Polygon
from architecture import front
from geom import group, box, quad, poly, rod
from field import remove
from landmarks import Frame, STONE, SHADE, LIGHT, ASH, PATINA, DARK, GLASS, PEARL, _text
from stonework import _capture

NAME = 'Uris Hall'
BASE = 7.22
W = 24.33
GLAZING = 'Ur verdigris'
TRIM = 'Ur pale Steel'
RECESS = 'Ur recess'
PLINTH = 'Ur base'
MATS = {GLAZING:'66978d',TRIM:'bac1c0',RECESS:'5c5b57',PLINTH:'747875',
        'Ur leaves':'284427','Ur tips':'557037','Ur olives':'38592e'}


def opening(f,x,z,w,h,glass):
    # Reference quads paired for the runtime aperture cutter. Leave alone the
    # original 0.32 m structural wall behind them and the reversed return face.
    f.panel('Ink',x,-.175,z,w+.135,h+.135)
    f.panel(glass,x,-.185,z,w,h)


def surround(f,x,z,w,h,depth,side=SHADE,d=.177):
    # Deep, open-ended jambs. Do not put a back on the window.
    a,b=x-w*.5,x+w*.5
    u,v=z-h*.5,z+h*.5
    f.q(side,(a,-depth,u),(a,-d,u),(a,-d,v),(a,-depth,v))
    f.q(side,(b,-d,u),(b,-depth,u),(b,-depth,v),(b,-d,v))
    f.q(SHADE,(a,-d,v),(b,-d,v),(b,-depth,v),(a,-depth,v))
    if u>BASE+.06:
        f.q(STONE,(a,-depth,u),(b,-depth,u),(b,-d,u),(a,-d,u))


def curtain(f):
    # 14 bays between the two solid corner piers, two lights per bay.
    pitch=2.887
    half=7*pitch
    rnd=Random(1964)
    for s in (-1,1):
        f.b(STONE,s*(half+2.350),-.61,32.45,4.594,.97,25.12)
        for i in range(1,6):
            f.panel(SHADE,s*(half+2.350),-1.11,19.8+i*4.1,4.58,.019)
        for i in range(3):
            f.panel(SHADE,s*(half+.944+i*1.35),-1.11,32.41,.021,25.07)
        # Return the cladding at the corner into the first vertical joint.
        f.b(STONE,s*24.946,-.538,32.42,.333,1.185,25.12)
    for n in range(-7,8):
        x=n*pitch
        f.b(STONE,x,-.646,32.35,.518,.993,25.08)
        f.b(LIGHT,x,-1.171,32.35,.499,.083,25.08)
        for j in range(1,6):
            f.b(SHADE,x,-.734,20.12+3.81*j,.533,.688,.031)
        if n==7:continue
        x+=pitch*.5
        for i in range(4):
            lo=20.62+i*3.68
            opening(f,x,lo+1.09,2.358,2.18,rnd.choice(('Glass0','Glass1','Glass2','Glass3')))
            f.b(TRIM,x,-.293,lo+1.08,.108,.198,2.356)
            f.b(TRIM,x,-.295,lo+2.19,2.401,.183,.119)
            f.b(TRIM,x,-.295,lo-.013,2.401,.183,.115)
            if rnd.random()<.48:f.panel(TRIM,x+.568,-.211,lo+1.497,1.081,.078)
            for u in (-.6,.6):
                f.b('Steel',x+u,-.222,lo+2.928,1.142,.144,1.37)
                f.panel('Metal',x+u,-.298,lo+2.928,1.023,1.248)
            f.b(TRIM,x,-.347,lo+2.928,.088,.083,1.442)
        # White perforated screen with a dark backing and a projecting lip.
        f.b('Metal',x,-.277,40.04,2.422,.245,9.354)
        for i in range(-3,4):
            f.b(TRIM,x+i*.356,-.531,40.04,.091 if i else .146,.206,9.365)
        for j in range(23):
            f.b(TRIM,x,-.506,35.42+j*.398,2.41,.177,.086)
    for z,h,w,d,m in [(44.568,.41,49.81,.91,SHADE),(44.872,.267,49.91,1.332,STONE),
                       (45.039,.098,50.293,1.423,'Metal')]:
        f.b(m,0,-d*.43,z,w,d,h)


def portal(f):
    # Four glazed leaves and top lights. The two previously simulated
    # generic leaves are inside the old slab, behind this exterior transom.
    f.b('Metal',0,-.202,8.984,4.312,.046,3.526)
    for i in range(-2,2):
        x=(i+.5)*1.056
        f.panel(GLASS,x,-.252,8.57,.962,2.399)
        f.panel('Glass1',x,-.252,10.279,.966,.778)
        for s in (-1,1):
            f.b(TRIM,x+s*.472,-.276,8.532,.052,.12,2.595)
        f.b(TRIM,x,-.301,7.317,1.028,.087,.15)
        f.b(TRIM,x,-.318,8.323,1.029,.101,.069)
        u=x+(.334 if i%2==0 else -.334)
        f.r(TRIM,(u,-.451,8.014),(u,-.451,8.737),.022,10)
        for z in [8.023,8.729]:f.r(TRIM,(u,-.451,z),(u,-.299,z),.022,9)
    for i in range(-2,3):f.b(TRIM,i*1.056,-.304,10.29,.066,.093,.871)
    f.b(TRIM,0,-.332,9.845,4.31,.14,.118)
    surround(f,0,8.974,4.364,3.508,.977)
    _text(f,'URIS HALL',0,-1.014,11.342,3.798,.326,DARK,78)
    f.b(ASH,0,-.832,12.384,4.412,.653,.169)
    f.b(GLASS,0,-.943,16.193,4.326,.271,7.531)
    for i in range(-5,6):
        f.b(GLAZING,i*.425,-1.155,16.195,.072,.222,7.582)
        f.b(TRIM,i*.425,-1.268,16.195,.027,.018,7.573)
    for z in [12.51,14.228,14.452,16.119,18.337,18.54,19.915]:
        f.b(GLAZING,0,-1.181,z,4.326,.204,.083)
    for s in (-1,1):
        for z in (14.452,18.337):f.b(GLAZING,s*3.086,-.998,z,1.894,.076,.094)
        f.b('Steel',s*2.616,-1.013,8.661,.214,.074,.351)
        f.b(PEARL,s*2.616,-1.068,8.737,.147,.056,.09)


def urn(f,x,rnd):
    # Tapered pots stand in the recessed bays. Model the foliage as clusters
    # around a tapered asymmetric core to cast a non-cylindrical shadow.
    y=-1.03
    for z,r,q,h,m in [(0,.28,.25,.066,ASH),(.065,.242,.427,.586,LIGHT),
                      (.654,.416,.439,.078,SHADE),(.727,.459,.435,.07,LIGHT),
                      (.798,.43,.433,.022,'Plant soil')]:
        f.cylinder(m,x,y,BASE+z,r,q,h,16)
    f.cylinder('Ur leaves',x,y,BASE+.82,.429,.092,1.569,19)
    for i in range(55):
        t=i/55
        a=i*2.399
        r=(.421-.337*t)*rnd.uniform(.78,1)
        f.sphere(rnd.choice(['Ur olives','Ur leaves','Ur tips']),x+r*cos(a),y+r*sin(a),
                 BASE+.914+1.455*t,.141-.056*t,.135-.072*t,.213-.086*t,n=5)
        for k in range(5):
            u=x+(r+.106)*cos(a+k*.124)
            v=y+(r+.106)*sin(a+k*.124)
            z=BASE+.854+1.49*t+rnd.uniform(-.091,.122)
            d=.049*rnd.uniform(.46,1.14)
            f.t(rnd.choice(['Ur leaves','Ur tips','Ur olives']),
                (u+d*sin(a),v-d*cos(a),z),(u-d*sin(a),v+d*cos(a),z),
                (u+d*cos(a),v+d*sin(a),z+.129))

def podium(f):
    # Stone courses on a modular grid. Cut away the openings for the six
    # deep reveals, the small square lights and the green curtain wall.
    rnd=Random(1984)
    bays=(4.588,8.483,14.223,19.967)
    slots=[(0,BASE,10.728,2.182),(0,12.384,20.044,2.165)]
    for s in (-1,1):
        for i,u in enumerate(bays):
            x=s*u
            half=.574 if not i else 1.493
            slots.append((x,BASE,12.046,half))
            for z in [14.475,18.269]:
                d=.651 if not i else 1.575
                slots.append((x,z-d,z+d,half))
                surround(f,x,z,2*half,2*d,.996,SHADE,.529 if i else .173)
                if i:
                    for side in (-1,1):
                        f.b(STONE,x+side*1.256,-.36,z,.508,.351,3.148)
                        f.b(STONE,x,-.36,z+side*1.28,2.014,.351,.589)
                    f.b(ASH,x,-.561,z-1.518,2.969,.104,.115)
                    f.b(GLAZING,x,-.282,z,.142,.195,2.066)
                    f.b(GLAZING,x,-.282,z,2.062,.195,.134)
                    f.panel(TRIM,x,-.397,z,.036,2.043)
                    f.panel(TRIM,x,-.397,z,2.047,.021)
                opening(f,x,z,2.014 if i else 1.137,1.986,'Glass3' if i%2 else 'Glass0')
            surround(f,x,(BASE+12.046)*.5,2*half,12.046-BASE,.996)
            # The end portals are through passages in photographs. Retain
            # their deep shadow, but keep the unverified interior closed.
            if i==3:
                f.panel('Ink',x,-.205,9.633,2.986,4.827)
                f.b(STONE,x,-.534,9.633,.814,.682,4.827)
                f.b(PLINTH,x,-.543,7.693,.828,.692,.942)
            else:
                f.b(STONE,x,-.282,9.022,2*half,.244,3.599)
                f.b(PLINTH,x,-.299,7.693,2*half,.257,.942)
                for q in ([-.895,.895] if i else [0]):
                    opening(f,x+q,11.426,1.137,1.22,'Glass0')
                    f.panel(GLAZING,x+q,-.229,10.856,1.17,.082)
                if i:f.b(STONE,x,-.541,9.633,.629,.734,4.827)
                urn(f,x,rnd)
    # Module cuts pass through the entire cladding. Joint backing is dark.
    for s in (-1,1):
        f.b(STONE,s*24.323,-.491,14.43,.162,1.012,14.404)
        f.b(SHADE,s*13.832,-.355,20.682,20.987,.707,1.503)
        f.b('Roof',s*14.881,-.739,21.552,19.108,1.198,.143)
        f.b('Metal',s*14.371,-.471,21.84,.473,.194,.394,turn=.005)
        f.panel(TRIM,s*14.371,-.579,21.844,.363,.268)
    f.b(STONE,0,-.427,20.359,10.87,.933,.652)
    # The two shoulders step down one course into the centre.
    zs={BASE,8.177,9.496,10.728,11.487,12.046,12.384,12.9,
        14.475,16.35,18.269,19.796,20.044,20.688,21.504}
    for x,a,b,u in slots:
        zs.update([a,b])
    # Keep uninterrupted panel faces across joints that do not occur on
    # their own row. Each row is filled minus the true reveal footprints.
    for a,b in zip(sorted(zs),sorted(zs)[1:]):
        z=(a+b)*.5
        if b-a<.008:continue
        cuts=[(x-u,x+u) for x,lo,hi,u in slots if lo<z<hi]
        ends=sorted({-W,W,-5.396,5.396,*[k for pair in cuts for k in pair]})
        for l,r in zip(ends,ends[1:]):
            x=(l+r)*.5
            if any(lt<x<rt for lt,rt in cuts) or (abs(x)<5.396 and z>20.688):continue
            n=max(1,round((r-l)/1.638))
            w=(r-l)/n
            f.panel(RECESS,x,-.874,z,r-l,b-a)
            for i in range(n):
                u=l+(i+.5)*w
                m=PLINTH if z<8.177 else STONE
                f.b(m,u,-.955+rnd.random()*.004,z,w-.014,.073,b-a-.013)
    portal(f)


def wings(b):
    from architecture import edges
    for e in edges(Polygon(b['polygon'])):
        if not (172.8<e.y<180 and e.w>1.5):continue
        f=Frame(e.x,e.y,0,e.a)
        f.b(PLINTH,0,-.257,7.693,e.w,.21,.942)
        n=round(e.w/1.588)
        for i in range(n):
            for j in range(7):
                f.b(STONE,(i+.5)*e.w/n-e.w*.5,-.212,8.173+(j+.5)*1.684,
                    e.w/n-.024,.153,1.659)
        f.b(SHADE,0,-.175,19.948,e.w+.16,.426,.368)
        f.b(LIGHT,0,-.175,20.18,e.w+.261,.533,.121)
        if e.w<9.4:
            f.b(STONE,0,-.117,20.841,e.w+.242,.391,1.372)
            f.b('Roof',0,-.145,21.555,e.w+.241,.424,.133)

def stairs(f):
    # Nine risers across the south stair. The two outer sectors start
    # slightly farther north, matching the ground return break lines.
    pitch=.45
    width=25.26
    for x,w,y0,low in [(0,36.62,166.45,5.946),(-21.785,6.95,166.916,5.901),
                       (21.785,6.95,166.916,5.901)]:
        for j in range(9):
            y=y0+pitch*j
            top=low+(BASE-low)*(j+1)/9
            d=pitch if j<8 else 172.13-y
            box(STONE,x,y+.5*d,top-.728,w,d,1.456,collision=True)
            box(LIGHT,x,y-.012,top-.022,w,.042,.044)
            box(SHADE,x,y-.008,top-.059,w,.024,.028)
            n=round(w/1.57)
            for k in range(1,n):
                u=x+(k/n-.5)*w
                box(SHADE,u,y+d*.5,top+.001,.012,d,.003)
    # Three pairs of stainless supports, flush bends and anchor shoes.
    for x in (-2.39,.107,2.604):
        for y in (166.567,167.755,168.966,170.19):
            h=6.965+(y-166.567)*.313
            box('Steel',x,y,h-.458,.062,.064,.937,collision=True)
            f1=Frame(x,y,0)
            f1.cylinder(TRIM,0,0,h-.892,.078,.078,.034)
        for a,b in [((166.41,6.965),(166.588,6.965)),((166.588,6.965),(170.19,8.099)),
                    ((170.19,8.099),(170.379,8.099)),((170.379,8.099),(170.379,7.22)),
                    ((166.41,6.965),(166.41,6.103))]:
            rod(TRIM,(x,*a),(x,*b),.033,10)
    for sign in (-1,1):
        # Upper side terraces connect the two ends of the frontal steps.
        box(STONE,sign*29.63,174.961,6.509,8.74,6.944,1.422,collision=True)
        box(ASH,sign*29.63,171.611,7.441,8.74,.267,.448,collision=True)
        for k in range(7):
            box(STONE,sign*(25.585+k*1.344),171.616,7.734,.426,.48,.298,collision=True)
        box(ASH,sign*29.63,171.618,7.94,8.74,.539,.183,collision=True)
        # Declining returns towards the side walks.
        u=25.26*sign
        v=34*sign
        quad(STONE,(u,169.887,7.22),(v,169.887,6.337),
             (v,171.489,6.337),(u,171.489,7.22),collision=True)
        quad(SHADE,(u,169.887,5.55),(v,169.887,5.55),
             (v,169.887,6.337),(u,169.887,7.22),collision=True)
        for z in [6.084,6.377,6.654,6.96]:
            box(SHADE,sign*25.348,169.814,z,.274,.418,.24)
        box(ASH,sign*25.348,169.791,7.161,.311,.501,.168)
        box('Granite',sign*33.775,174.951,7.597,.434,6.928,.881,collision=True)
        box(SHADE,sign*33.775,174.951,8.089,.518,6.98,.099)
    # Collision only along the closed face and the planters. Keep enough
    # room on the top landing for a full walking turn before descending.
    for sign in (-1,1):
        for x,w in [(3.29,1.409),(5.988,1.565),(11.32,2.515),(17.08,2.54),(22.876,2.707)]:
            f.b(STONE,sign*x,-.557,8.426,w,.557,2.413,True)
    for x in (-14.223,-8.483,-4.588,4.588,8.483,14.223):
        f.b(PLINTH,x,-.665,7.605,.382,.358,.733,True)


def refine(scene):
    b=next(b for b in scene['buildings'] if b['name']==NAME)
    pod=front(b,Polygon(b['polygon']))
    high=front(b,Polygon(b['level_polygons'][7]))
    assert abs(pod.w-48.664)<.01 and abs(high.y-187.062)<.01
    f=Frame(pod.x,pod.y,0,pod.a)
    keep=[]
    for m in scene['meshes']:
        if m['name']==NAME+' • Facade' and not m['collision'] and m['material']!='Roof':
            remove(m,lambda x,y,z: (y<178.92)|((z>19.82)&(y<187.77)))
            if not m['indices']:continue
        keep.append(m)
    with _capture() as pieces:
        group(NAME+' • Southern addition')
        podium(f)
        wings(b)
        curtain(Frame(high.x,high.y,0,high.a))
        # Survey the visible roof overburden separately from the slab. The
        # lower deck rings the tower rather than running through its rooms.
        tower=Polygon(b['level_polygons'][7])
        poly('Roof',Polygon(b['polygon']).difference(tower),19.811,.445)
        poly('Roof',tower,42.20,.422)
        group(NAME+' • Southern steps')
        stairs(f)
    scene['materials'].update({k:list(bytes.fromhex(c)) for k,c in MATS.items()})
    for m in pieces.values():assert m['material'] in scene['materials'],m['material']
    scene['meshes']=keep+list(pieces.values())
    return scene
